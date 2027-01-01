"""スキルの説明文（SKILL.md の先頭の description）が、書いたとおりに読まれるかを確かめる。

YAML では、引用符の無い値の中の「空白＋#」から後ろはコメントになり、黙って消える。
説明文はスキルを呼ぶかどうかの手がかりなので、切れると呼ばれなくなる（core の sieve が 201字中21字になっていた）。
使い方：python3 tools/skills/check_description.py plugins
"""
import pathlib
import sys

import yaml


def check(path: pathlib.Path) -> str | None:
    parts = path.read_text(encoding="utf-8").split("---\n", 2)
    if len(parts) < 3 or parts[0].strip():
        return "先頭に --- で囲んだ部分が無い"
    head = parts[1]
    try:
        value = (yaml.safe_load(head) or {}).get("description")
    except yaml.YAMLError as e:
        return f"先頭の部分が YAML として読めない（{str(e).splitlines()[0]}）。説明文を二重引用符で囲む"
    if not isinstance(value, str) or not value.strip():
        return "description が無い、または文字列でない"
    raw = next((l[len("description:"):].strip() for l in head.splitlines() if l.startswith("description:")), "")
    # 引用符・複数行の書き方は YAML の側で守られる。素の1行だけ、書いた文と読まれた文を比べる
    if raw and raw[0] not in "\"'|>" and " #" in raw:
        return f"「 #」から後ろが消えて {len(raw)} 字が {len(value)} 字になる。説明文を二重引用符で囲む"
    return None


def main() -> int:
    bad = 0
    for root in sys.argv[1:] or ["plugins"]:
        for path in sorted(pathlib.Path(root).glob("*/skills/*/SKILL.md")):
            why = check(path)
            if why:
                bad += 1
                print(f"{path}: {why}")
    print(f"説明文の点検：問題 {bad} 件")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
