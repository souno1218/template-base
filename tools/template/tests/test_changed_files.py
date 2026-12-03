"""tools/template/changed_files.py が、2 つの版のあいだの変更を正しく分けることを確かめる。"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import changed_files


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.name", "test")
    git(tmp_path, "config", "user.email", "test@example.com")
    for name in ("keep.txt", "edit.txt", "remove.txt", "move.txt"):
        (tmp_path / name).write_text(name, encoding="utf-8")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "v1")
    git(tmp_path, "tag", "v1")
    (tmp_path / "edit.txt").write_text("changed", encoding="utf-8")
    (tmp_path / "remove.txt").unlink()
    (tmp_path / "sub").mkdir()
    git(tmp_path, "mv", "move.txt", "sub/moved.txt")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "v2")
    git(tmp_path, "tag", "v2")
    monkeypatch.setattr(changed_files, "ROOT", tmp_path)
    return tmp_path


@pytest.mark.usefixtures("repo")
def test_changes_split_renames_into_delete_and_add() -> None:
    changed, deleted = changed_files.changes("v1", "v2")
    assert sorted(changed) == ["edit.txt", "sub/moved.txt"]
    assert sorted(deleted) == ["move.txt", "remove.txt"]


@pytest.mark.usefixtures("repo")
def test_export_writes_new_contents(tmp_path_factory: pytest.TempPathFactory) -> None:
    out = tmp_path_factory.mktemp("out")
    changed_files.export("v2", ["edit.txt", "sub/moved.txt"], out)
    assert (out / "edit.txt").read_text(encoding="utf-8") == "changed"
    assert (out / "sub" / "moved.txt").read_text(encoding="utf-8") == "move.txt"
