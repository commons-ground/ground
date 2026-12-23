"""コモンズで共有するアプリ（docs/apps/<名前>/）が、データを外へ出さない形かを点検する。

考え方は docs/app-sharing.md：機能は共有し、データは使う人それぞれの手元に分ける。
- ブラウザの制限（CSP）を全アプリで同じ形にそろえる。アプリの画面から外のサーバーへの通信は、ブラウザが止める
- CSP で止まらない送り方（別ページへの移動、WebRTC など）と、同じ公開先のほかのアプリの記録を消す書き方は、文字で探して止める
- 見逃すもの：書き方を隠したコード、<a> のリンクに記録を付けて押させる作り、音声入力の声（ブラウザの会社へ送られる）

使い方：python3 tools/apps/check.py docs/apps   （アプリが無ければ何もしない。引っかかれば 1 で終わる）
"""
import re
import sys
from pathlib import Path

CSP = (
    "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: blob:; font-src 'self'; media-src 'self' data: blob:; connect-src 'self'; "
    "manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'"
)
META = f'<meta http-equiv="Content-Security-Policy" content="{CSP}">'

FORBIDDEN = [
    (r"\bRTCPeerConnection\b|\bWebTransport\b|\bWebSocket\b|\bEventSource\b|\bsendBeacon\b|\bimportScripts\b", "外と通信する書き方"),
    (r"\bwindow\s*\.\s*open\s*\(|\blocation\s*\.\s*(assign|replace)\s*\(|\blocation(\s*\.\s*href)?\s*=(?!=)", "別のページへ移す書き方（記録を付けて送れてしまう）"),
    (r"http-equiv\s*=\s*[\"']?refresh", "別のページへ移す書き方"),
    (r"\b(localStorage|sessionStorage)\s*\.\s*clear\s*\(", "同じ公開先のほかのアプリの記録まで消す書き方。自分の頭文字の付いたものだけを消す"),
    (r"\bdocument\s*\.\s*cookie\b", "Cookie（公開先のサーバーへ送られる）"),
]
PERSONAL = re.compile(
    r"\b0\d{1,4}-\d{2,4}-\d{4}\b|notion\.so/\S*[0-9a-f]{32}|app\.notion\.com/p/\S*[0-9a-f]{32}|"
    r"(docs|drive)\.google\.com/\S+|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]{2,}"
)
# 確認用のファイルは配る画面から読まれないので、書き方の点検から外す（事業データの点検はする）
TEST = re.compile(r"^test\.")


def check_app(app: Path) -> list:
    bad = []
    index, readme = app / "index.html", app / "README.md"
    if not index.is_file():
        bad.append("index.html が無い")
    if not readme.is_file():
        bad.append("README.md が無い")
    elif not re.search(r"^## データの置き場\s*$", readme.read_text(encoding="utf-8"), re.M):
        bad.append("README.md に「## データの置き場」の節が無い（どこに残るか、消えるのはどんなときか、控えの取り方を書く）")
    for f in sorted(p for p in app.rglob("*") if p.is_file()):
        name = f.relative_to(app).as_posix()
        if f.suffix.lower() not in {".html", ".htm", ".js", ".mjs", ".cjs", ".css", ".json", ".md", ".svg", ".csv", ".txt"}:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        for m in PERSONAL.finditer(text):
            bad.append(f"{name}：電話番号・メール・Notion や Drive の URL らしき文字（{m.group(0)[:40]}）")
        if f.suffix.lower() in {".html", ".htm"}:
            at = text.find(META)
            first = re.search(r"<(script|link|style|img|iframe)\b", text, re.I)
            if at < 0:
                bad.append(f"{name}：通信を止める1行（CSP）が無いか、決まりの形と違う。<head> のはじめに次を置く：\n    {META}")
            elif first and first.start() < at:
                bad.append(f"{name}：通信を止める1行（CSP）より前に <{first.group(1)}> がある。CSP を先に置く")
        if f.suffix.lower() in {".html", ".htm", ".js", ".mjs", ".cjs", ".svg"} and not TEST.match(f.name):
            for pat, why in FORBIDDEN:
                m = re.search(pat, text, re.I if "http-equiv" in pat else 0)
                if m:
                    bad.append(f"{name}：{why}（{m.group(0)[:40]}）")
    return bad


def main(root: str) -> int:
    base = Path(root)
    apps = sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []
    failed = 0
    for app in apps:
        bad = check_app(app)
        failed += bool(bad)
        print(("NG " if bad else "ok ") + app.name)
        for b in bad:
            print("  - " + b)
    if not apps:
        print("アプリはまだ無い")
    if failed:
        print("直し方は ground の docs/app-sharing.md")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "docs/apps"))
