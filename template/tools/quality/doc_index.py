"""`.okf/index.md` の「文書の一覧」を、各文書の frontmatter から作る。

AI が 1 回の読み込みで、質問の答えがある文書を選べるようにするためのもの。一覧は
`.okf/index.md` の、印の行 (`<!-- doc-index:start ... -->` と `<!-- doc-index:end -->`) の
あいだに作る。印の外は手で書いてよい。

何も指定しなければ、一覧が今の文書と合っているかを確かめる。合っていなければ失敗する。

使い方:
    uv run --no-project --with pyyaml python tools/quality/doc_index.py          # 確かめる
    uv run --no-project --with pyyaml python tools/quality/doc_index.py --write  # 作り直す
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml
from check import ROOT
from proposal_sections import split_frontmatter

START = "<!-- doc-index:start (tools/quality/doc_index.py が作る。手で直さない) -->"
START_PREFIX = "<!-- doc-index:start"
END = "<!-- doc-index:end -->"
# 一覧に並べる順。ここに無い type は、後ろに名前の順で並べる
TYPE_ORDER = ["Spec", "Architecture", "Decision", "Proposal", "Reference"]
NOT_DOCUMENTS = {"index.md", "log.md"}


@dataclass
class Entry:
    path: str  # .okf からの相対パス
    kind: str
    title: str
    description: str
    code: list[str]

    def line(self) -> str:
        text = f"* [{self.title}]({self.path}) - {self.description}"
        if self.code:
            text += " コード: " + "、".join(f"`{path}`" for path in self.code)
        return text


def one_line(value: object) -> str:
    return " ".join(str(value or "").split())


def read_entry(bundle: Path, path: Path) -> Entry | None:
    """一覧に載せる文書。frontmatter が読めないものと、置き換えた判断は載せない。"""
    text = path.read_text(encoding="utf-8-sig")
    _, body = split_frontmatter(text)
    if body == text:
        return None
    try:
        meta = yaml.safe_load(text.split("---", 2)[1])
    except yaml.YAMLError:
        return None  # 形の誤りは、OKF の検証 (validate.py) が知らせる
    if not isinstance(meta, dict) or not meta.get("type") or meta.get("status") == "deprecated":
        return None
    code = meta.get("x-code") or []
    name = path.relative_to(bundle).as_posix()
    return Entry(
        path=name,
        kind=one_line(meta["type"]),
        title=one_line(meta.get("title")) or name,
        description=one_line(meta.get("description")),
        code=[str(item) for item in (code if isinstance(code, list) else [code])],
    )


def load_entries(bundle: Path) -> list[Entry]:
    found = [
        read_entry(bundle, path)
        for path in sorted(bundle.rglob("*.md"))
        if path.name not in NOT_DOCUMENTS
    ]
    return [entry for entry in found if entry]


def render(entries: list[Entry]) -> str:
    """印の行を含む、一覧の全体。"""
    order = {kind: place for place, kind in enumerate(TYPE_ORDER)}
    kinds = sorted({e.kind for e in entries}, key=lambda k: (order.get(k, len(order)), k))
    lines = [START, "", "## 文書の一覧"]
    for kind in kinds:
        lines += ["", f"### {kind}", ""]
        lines += [e.line() for e in sorted(entries, key=lambda e: e.path) if e.kind == kind]
    lines += ["", END]
    return "\n".join(lines)


def updated(text: str, block: str) -> str:
    """index.md の一覧を block に置き換えたもの。印が無ければ、末尾に足す。"""
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith(START_PREFIX)]
    ends = [i for i, line in enumerate(lines) if line.strip() == END]
    if starts and ends and starts[0] < ends[-1]:
        lines[starts[0] : ends[-1] + 1] = block.splitlines()
    else:
        lines += ["", *block.splitlines()]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true", help="一覧を作り直して書く")
    parser.add_argument("--root", type=Path, default=ROOT, help="プロジェクトの根")
    args = parser.parse_args(argv)

    bundle = args.root / ".okf"
    index = bundle / "index.md"
    if not index.is_file():
        return 0
    text = index.read_text(encoding="utf-8")
    new = updated(text, render(load_entries(bundle)))
    if new.splitlines() == text.splitlines():
        return 0
    if args.write:
        index.write_text(new, encoding="utf-8")
        print("[doc-index] .okf/index.md の一覧を作り直した")
        return 0
    print(
        "[doc-index] .okf/index.md の一覧が、今の文書と合っていない。次を実行する:\n"
        "  uv run --no-project --with pyyaml python tools/quality/doc_index.py --write",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
