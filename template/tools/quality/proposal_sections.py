"""承認待ちの Proposal に、雛形の節がすべて書かれているかを確かめる。

要る節は、このプロジェクトの Proposal の雛形 (tools/okf/templates/proposal.md.tmpl) の
`# ` の見出しから読む。雛形の見出しを足す・消すと、この検査の基準も変わる。

見るのは .okf/proposals/ の Proposal のうち、承認前のもの
(status が stable・deprecated でないもの)。
次のどちらかがあれば失敗する。
    - 雛形にある見出しが無い
    - 節が空か、雛形の `<...>` の説明のまま

見るのは節が書かれているかだけで、中身の良し悪しは見ない (承認のときに人間が見る)。
雛形か .okf/proposals/ が無いプロジェクトでは、何もしない。

使い方:
    uv run --no-project python tools/quality/proposal_sections.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from check import ROOT

TEMPLATE = Path("tools/okf/templates/proposal.md.tmpl")
PROPOSALS = Path(".okf/proposals")
# 承認が済んだ (または役目を終えた) Proposal。書き直しを求めない
APPROVED = {"stable", "deprecated"}
HEADING = re.compile(r"^# (.+?)\s*$")
FENCE = re.compile(r"^(```|~~~)")
PLACEHOLDER_LINE = re.compile(r"^<[^>]*>$")
FIELD = re.compile(r"^(\w+):\s*(.*?)\s*$")


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """frontmatter の 1 行で書いた値と、本文に分ける。frontmatter が無ければ空の辞書。"""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    for end, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            fields = {}
            for field_line in lines[1:end]:
                if match := FIELD.match(field_line):
                    fields[match.group(1)] = match.group(2).strip("\"'")
            return fields, "\n".join(lines[end + 1 :])
    return {}, text


def sections(body: str) -> dict[str, str]:
    """`# ` の見出しごとの中身。コードブロックの中の `#` は見出しとみなさない。"""
    found: dict[str, list[str]] = {}
    current: list[str] | None = None
    in_fence = False
    for line in body.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence and (match := HEADING.match(line)):
            current = found.setdefault(match.group(1), [])
            continue
        if current is not None:
            current.append(line)
    return {name: "\n".join(lines).strip() for name, lines in found.items()}


def is_placeholder(text: str) -> bool:
    """空か、雛形の `<...>` の説明だけが残っているか。"""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return all(PLACEHOLDER_LINE.match(line) for line in lines)


def problems_in(text: str, required: list[str]) -> list[str]:
    meta, body = split_frontmatter(text)
    if meta.get("type") != "Proposal" or meta.get("status") in APPROVED:
        return []
    written = sections(body)
    found = []
    for name in required:
        if name not in written:
            found.append(f"見出し「# {name}」が無い")
        elif is_placeholder(written[name]):
            found.append(f"「{name}」が空か、雛形の説明のまま")
    return found


def problems(root: Path) -> list[str]:
    template = root / TEMPLATE
    proposals = root / PROPOSALS
    if not template.is_file() or not proposals.is_dir():
        return []
    _, template_body = split_frontmatter(template.read_text(encoding="utf-8"))
    required = list(sections(template_body))
    found = []
    for path in sorted(proposals.rglob("*.md")):
        if path.name == "index.md":
            continue
        relative = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        found += [f"{relative}: {problem}" for problem in problems_in(text, required)]
    return found


def main() -> int:
    found = problems(ROOT)
    for problem in found:
        print(f"[proposal-sections] {problem}", file=sys.stderr)
    if found:
        print(
            f"[proposal-sections] 承認の前に、雛形 ({TEMPLATE.as_posix()}) の節をすべて埋める"
            " (未決事項が無ければ「なし」と書く)",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
