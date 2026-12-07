"""check.py・sync_instructions.py・review_prompt.py を、一時的なリポジトリで動かして確かめる。"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check import decode_text

QUALITY = Path(__file__).resolve().parents[1]
REVIEW_DOCS = QUALITY.parents[1] / "docs" / "rules" / "review"

PYTHON = Path(sys.executable).as_posix()
PASS = f'"{PYTHON} -c pass"'
FAIL = f'"{PYTHON} -c \\"raise SystemExit(1)\\""'
UTF8_MODE = f'"{PYTHON} -c \\"import sys; raise SystemExit(not sys.flags.utf8_mode)\\""'
# 検査の道具を探す PATH。この Python と git だけを置く
TEST_PATH = os.pathsep.join(
    str(Path(path).parent) for path in (sys.executable, shutil.which("git") or "git")
)


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, encoding="utf-8"
    ).stdout


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """tools/quality とレビュー観点を写した、commit が 1 つあるリポジトリ。"""
    shutil.copytree(
        QUALITY,
        tmp_path / "tools" / "quality",
        ignore=shutil.ignore_patterns("tests", "__pycache__"),
    )
    shutil.copytree(REVIEW_DOCS, tmp_path / "docs" / "rules" / "review")
    config = tmp_path / "tools" / "quality" / "config.toml"
    config.write_text(
        config.read_text(encoding="utf-8").replace('"origin/main"', '"main"'), encoding="utf-8"
    )
    (tmp_path / "AGENTS.md").write_text("# 規約\n", encoding="utf-8")
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.name", "test")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "init")
    return tmp_path


def run(repo: Path, script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(repo / "tools" / "quality" / script), *args],
        cwd=repo,
        capture_output=True,
        encoding="utf-8",
        check=False,
        env=os.environ | {"CI": "1", "PATH": TEST_PATH},
    )


def use_profiles(repo: Path, text: str) -> None:
    profiles = repo / "tools" / "quality" / "profiles"
    shutil.rmtree(profiles)
    profiles.mkdir()
    (profiles / "test.toml").write_text(text, encoding="utf-8")


def test_list_detects_language(repo: Path) -> None:
    assert "python/" not in run(repo, "check.py", "--list").stdout
    (repo / "pyproject.toml").write_text("", encoding="utf-8")
    listing = run(repo, "check.py", "--list").stdout
    assert "python/ruff-check" in listing
    assert "java/" not in listing


def test_stage_selects_checks_and_reports_failure(repo: Path) -> None:
    use_profiles(
        repo,
        f'name = "t"\n'
        f'[[checks]]\nname = "fast"\nstage = "commit"\nrun = [{PASS}]\n'
        f'[[checks]]\nname = "slow"\nstage = "push"\nrun = [{FAIL}]\n',
    )
    assert run(repo, "check.py", "--stage", "commit").returncode == 0
    result = run(repo, "check.py", "--stage", "push")
    assert result.returncode == 1
    assert "t/slow" in result.stderr
    assert run(repo, "check.py", "--only-stage", "commit").returncode == 0


def test_checks_run_python_in_utf8_mode(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Windows の既定の文字コードでも、道具が日本語を出力できるようにする。"""
    use_profiles(repo, f'name = "t"\n[[checks]]\nname = "utf8"\nrun = [{UTF8_MODE}]\n')
    # -X utf8 は check.py にだけ効き、検査で動かす道具には伝わらない
    monkeypatch.delenv("PYTHONUTF8")
    result = subprocess.run(
        [sys.executable, "-X", "utf8", str(repo / "tools" / "quality" / "check.py")],
        cwd=repo,
        capture_output=True,
        encoding="utf-8",
        check=False,
        env=os.environ | {"CI": "1", "PATH": TEST_PATH},
    )
    assert result.returncode == 0, result.stderr


def test_missing_tool_is_skipped_with_warning(repo: Path) -> None:
    use_profiles(
        repo,
        f'name = "t"\n[[checks]]\nname = "needs"\nrun = [{FAIL}]\nrequires = "no-such-tool"\n',
    )
    result = run(repo, "check.py")
    assert result.returncode == 0
    assert "飛ばした" in result.stderr


def test_sync_instructions_writes_and_checks(repo: Path) -> None:
    (repo / "pyproject.toml").write_text("", encoding="utf-8")
    assert run(repo, "sync_instructions.py", "--check").returncode == 1
    assert run(repo, "sync_instructions.py").returncode == 0
    python_file = repo / ".github" / "instructions" / "python.instructions.md"
    assert 'applyTo: "**/*.py"' in python_file.read_text(encoding="utf-8")
    assert run(repo, "sync_instructions.py", "--check").returncode == 0

    review = repo / "docs" / "rules" / "review" / "python.md"
    review.write_text(review.read_text(encoding="utf-8") + "- 追加した観点\n", encoding="utf-8")
    assert run(repo, "sync_instructions.py", "--check").returncode == 1


def test_review_prompt_includes_language_review_and_diff(repo: Path) -> None:
    (repo / "pyproject.toml").write_text("", encoding="utf-8")
    (repo / "app.py").write_text("def total(values):\n    return sum(values)\n", encoding="utf-8")
    result = run(repo, "review_prompt.py", "--out", "-")
    assert result.returncode == 0
    assert "レビュー観点 (Python)" in result.stdout
    assert "レビュー観点 (Java)" not in result.stdout
    assert "+def total(values):" in result.stdout


def test_review_prompt_splits_long_diff(repo: Path) -> None:
    for name in ("a.py", "b.py"):
        (repo / name).write_text("x = 1\n" * 50, encoding="utf-8")
    assert run(repo, "review_prompt.py", "--max-chars", "200").returncode == 0
    assert (repo / "review-1.md").exists()
    assert (repo / "review-2.md").exists()


def test_review_prompt_docs_only_includes_agents(repo: Path) -> None:
    result = run(repo, "review_prompt.py", "--docs-only", "--out", "-")
    assert "# 規約" in result.stdout
    assert "レビュー観点 (共通)" in result.stdout


def test_decode_text_reads_utf8_and_shift_jis_lines() -> None:
    data = "UTF-8 の行\n".encode() + "Shift_JIS の行\r\n".encode("cp932") + b"bad \x81\n"
    assert decode_text(data) == "UTF-8 の行\nShift_JIS の行\nbad \ufffd\n"


def test_review_prompt_reads_shift_jis_diff(repo: Path) -> None:
    (repo / "pyproject.toml").write_text("", encoding="utf-8")
    (repo / "app.py").write_bytes("# 合計を返す\nTOTAL = 1\n".encode("cp932"))
    result = run(repo, "review_prompt.py", "--out", "-")
    assert result.returncode == 0, result.stderr
    assert "+# 合計を返す" in result.stdout
