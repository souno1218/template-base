"""tools/template/check_template.py が、Python のプロジェクトの検査が見ない道具を拾うか。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_template


def test_extra_tools_skips_tools_checked_in_python_project(tmp_path: Path) -> None:
    for name in ("quality", "okf", "clean", "release"):
        (tmp_path / "tools" / name).mkdir(parents=True)
    (tmp_path / "tools" / "README.md").write_text("道具\n", encoding="utf-8")
    assert check_template.extra_tools(tmp_path) == ["tools/clean", "tools/release"]


def test_extra_tools_without_tools_dir(tmp_path: Path) -> None:
    assert check_template.extra_tools(tmp_path) == []
