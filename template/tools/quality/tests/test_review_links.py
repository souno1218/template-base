"""review_prompt.py の依頼文に、変更したコードを指す文書が入ることを確かめる。"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

QUALITY = Path(__file__).resolve().parents[1]


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def write(repo: Path, name: str, text: str) -> None:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def spec(code: str, body: str) -> str:
    return f"---\ntype: Spec\nx-code: [{code}]\n---\n\n# 仕様\n\n{body}\n"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    # 道具は、置いた場所からプロジェクトの根を決めるので、写して使う
    shutil.copytree(QUALITY, tmp_path / "tools" / "quality")
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.name", "test")
    git(tmp_path, "config", "user.email", "test@example.com")
    write(tmp_path, "src/order/a.py", "a = 1\n")
    write(tmp_path, ".okf/specs/order.md", spec("src/order", "注文の決まり。"))
    write(tmp_path, ".okf/specs/stock.md", spec("src/stock", "在庫の決まり。"))
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "--no-verify", "-m", "最初")
    write(tmp_path, "src/order/a.py", "a = 2\n")
    return tmp_path


def test_review_prompt_includes_only_linked_documents(repo: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(repo / "tools/quality/review_prompt.py"), "--out", "-"],
        cwd=repo,
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    assert "注文の決まり。" in result.stdout
    assert "在庫の決まり。" not in result.stdout
