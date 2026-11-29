#!/usr/bin/env python3
"""コモンズの Discord のチャンネル構成を、リポジトリの設計（channels.json）にそろえる。何度走らせても同じ形になる。

やること
  1. カテゴリが無ければ作る
  2. チャンネルを名前（または was に書いた昔の名前）で探し、無ければ作る。名前・説明（トピック）・カテゴリ・並びを設計にそろえる
  3. guide があれば、そのチャンネルに「使い分け」を書いてピン留めする（前に書いたものがあれば書き換える）
消すことはしない。設計に無いチャンネルは、そのまま残して一覧に出す。

使い方（ボットの鍵がある場所で）
  DISCORD_BOT_TOKEN=… python3 setup.py channels.json           … 何をするかを見せるだけ
  DISCORD_BOT_TOKEN=… python3 setup.py channels.json --apply   … 実際に変える
ボットに「チャンネルの管理」の権限が要る。ピン留めには「メッセージのピン留め」も要る（無ければピン留めだけ飛ばして知らせる）。
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://discord.com/api/v10"
TEXT, CATEGORY = 0, 4
APPLY = "--apply" in sys.argv
REASON = "チャンネルの整理（tools/discord-channels）"


def call(method: str, path: str, body=None):
    for _ in range(5):
        req = urllib.request.Request(
            API + path, method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Authorization": f"Bot {os.environ['DISCORD_BOT_TOKEN']}", "Content-Type": "application/json",
                     "User-Agent": "commons-channels (https://github.com/commons-ground/ground, 1.0)",
                     "X-Audit-Log-Reason": urllib.request.quote(REASON)},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(float(json.loads(e.read() or b"{}").get("retry_after", 1)) + 0.2)
                continue
            raise SystemExit(f"Discord が断りました：{method} {path} → {e.code} {e.read()[:300]!r}")
    raise SystemExit("Discord が混んでいて進めませんでした")


def do(what: str, method: str, path: str, body=None):
    print(("- やった：" if APPLY else "- やる予定：") + what)
    return call(method, path, body) if APPLY else None


def main() -> int:
    design = json.load(open([a for a in sys.argv[1:] if not a.startswith("--")][0], encoding="utf-8"))
    me = call("GET", "/users/@me")
    guilds = call("GET", "/users/@me/guilds")
    gid = os.environ.get("DISCORD_GUILD_ID") or (guilds[0]["id"] if len(guilds) == 1 else "")
    if not gid:
        raise SystemExit("サーバーが1つに決まりません。DISCORD_GUILD_ID を渡してください")
    chans = call("GET", f"/guilds/{gid}/channels")
    print(f"## チャンネルの整理（{'実行' if APPLY else '予定だけ'}）\n")

    used: set[str] = set()
    positions = []
    pos = 0
    for cat_i, cat in enumerate(design["categories"]):
        c = next((x for x in chans if x["type"] == CATEGORY and x["name"] in [cat["name"], *cat.get("was", [])]), None)
        if not c:
            c = do(f"カテゴリ「{cat['name']}」を作る", "POST", f"/guilds/{gid}/channels", {"name": cat["name"], "type": CATEGORY}) or {"id": f"(new:{cat['name']})", "name": cat["name"]}
        elif c["name"] != cat["name"]:
            do(f"カテゴリ「{c['name']}」→「{cat['name']}」", "PATCH", f"/channels/{c['id']}", {"name": cat["name"]})
        used.add(c["id"])
        positions.append({"id": c["id"], "position": cat_i})
        for ch in cat["channels"]:
            names = [ch["name"], *ch.get("was", [])]
            x = next((y for y in chans if y["type"] == TEXT and y["name"] in names and y["id"] not in used), None)
            want = {"name": ch["name"], "topic": ch.get("topic", ""), "parent_id": c["id"]}
            if not x:
                x = do(f"#{ch['name']} を作る（{cat['name']}）", "POST", f"/guilds/{gid}/channels", {**want, "type": TEXT}) or {"id": f"(new:{ch['name']})", **want}
            else:
                diff = {k: v for k, v in want.items() if (x.get(k) or "") != v}
                if diff:
                    what = []
                    if "name" in diff: what.append(f"名前 #{x['name']} → #{ch['name']}")
                    if "parent_id" in diff: what.append(f"カテゴリ → {cat['name']}")
                    if "topic" in diff: what.append("説明を書き直す")
                    do(f"#{x['name']}：" + "、".join(what), "PATCH", f"/channels/{x['id']}", diff)
            used.add(x["id"])
            positions.append({"id": x["id"], "position": pos})
            pos += 1
            if ch.get("guide"):
                guide(x, ch["guide"], me["id"])
    real = [p for p in positions if not str(p["id"]).startswith("(new")]
    do("並びを設計の順にそろえる", "PATCH", f"/guilds/{gid}/channels", real)

    rest = [x for x in chans if x["id"] not in used and x["type"] in (TEXT, CATEGORY)]
    if rest:
        print("\n設計に無いので触らなかったもの：" + "、".join(("#" if x["type"] == TEXT else "カテゴリ ") + x["name"] for x in rest))
    return 0


def guide(ch: dict, text: str, me: str):
    """使い分けの案内を書いてピン留めする。前に書いた案内（先頭の行が同じ）があれば書き換える。"""
    head = text.splitlines()[0]
    if str(ch["id"]).startswith("(new"):
        print(f"- やる予定：#{ch['name']} に案内を書いてピン留めする")
        return
    pins = call("GET", f"/channels/{ch['id']}/pins") or []
    pins = pins.get("items", pins) if isinstance(pins, dict) else pins
    pins = [p.get("message", p) for p in pins]
    recent = call("GET", f"/channels/{ch['id']}/messages?limit=50") or []
    mine = [m for m in pins + recent if m["author"]["id"] == me and m["content"].splitlines()[:1] == [head]]
    old = mine[0] if mine else None
    if old:
        if old["content"] != text:
            do(f"#{ch['name']} の案内を書き換える", "PATCH", f"/channels/{ch['id']}/messages/{old['id']}", {"content": text})
        if not any(m["id"] == old["id"] for m in pins):
            pin(ch, old["id"])
        return
    m = do(f"#{ch['name']} に案内を書いてピン留めする", "POST", f"/channels/{ch['id']}/messages", {"content": text, "allowed_mentions": {"parse": []}})
    if m:
        pin(ch, m["id"])


def pin(ch: dict, mid: str):
    """ピン留めはボットに「メッセージのピン留め」の権限が要る。無ければ止まらずに知らせる。"""
    if not APPLY:
        print(f"- やる予定：#{ch['name']} の案内をピン留めする")
        return
    try:
        call("PUT", f"/channels/{ch['id']}/pins/{mid}")
        print(f"- やった：#{ch['name']} の案内をピン留めした")
    except SystemExit as e:
        print(f"- ⚠️ #{ch['name']} の案内をピン留めできなかった（ボットのロールに「メッセージのピン留め」の権限が要る）：{e}")

if __name__ == "__main__":
    sys.exit(main())
