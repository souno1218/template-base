"""tools/quality/decision_record.py が、記録の無い変更を止めることを確かめる。"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "decision_record.py"


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def commit(repo: Path, files: dict[str, str], message: str = "変更") -> None:
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", message)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.name", "test")
    git(tmp_path, "config", "user.email", "test@example.com")
    commit(tmp_path, {"AGENTS.md": "a\n", "src/a.py": "a = 1\n"}, "最初")
    # 比べる branch (origin/main) の代わり
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    return tmp_path


def run(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(repo), *args],
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


def test_watched_change_without_decision_fails(repo: Path) -> None:
    commit(repo, {"AGENTS.md": "b\n"})
    result = run(repo)
    assert result.returncode == 1
    assert "AGENTS.md" in result.stderr


def test_decision_passes(repo: Path) -> None:
    commit(repo, {"AGENTS.md": "b\n", ".okf/decisions/x.md": "x\n"})
    assert run(repo).returncode == 0


def test_index_only_is_not_a_decision(repo: Path) -> None:
    commit(repo, {"AGENTS.md": "b\n", ".okf/decisions/index.md": "x\n"})
    assert run(repo).returncode == 1


def test_reason_passes(repo: Path) -> None:
    commit(repo, {"AGENTS.md": "b\n"}, "誤字\n\nNo-Decision: 誤字を直しただけ")
    result = run(repo)
    assert result.returncode == 0
    assert "誤字を直しただけ" in result.stdout


def test_empty_reason_fails(repo: Path) -> None:
    commit(repo, {"AGENTS.md": "b\n"}, "誤字\n\nNo-Decision:\n")
    assert run(repo).returncode == 1


def test_unwatched_change_passes(repo: Path) -> None:
    commit(repo, {"src/a.py": "a = 2\n"})
    assert run(repo).returncode == 0


def test_paths_can_be_replaced(repo: Path) -> None:
    commit(repo, {"src/a.py": "a = 2\n"})
    assert run(repo, "--path", "src/*").returncode == 1


def test_missing_compare_branch_is_skipped(repo: Path) -> None:
    commit(repo, {"AGENTS.md": "b\n"})
    git(repo, "update-ref", "-d", "refs/remotes/origin/main")
    result = run(repo)
    assert result.returncode == 0
    assert "飛ばす" in result.stderr
