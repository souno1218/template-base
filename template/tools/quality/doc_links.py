"""知識ドキュメントとコードのリンクを確かめる。

Spec と Architecture の frontmatter の `x-code` (対応するコード) と `x-tests`
(確かめるテスト)、`x-decisions` (理由の Decision) に、リポジトリの根からのパスを書く。
次のどれかがあれば失敗する。

    - 雛形のままでない Spec に、x-code か x-tests が無い
    - x-code を書いた Spec に、空か雛形のままの見出しがある
    - リンク先のパスが無い
    - パッケージの直下の機能のディレクトリが、どの Spec の x-code にも入っていない
    - x-code の指すコードを変えたのに、その文書を変えていない
      (直す所が無ければ、commit message に `No-Doc-Update: <理由>` の行を書く)
    - 足した Decision が、x-code のコードを変えた文書の x-decisions に無い
    - commit message の `Decision: <パス>` の行が、無い文書を指している

後の 3 つは、比べる branch (config.toml の compare_branch) からの差分と commit を見る。
比べる branch が無ければ飛ばす。リンク先の中身が文書に合っているかは確かめられないので、
レビューで見る。

使い方:
    uv run --no-project --with pyyaml python tools/quality/doc_links.py
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

import yaml
from check import ROOT
from decision_record import CONFIG, changed_files, git, has_ref, is_decision
from module_map import entries, package_root
from proposal_sections import is_placeholder, sections, split_frontmatter

BUNDLE = ".okf"
LINKED_TYPES = ("Spec", "Architecture")
NO_DOC_UPDATE = re.compile(r"^No-Doc-Update:[ \t]*(\S.*)$", re.MULTILINE)
DECISION_LINE = re.compile(r"^Decision:[ \t]*(\S+)[ \t]*$", re.MULTILINE)


@dataclass
class Document:
    path: str
    kind: str
    code: list[str]
    tests: list[str]
    is_blank: bool
    empty_headings: list[str]
    decisions: list[str]


def as_paths(value: object) -> list[str]:
    items = value if isinstance(value, list) else [value] if value else []
    return [str(item).strip().strip("/") for item in items]


def load_document(root: Path, path: Path) -> Document | None:
    """Spec か Architecture なら読み込む。ほかの type や、読めない frontmatter は None。"""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    try:
        meta = yaml.safe_load(text.split("---", 2)[1])
    except yaml.YAMLError:
        return None  # frontmatter の誤りは tools/okf/validate.py が止める
    if not isinstance(meta, dict) or meta.get("type") not in LINKED_TYPES:
        return None
    written = sections(split_frontmatter(text)[1])
    return Document(
        path=path.relative_to(root).as_posix(),
        kind=str(meta["type"]),
        code=as_paths(meta.get("x-code")),
        tests=as_paths(meta.get("x-tests")),
        is_blank=all(is_placeholder(part) for part in written.values()),
        empty_headings=[name for name, part in written.items() if is_placeholder(part)],
        decisions=as_paths(meta.get("x-decisions")),
    )


def load_documents(root: Path) -> list[Document]:
    found = [
        load_document(root, path)
        for path in sorted((root / BUNDLE).rglob("*.md"))
        if path.name not in ("index.md", "log.md")
    ]
    return [document for document in found if document]


def link_problems(root: Path, documents: list[Document]) -> list[str]:
    found = []
    for document in documents:
        if document.kind == "Spec" and not document.is_blank:
            for key, paths in (("x-code", document.code), ("x-tests", document.tests)):
                if not paths:
                    found.append(f"{document.path}: {key} が無い")
        if document.kind == "Spec" and document.code:
            found += [
                f"{document.path}: 「{name}」が空か、雛形の説明のまま (無ければ「なし」と書く)"
                for name in document.empty_headings
            ]
        found += [
            f"{document.path}: リンク先が無い: {link}"
            for link in [*document.code, *document.tests, *document.decisions]
            if not (root / link).exists()
        ]
    return found


def covers(link: str, path: str) -> bool:
    """link (ファイルかディレクトリ) が path か、path を含むディレクトリか。"""
    return path == link or path.startswith(f"{link}/")


def coverage_problems(root: Path, documents: list[Document]) -> list[str]:
    package = package_root(root)
    if package is None:
        return []
    # パッケージ全体を指す x-code は、どの機能を説明したことにもしない
    links = [link for d in documents if d.kind == "Spec" for link in d.code]
    found = []
    for feature in (p for p in entries(package) if p.is_dir()):
        place = feature.relative_to(root).as_posix()
        if not any(covers(place, link) for link in links):
            found.append(f"どの Spec の x-code にも入っていない機能: {place}/")
    return found


def change_problems(root: Path, documents: list[Document], base: str) -> list[str]:
    changed = changed_files(root, base)
    changes = [path for _, path in changed]
    new_decisions = [path for status, path in changed if status == "A"]
    new_decisions = [path for path in new_decisions if is_decision("A", path)]
    messages = git(root, "log", "--format=%B", f"{base}..HEAD")
    found = [
        f"commit message の Decision: の文書が無い: {link}"
        for link in DECISION_LINE.findall(messages)
        if not (root / link.lstrip("/")).is_file()
    ]
    stale = [
        f"{d.path}: x-code のコードを変えたのに、直していない"
        for d in documents
        if d.path not in changes
        and any(covers(link, path) for link in d.code for path in changes if path != d.path)
    ]
    unlinked = [
        f"{d.path}: x-decisions に、この branch で足した Decision が無い: {decision}"
        for d in documents
        if any(covers(link, path) for link in d.code for path in changes if path != d.path)
        for decision in new_decisions
        if decision not in d.decisions
    ]
    reasons = NO_DOC_UPDATE.findall(messages)
    for reason in reasons if stale else []:
        print(f"[doc-links] 文書を直さずに通す: {reason}")
    return found + unlinked + ([] if reasons else stale)


def problems(root: Path, base: str) -> list[str]:
    documents = load_documents(root)
    found = link_problems(root, documents) + coverage_problems(root, documents)
    if has_ref(root, base):
        found += change_problems(root, documents, base)
    else:
        print(f"[doc-links] {base} が無いので、変更の確認は飛ばす", file=sys.stderr)
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT, help="プロジェクトの根")
    args = parser.parse_args(argv)
    config = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
    found = problems(args.root, str(config.get("compare_branch", "origin/main")))
    for problem in found:
        print(f"[doc-links] {problem}", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
