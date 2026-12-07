"""proposal_sections.py が、承認待ちの Proposal の書き忘れた節を見つけることを確かめる。"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

QUALITY = Path(__file__).resolve().parents[1]
TEMPLATE = QUALITY.parent / "okf" / "templates" / "proposal.md.tmpl"
TEMPLATE_PATH = "tools/okf/templates/proposal.md.tmpl"
PROPOSAL = ".okf/proposals/add-export.md"
FILLED = {
    "目的": "請求書を CSV で出せるようにする。",
    "範囲": "- `billing/export.py` に CSV の書き出しを足す。",
    "範囲外": "- PDF での書き出し。",
    "受け入れ基準": "- `tests/billing/test_export.py` が通る。",
    "未決事項": "なし。",
    "方法": "テストを先に書く。",
    "承認": "承認待ち。",
}


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """proposal_sections.py と、このテンプレートの Proposal の雛形を写した、空のプロジェクト。"""
    (tmp_path / "tools" / "quality").mkdir(parents=True)
    for name in ("proposal_sections.py", "check.py"):
        shutil.copy(QUALITY / name, tmp_path / "tools" / "quality" / name)
    write(tmp_path, TEMPLATE_PATH, TEMPLATE.read_text(encoding="utf-8"))
    (tmp_path / ".okf" / "proposals").mkdir(parents=True)
    write(tmp_path, ".okf/proposals/index.md", "# Proposal\n")
    return tmp_path


def write(repo: Path, path: str, text: str) -> None:
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(text, encoding="utf-8")


def proposal(sections: dict[str, str], status: str = "draft") -> str:
    body = "".join(f"# {name}\n\n{text}\n\n" for name, text in sections.items())
    return f"---\ntype: Proposal\ntitle: 書き出し\nstatus: {status}\n---\n\n{body}"


def check(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(repo / "tools" / "quality" / "proposal_sections.py")],
        cwd=repo,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


def test_filled_proposal_passes(repo: Path) -> None:
    write(repo, PROPOSAL, proposal(FILLED))
    result = check(repo)
    assert result.returncode == 0, result.stderr


def test_proposal_copied_from_template_fails(repo: Path) -> None:
    write(repo, PROPOSAL, TEMPLATE.read_text(encoding="utf-8"))
    result = check(repo)
    assert result.returncode == 1
    for name in ("目的", "範囲", "範囲外", "受け入れ基準", "未決事項", "方法"):
        assert f"{PROPOSAL}: 「{name}」が空か、雛形の説明のまま" in result.stderr
    # 承認の節は、雛形のままでも説明の文があるので止めない
    assert "「承認」" not in result.stderr


def test_missing_section_fails(repo: Path) -> None:
    write(repo, PROPOSAL, proposal({k: v for k, v in FILLED.items() if k != "範囲外"}))
    result = check(repo)
    assert result.returncode == 1
    assert f"{PROPOSAL}: 見出し「# 範囲外」が無い" in result.stderr


def test_empty_section_fails(repo: Path) -> None:
    write(repo, PROPOSAL, proposal({**FILLED, "受け入れ基準": ""}))
    result = check(repo)
    assert result.returncode == 1
    assert "「受け入れ基準」が空か、雛形の説明のまま" in result.stderr


def test_open_questions_do_not_block(repo: Path) -> None:
    write(repo, PROPOSAL, proposal({**FILLED, "未決事項": "1. 区切り文字をカンマにするか。"}))
    result = check(repo)
    assert result.returncode == 0, result.stderr


def test_heading_inside_code_block_is_not_a_section(repo: Path) -> None:
    sections = {k: v for k, v in FILLED.items() if k != "範囲外"}
    sections["方法"] = "```bash\n# 範囲外\necho hi\n```"
    write(repo, PROPOSAL, proposal(sections))
    result = check(repo)
    assert result.returncode == 1
    assert "見出し「# 範囲外」が無い" in result.stderr


def test_approved_proposal_is_not_checked(repo: Path) -> None:
    write(repo, PROPOSAL, proposal({"目的": "古い形の Proposal。"}, status="stable"))
    write(repo, ".okf/proposals/old.md", proposal({"目的": "やめた。"}, status="deprecated"))
    result = check(repo)
    assert result.returncode == 0, result.stderr


def test_proposal_without_status_is_checked(repo: Path) -> None:
    text = proposal({"目的": "状態を書き忘れた。"}).replace("status: draft\n", "")
    write(repo, PROPOSAL, text)
    result = check(repo)
    assert result.returncode == 1
    assert "見出し「# 範囲」が無い" in result.stderr


def test_other_types_are_not_checked(repo: Path) -> None:
    write(repo, ".okf/proposals/note.md", "---\ntype: Reference\n---\n\n# メモ\n")
    write(repo, ".okf/proposals/plain.md", "# 見出しだけ\n")
    result = check(repo)
    assert result.returncode == 0, result.stderr


def test_removing_heading_from_template_relaxes_the_rule(repo: Path) -> None:
    template = (repo / TEMPLATE_PATH).read_text(encoding="utf-8")
    without = template[: template.index("# 範囲外")] + template[template.index("# 受け入れ基準") :]
    write(repo, TEMPLATE_PATH, without)
    write(repo, PROPOSAL, proposal({k: v for k, v in FILLED.items() if k != "範囲外"}))
    result = check(repo)
    assert result.returncode == 0, result.stderr


def test_adding_heading_to_template_tightens_the_rule(repo: Path) -> None:
    template = (repo / TEMPLATE_PATH).read_text(encoding="utf-8")
    write(repo, TEMPLATE_PATH, template + "\n# 予算\n\n<使ってよい時間とお金。>\n")
    write(repo, PROPOSAL, proposal(FILLED))
    result = check(repo)
    assert result.returncode == 1
    assert "見出し「# 予算」が無い" in result.stderr


def test_project_without_template_or_proposals_is_skipped(repo: Path) -> None:
    write(repo, PROPOSAL, proposal({"目的": "節が足りない。"}))
    (repo / TEMPLATE_PATH).unlink()
    assert check(repo).returncode == 0
    shutil.rmtree(repo / ".okf")
    write(repo, TEMPLATE_PATH, TEMPLATE.read_text(encoding="utf-8"))
    assert check(repo).returncode == 0
