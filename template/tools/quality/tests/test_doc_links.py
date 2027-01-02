"""tools/quality/doc_links.py が、文書とコードのリンクの不備を見つけることを確かめる。"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "doc_links.py"
BLANK = "---\ntype: Spec\n---\n\n# 何をするものか\n\n<説明>\n"
FEATURE = "src/app/order"


def spec(code: str = FEATURE, tests: str = "tests", body: str = "注文を受ける。") -> str:
    return f"---\ntype: Spec\nx-code: [{code}]\nx-tests: [{tests}]\n---\n\n# 仕様\n\n{body}\n"


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def write(repo: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def commit(repo: Path, files: dict[str, str], message: str = "変更") -> None:
    write(repo, files)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", message)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.name", "test")
    git(tmp_path, "config", "user.email", "test@example.com")
    files = {
        "src/app/__init__.py": "",
        f"{FEATURE}/a.py": "a = 1\n",
        "tests/test_a.py": "",
        ".okf/specs/order.md": spec(),
    }
    commit(tmp_path, files, "最初")
    # 比べる branch (origin/main) の代わり
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    return tmp_path


def run(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(repo)],
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


def test_linked_project_passes(repo: Path) -> None:
    assert run(repo).returncode == 0


@pytest.mark.parametrize(
    ("document", "problem"),
    [
        ("---\ntype: Spec\n---\n\n# 仕様\n\n書いた。\n", "x-code が無い"),
        (spec(tests="tests/missing.py"), "リンク先が無い"),
        (spec(code="src/app"), "どの Spec の x-code にも入っていない"),
    ],
)
def test_bad_spec_fails(repo: Path, document: str, problem: str) -> None:
    write(repo, {".okf/specs/order.md": document})
    result = run(repo)
    assert result.returncode == 1
    assert problem in result.stderr


def test_blank_spec_needs_no_links(repo: Path) -> None:
    write(repo, {".okf/specs/overview.md": BLANK})
    assert run(repo).returncode == 0


def test_code_change_without_document_fails(repo: Path) -> None:
    commit(repo, {f"{FEATURE}/a.py": "a = 2\n"})
    result = run(repo)
    assert result.returncode == 1
    assert "直していない" in result.stderr


def test_code_change_with_document_passes(repo: Path) -> None:
    commit(repo, {f"{FEATURE}/a.py": "a = 2\n", ".okf/specs/order.md": spec(body="変えた。")})
    assert run(repo).returncode == 0


def test_reason_passes_without_document(repo: Path) -> None:
    commit(repo, {f"{FEATURE}/a.py": "a = 2\n"}, "整理\n\nNo-Doc-Update: 振る舞いは同じ")
    result = run(repo)
    assert result.returncode == 0
    assert "振る舞いは同じ" in result.stdout


def test_decision_line_must_point_to_a_file(repo: Path) -> None:
    commit(repo, {"README.md": "x\n"}, "説明\n\nDecision: .okf/decisions/missing.md")
    result = run(repo)
    assert result.returncode == 1
    assert "missing.md" in result.stderr


def test_linked_spec_needs_every_heading(repo: Path) -> None:
    write(repo, {".okf/specs/order.md": spec(body="書いた。\n\n# 設定\n\n<説明>")})
    result = run(repo)
    assert result.returncode == 1
    assert "「設定」が空" in result.stderr
    write(repo, {".okf/specs/order.md": spec(body="書いた。\n\n# 設定\n\nなし")})
    assert run(repo).returncode == 0


def test_decision_link_must_exist(repo: Path) -> None:
    linked = spec().replace("---\n\n", "x-decisions: [.okf/decisions/a.md]\n---\n\n")
    write(repo, {".okf/specs/order.md": linked})
    assert "リンク先が無い" in run(repo).stderr
    write(repo, {".okf/decisions/a.md": "---\ntype: Decision\n---\n"})
    assert run(repo).returncode == 0


def test_new_decision_must_be_linked_from_changed_spec(repo: Path) -> None:
    decision = {".okf/decisions/a.md": "---\ntype: Decision\n---\n"}
    changed = {f"{FEATURE}/a.py": "a = 2\n", ".okf/specs/order.md": spec(body="変えた。")}
    commit(repo, {**changed, **decision})
    result = run(repo)
    assert result.returncode == 1
    assert "x-decisions" in result.stderr
    linked = spec(body="変えた。").replace("---\n\n", "x-decisions: [.okf/decisions/a.md]\n---\n\n")
    commit(repo, {".okf/specs/order.md": linked})
    assert run(repo).returncode == 0
