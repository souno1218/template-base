"""重複の検出 (pylint の duplicate-code) が、コードの重複を見つけることを確かめる。

tools/quality/profiles/python.toml の duplication の検査と同じ引数で、
一時ディレクトリの src/ を見る。
検査を外したり、基準をゆるめたりすると、このテストが落ちる。
"""

from __future__ import annotations

import shlex
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools" / "quality" / "profiles" / "python.toml"

# 6 行の同じ処理 (検査の下限 min-similarity-lines と同じ行数)
BODY = """\
    total = 0
    for value in values:
        if value > 10:
            total += value * 2
        else:
            total += value
    return total
"""
IMPORTS = "import json\nimport os\nimport re\nimport sys\nfrom pathlib import Path\n"


def pylint_args() -> list[str]:
    """profile の duplication の検査の、pylint に渡す引数。"""
    checks = tomllib.loads(PROFILE.read_text(encoding="utf-8"))["checks"]
    (command,) = next(check["run"] for check in checks if check["name"] == "duplication")
    words = shlex.split(command)
    return words[words.index("pylint") + 1 :]


def run_pylint(tmp_path: Path, sources: dict[str, str]) -> subprocess.CompletedProcess[str]:
    for name, source in sources.items():
        (tmp_path / "src" / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / "src" / name).write_text(source, encoding="utf-8")
    return subprocess.run(
        [sys.executable, "-m", "pylint", *pylint_args()],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )


def test_duplicated_code_is_detected(tmp_path: Path) -> None:
    first = f"def total(values):\n{BODY}"
    second = first.replace("total(", "sum_of(")
    result = run_pylint(tmp_path, {"first.py": first, "second.py": second})
    assert result.returncode != 0, result.stdout
    assert "duplicate-code" in result.stdout


def test_short_similar_code_passes(tmp_path: Path) -> None:
    short = "def f(values):\n    total = 0\n    for value in values:\n        total += value\n"
    result = run_pylint(tmp_path, {"first.py": short, "second.py": short.replace("f(", "g(")})
    assert result.returncode == 0, result.stdout


def test_same_imports_are_not_counted(tmp_path: Path) -> None:
    sources = {
        "first.py": IMPORTS + "\nVALUE = (json, os, re, sys, Path, 1)\n",
        "second.py": IMPORTS + "\nOTHER = (json, os, re, sys, Path, 2)\n",
    }
    result = run_pylint(tmp_path, sources)
    assert result.returncode == 0, result.stdout
