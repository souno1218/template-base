"""pyproject.toml の import-linter の契約が、依存の向きの違反を検出することを確かめる。

パッケージを一時ディレクトリに写し、違反する例を足して lint-imports を回す。
契約を外したり弱めたりすると、このテストが落ちる。
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"][
    "importlinter"
]["root_package"]
LINT_IMPORTS = Path(sys.executable).parent / "lint-imports"

# 違反する例。キーはパッケージからのパス、値は中身 ({pkg} をパッケージ名に置き換える)
CYCLE = {
    "qualitysample_a/__init__.py": "from {pkg}.qualitysample_b import b\na = 1\n",
    "qualitysample_b/__init__.py": "from {pkg}.qualitysample_a import a\nb = 1\n",
}
DOMAIN_USES_IO = {
    "qualitysample/__init__.py": "",
    "qualitysample/domain/__init__.py": "import sqlite3\n",
}
DOMAIN_USES_ADAPTERS = {
    "qualitysample/__init__.py": "",
    "qualitysample/adapters/__init__.py": "x = 1\n",
    "qualitysample/domain/__init__.py": "from {pkg}.qualitysample.adapters import x\n",
}

DOMAIN_USES_PYDANTIC = {
    "qualitysample/__init__.py": "",
    "qualitysample/domain/__init__.py": "import pydantic\n",
}


def lint_with(tmp_path: Path, samples: dict[str, str]) -> subprocess.CompletedProcess[str]:
    src = tmp_path / "src"
    shutil.copytree(ROOT / "src" / PACKAGE, src / PACKAGE)
    for name, text in samples.items():
        path = src / PACKAGE / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text.format(pkg=PACKAGE), encoding="utf-8")
    # 写したパッケージを、インストールしたものより先に見つけさせる
    env = os.environ | {"PYTHONPATH": str(src)}
    return subprocess.run(
        [str(LINT_IMPORTS), "--no-cache", "--no-logo"],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_contracts_pass_without_samples(tmp_path: Path) -> None:
    result = lint_with(tmp_path, {})
    assert result.returncode == 0, result.stdout


@pytest.mark.parametrize(
    ("samples", "contract"),
    [
        (CYCLE, "循環しない"),
        (DOMAIN_USES_IO, "IO・フレームワーク・adapters に依存しない"),
        (DOMAIN_USES_ADAPTERS, "IO・フレームワーク・adapters に依存しない"),
        (DOMAIN_USES_PYDANTIC, "Pydantic に依存しない"),
    ],
)
def test_contract_detects_violation(tmp_path: Path, samples: dict[str, str], contract: str) -> None:
    result = lint_with(tmp_path, samples)
    assert result.returncode != 0
    broken = [line for line in result.stdout.splitlines() if line.endswith("BROKEN")]
    assert any(contract in line for line in broken), result.stdout
