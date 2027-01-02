"""doc_index.py が、文書の一覧を作り、古い一覧を見つけることを確かめる。"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "doc_index.py"


def write(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def document(kind: str, title: str, extra: str = "") -> str:
    return f"---\ntype: {kind}\ntitle: {title}\ndescription: {title}の説明。\n{extra}---\n"


def run(root: Path, *args: str) -> int:
    command = [sys.executable, str(SCRIPT), "--root", str(root), *args]
    return subprocess.run(command, capture_output=True, check=False).returncode


@pytest.fixture
def project(tmp_path: Path) -> Path:
    write(tmp_path, ".okf/index.md", "# 知識ベース\n\n手で書いた説明。\n")
    write(tmp_path, ".okf/specs/order.md", document("Spec", "注文", "x-code: [src/order/]\n"))
    write(tmp_path, ".okf/decisions/old.md", document("Decision", "古い", "status: deprecated\n"))
    return tmp_path


def test_write_lists_documents_with_code_and_keeps_text(project: Path) -> None:
    assert run(project) == 1
    assert run(project, "--write") == 0
    assert run(project) == 0
    text = (project / ".okf/index.md").read_text(encoding="utf-8")
    assert "手で書いた説明。" in text
    assert "* [注文](specs/order.md) - 注文の説明。 コード: `src/order/`" in text
    assert "古い" not in text


def test_new_document_makes_the_index_stale(project: Path) -> None:
    run(project, "--write")
    write(project, ".okf/decisions/new.md", document("Decision", "新しい"))
    assert run(project) == 1
    assert run(project, "--write") == 0
    text = (project / ".okf/index.md").read_text(encoding="utf-8")
    assert "decisions/new.md" in text
    assert text.count("## 文書の一覧") == 1
