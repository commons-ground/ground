#!/usr/bin/env bash
# 人が読む文章を、出す前に機械で数える。writing-for-humans の9の点検のうち、数えられるものだけ。
# 使い方: check.sh [--kind=判断の資料] 文章.md [文章2.md ...]
#   --kind=判断の資料 を付けたときだけ数えるもの：トグル（<details>）を除いた本文の字数（2,000字まで）、
#   トグルの外の出典の印（p.数字、第○条、問○、Q-○、URL）の数（1画面に3つまで）
#   数えるもの：1文の長さ（60字）、読点の多さ、AI らしい書き方（@textlint-ja/textlint-rule-preset-ai-writing）、
#   決めた言い回し（prh.yml）、1画面（およそ700字）あたりの太字の数（2か所まで）
# 指摘が1つでもあれば 1 で終わる。指摘は直すか、直さない理由を言える物だけ残す。
# 初回だけ npm から道具を入れる（版を固定。置き場は ~/.cache/commons-writing-check）。
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cache="${COMMONS_WRITING_CHECK_CACHE:-$HOME/.cache/commons-writing-check}"
if [ ! -x "$cache/node_modules/.bin/textlint" ]; then
  mkdir -p "$cache"
  (cd "$cache" && npm init -y >/dev/null 2>&1 && npm install --silent --no-audit --no-fund \
    textlint@16.1.4 textlint-rule-preset-ja-technical-writing@12 \
    @textlint-ja/textlint-rule-preset-ai-writing@1.7.2 textlint-rule-prh@6 >/dev/null)
fi
kind=""
if [ "${1:-}" != "${1#--kind=}" ]; then kind="${1#--kind=}"; shift; fi
[ "$#" -ge 1 ] || { echo "使い方: check.sh 文章.md [...]" >&2; exit 2; }
files=()
for f in "$@"; do files+=("$(cd "$(dirname "$f")" && pwd)/$(basename "$f")"); done
status=0
(cd "$here" && "$cache/node_modules/.bin/textlint" --config "$here/textlintrc.json" --rules-base-directory "$cache/node_modules" "${files[@]}") || status=1
python3 -I - "$kind" "${files[@]}" <<'PY' || status=1
import re, sys
bad = 0
kind = sys.argv[1]
for path in sys.argv[2:]:
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    for i in range(0, max(len(text), 1), 700):
        n = len(re.findall(r"\*\*[^*\n]+\*\*", text[i:i + 700]))
        if n > 2:
            bad += 1
            line = text[:i].count("\n") + 1
            print(f"{path}:{line} 付近の1画面に太字が {n} か所（2か所まで）")
    if kind == "判断の資料":
        body = re.sub(r"<details.*?</details>", "", text, flags=re.S)
        chars = len(re.sub(r"\s", "", body))
        if chars > 2000:
            bad += 1
            print(f"{path} トグルを除いた本文が {chars} 字（判断の資料は2,000字まで）")
        mark = r"p\.\s?\d+|第[0-9０-９一二三四五六七八九十]+条|問\d+|Q-\d+|https?://\S+"
        for i in range(0, max(len(body), 1), 700):
            n = len(re.findall(mark, body[i:i + 700]))
            if n > 3:
                bad += 1
                line = body[:i].count("\n") + 1
                print(f"{path}:{line} 付近の1画面に、トグルの外の出典の印が {n} か所（3か所まで。根拠はトグルか末尾の出典へ）")
sys.exit(1 if bad else 0)
PY
exit $status
