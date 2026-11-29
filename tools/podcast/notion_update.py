#!/usr/bin/env python3
"""文字起こしの進み具合を、依頼元の Notion の行（podcast_episodes）に書き戻す。

usage:
  notion_update.py start PAGE_ID
  notion_update.py done  PAGE_ID META.json TRANSCRIPT_URL
  notion_update.py error PAGE_ID MESSAGE

環境変数 NOTION_TOKEN が無い、または PAGE_ID が Notion のページIDの形でなければ、何もせずに終わる。
列の名前は設計図（schemas/research/podcast_episodes.md）のもの。行に無い列は飛ばす。
書き戻しに失敗しても、文字起こしそのものは失敗にしない（終了コード 0。理由はログに出す）。
"""
import json
import os
import re
import sys

import requests

API = "https://api.notion.com/v1"
HEAD = {
    "Authorization": f"Bearer {os.environ.get('NOTION_TOKEN', '')}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json",
}


def page_id(s: str) -> str:
    h = s.replace("-", "").lower()
    return h if re.fullmatch(r"[0-9a-f]{32}", h) else ""


def get(pid):
    r = requests.get(f"{API}/pages/{pid}", headers=HEAD, timeout=30)
    r.raise_for_status()
    return r.json()["properties"]


def patch(pid, props):
    r = requests.patch(f"{API}/pages/{pid}", headers=HEAD, json={"properties": props}, timeout=30)
    if r.status_code >= 400:
        print(f"Notion {r.status_code}: {r.text[:500]}")
    return r.ok


def plain(p) -> str:
    v = p.get(p.get("type"), "")
    if isinstance(v, list):
        return "".join(x.get("plain_text", "") for x in v)
    return v or ""


def main():
    cmd, raw = sys.argv[1], sys.argv[2]
    pid = page_id(raw)
    if not os.environ.get("NOTION_TOKEN") or not pid:
        print("Notion への書き戻しはしない（NOTION_TOKEN が無いか、依頼元が Notion のページではない）")
        return
    have = get(pid)
    want = {}

    def put(name, value):
        if name in have:
            want[name] = value

    if cmd == "start":
        put("状態", {"status": {"name": "文字起こし中"}})
    elif cmd == "error":
        put("状態", {"status": {"name": "エラー"}})
        put("メモ", {"rich_text": [{"text": {"content": sys.argv[3][:1900]}}]})
    elif cmd == "done":
        meta = json.load(open(sys.argv[3]))
        put("状態", {"status": {"name": "文字起こし済"}})
        put("文字起こし", {"url": sys.argv[4]})
        # タイトルは、まだ仮（URL のまま・空）のときだけ入れる。人が付けた名前は上書きしない
        if "タイトル" in have and meta.get("title"):
            t = plain(have["タイトル"]).strip()
            if not t or t.startswith("http"):
                want["タイトル"] = {"title": [{"text": {"content": meta["title"][:1900]}}]}
        if meta.get("published"):
            put("配信日", {"date": {"start": meta["published"]}})
        if str(meta.get("duration_sec", "")).replace(".", "", 1).isdigit():
            put("長さ（分）", {"number": round(float(meta["duration_sec"]) / 60)})
        if meta.get("podcast"):
            put("番組", {"select": {"name": meta["podcast"][:100].replace(",", " ")}})
    if not want:
        print("書き戻す列が行に無い")
        return
    if not patch(pid, want) and "番組" in want:
        # 番組の選択肢を足す権限が無いときなどは、番組を外してもう一度
        want.pop("番組")
        patch(pid, want)
    print(f"Notion に書き戻した：{', '.join(want)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # 書き戻しの失敗で文字起こしを失敗にしない
        print(f"Notion への書き戻しに失敗：{e}")
