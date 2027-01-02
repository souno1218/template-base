"""tools/quality/module_map.py が、モジュールの地図とコードの食い違いを見つけることを確かめる。"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

QUALITY = Path(__file__).resolve().parents[1]
MAP = ".okf/architecture/module-map.md"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """module_map.py を写した、空のプロジェクト。"""
    (tmp_path / "tools" / "quality").mkdir(parents=True)
    for name in ("module_map.py", "check.py"):
        shutil.copy(QUALITY / name, tmp_path / "tools" / "quality" / name)
    return tmp_path


def write(repo: Path, path: str, text: str = "") -> None:
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(text, encoding="utf-8")


def write_map(repo: Path, *places: str) -> None:
    rows = "".join(f"| `{place}` | 役割 | なし |\n" for place in places)
    write(repo, MAP, "# 構造\n\n| 場所 | 役割 | 使い回す部品 |\n|---|---|---|\n" + rows)


def check(repo: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(repo / "tools" / "quality" / "module_map.py")],
        cwd=repo,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


def test_map_matching_python_package_passes(repo: Path) -> None:
    write(repo, "src/app/__init__.py")
    write(repo, "src/app/billing/__init__.py")
    write(repo, "src/app/__pycache__/x.pyc")
    write(repo, "src/app.egg-info/PKG-INFO")
    write_map(repo, "src/app/", "src/app/billing/", "tests/")
    write(repo, "tests/test_x.py")
    result = check(repo)
    assert result.returncode == 0, result.stderr


def test_feature_missing_from_map_fails(repo: Path) -> None:
    write(repo, "src/app/__init__.py")
    write(repo, "src/app/billing/__init__.py")
    write_map(repo, "src/app/")
    result = check(repo)
    assert result.returncode == 1
    assert "地図に無い: src/app/billing/" in result.stderr


def test_place_removed_from_code_fails(repo: Path) -> None:
    write(repo, "src/app/__init__.py")
    write_map(repo, "src/app/", "src/app/old/")
    result = check(repo)
    assert result.returncode == 1
    assert "地図にあるが、無い: src/app/old" in result.stderr


def test_java_package_is_found_below_main_java(repo: Path) -> None:
    write(repo, "src/main/java/org/sample/app/App.java")
    write(repo, "src/main/java/org/sample/app/order/Order.java")
    write(repo, "src/test/java/org/sample/app/AppTest.java")
    write_map(repo, "src/main/java/org/sample/app/")
    result = check(repo)
    assert result.returncode == 1
    assert "地図に無い: src/main/java/org/sample/app/order/" in result.stderr
    assert "src/test" not in result.stderr


def test_missing_map_fails_only_when_there_is_code(repo: Path) -> None:
    assert check(repo).returncode == 0
    write(repo, "src/app/__init__.py")
    result = check(repo)
    assert result.returncode == 1
    assert "が無い" in result.stderr


def test_placeholder_rows_are_ignored(repo: Path) -> None:
    write(repo, MAP, "| 場所 | 役割 |\n|---|---|\n| <場所> | <役割> |\n")
    assert check(repo).returncode == 0


def test_source_file_below_package_must_be_mapped(repo: Path) -> None:
    write(repo, "src/app/__init__.py")
    write(repo, "src/app/report.py")
    write_map(repo, "src/app/")
    assert "地図に無い: src/app/report.py" in check(repo).stderr
    write_map(repo, "src/app/", "src/app/report.py")
    assert check(repo).returncode == 0
