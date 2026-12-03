"""Gradle の検査の設定が、わざと悪くしたコードを検出することを確かめる。

プロジェクトを一時ディレクトリに写し、悪い例のファイルを足して Gradle を回す。
検査の設定 (buildSrc・config/) を外したり壊したりすると、このテストが落ちる。
Gradle を回すので遅い (数十秒から数分)。
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
# 悪い例は、プロジェクトのパッケージ名に依らないよう、専用のパッケージに置く
PACKAGE = Path("src/main/java/qualitysamples")
# NullAway は @NullMarked のパッケージだけを見るので、悪い例のパッケージにも付ける
PACKAGE_INFO = "@NullMarked\npackage qualitysamples;\n\nimport org.jspecify.annotations.NullMarked;\n"
GRADLEW = "gradlew.bat" if os.name == "nt" else "./gradlew"

pytestmark = pytest.mark.skipif(
    shutil.which("java") is None, reason="Java が無いと Gradle を回せない"
)

# コンパイルは通るが、整形・命名・冗長さの検査で落ちる例
LINT_SAMPLES = {
    # 整形されていない (Spotless で落ちる)
    "Unformatted.java": "package qualitysamples;\nfinal class Unformatted { int  x=1; }\n",
    # メソッド名が大文字で始まる (Checkstyle の MethodName で落ちる)
    "BadName.java": (
        "package qualitysamples;\n\n"
        "final class BadName {\n\n"
        "  private BadName() {}\n\n"
        "  static int DoThing() {\n    return 1;\n  }\n}\n"
    ),
    # if で true と false を返し分けている (PMD の SimplifyBooleanReturns で落ちる)
    "Redundant.java": (
        "package qualitysamples;\n\n"
        "final class Redundant {\n\n"
        "  private Redundant() {}\n\n"
        "  static boolean isPositive(int value) {\n"
        "    if (value > 0) {\n      return true;\n    } else {\n      return false;\n    }\n"
        "  }\n}\n"
    ),
}

# コンパイルのときに Error Prone・NullAway で落ちる例
COMPILE_SAMPLES = {
    # @Nullable の無い戻り値で null を返す (NullAway で落ちる)
    "ReturnsNull.java": (
        "package qualitysamples;\n\n"
        "final class ReturnsNull {\n\n"
        "  private ReturnsNull() {}\n\n"
        "  static String name() {\n    return null;\n  }\n}\n"
    ),
    # 文字列を == で比べる (Error Prone の ReferenceEquality。警告だが -Werror で止まる)
    "StringCompare.java": (
        "package qualitysamples;\n\n"
        "final class StringCompare {\n\n"
        "  private StringCompare() {}\n\n"
        "  static boolean same(String left, String right) {\n    return left == right;\n  }\n}\n"
    ),
}


def copy_project(destination: Path) -> Path:
    ignore = shutil.ignore_patterns("build", ".gradle", ".git", ".venv", "__pycache__")
    shutil.copytree(ROOT, destination, ignore=ignore)
    return destination


def gradle(project: Path, *tasks: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(project / GRADLEW), "--no-daemon", "--continue", "--quiet", *tasks],
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
    )


def add_samples(project: Path, samples: dict[str, str]) -> None:
    (project / PACKAGE).mkdir(parents=True)
    (project / PACKAGE / "package-info.java").write_text(PACKAGE_INFO, encoding="utf-8")
    for name, source in samples.items():
        (project / PACKAGE / name).write_text(source, encoding="utf-8")


def test_lint_detects_bad_samples(tmp_path: Path) -> None:
    project = copy_project(tmp_path / "project")
    add_samples(project, LINT_SAMPLES)
    result = gradle(project, "spotlessCheck", "checkstyleMain", "pmdMain")
    output = result.stdout + result.stderr
    assert result.returncode != 0
    assert "Unformatted.java" in output
    assert "MethodName" in output
    assert "SimplifyBooleanReturns" in output


@pytest.mark.parametrize(
    ("sample", "marker"),
    [("ReturnsNull.java", "NullAway"), ("StringCompare.java", "ReferenceEquality")],
)
def test_compile_detects_bad_sample(tmp_path: Path, sample: str, marker: str) -> None:
    project = copy_project(tmp_path / "project")
    add_samples(project, {sample: COMPILE_SAMPLES[sample]})
    result = gradle(project, "compileJava")
    assert result.returncode != 0
    assert marker in result.stdout + result.stderr
