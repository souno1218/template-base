"""Gradle の検査の設定が、わざと悪くしたコードを検出することを確かめる。

プロジェクトを一時ディレクトリに写し、悪い例のファイルを足して Gradle を回す。
検査の設定 (buildSrc・config/) を外したり壊したりすると、このテストが落ちる。
Gradle を回すので遅い (数十秒から数分)。
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree

import pytest

ROOT = Path(__file__).resolve().parents[3]
# 悪い例は、プロジェクトのパッケージ名に依らないよう、専用のパッケージに置く
PACKAGE = Path("src/main/java/qualitysamples")
# NullAway は @NullMarked のパッケージだけを見るので、悪い例のパッケージにも付ける
PACKAGE_INFO = (
    "@NullMarked\npackage qualitysamples;\n\nimport org.jspecify.annotations.NullMarked;\n"
)
GRADLEW = "gradlew.bat" if os.name == "nt" else "./gradlew"
# クリーンアーキテクチャ (copier の architecture: clean) を選んだプロジェクトか
CLEAN = (ROOT / "tools" / "clean" / "new_usecase.py").exists()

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
        # Java は OS の文字コードで出力する。読めない文字があっても、テストは止めない
        text=True,
        errors="replace",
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


# 依存の向きの検査 (ArchitectureTest) で落ちる例。キーはプロジェクトのパッケージからのパス、
# 値は中身 ({pkg} をプロジェクトのパッケージ名に置き換える)
CYCLE = {
    "qualitysamplea/A.java": (
        "package {pkg}.qualitysamplea;\n\nimport {pkg}.qualitysampleb.B;\n\n"
        "public final class A {{\n\n  private A() {{}}\n\n"
        "  public static int base() {{\n    return 1;\n  }}\n\n"
        "  public static int value() {{\n    return B.base() + 1;\n  }}\n}}\n"
    ),
    "qualitysampleb/B.java": (
        "package {pkg}.qualitysampleb;\n\nimport {pkg}.qualitysamplea.A;\n\n"
        "public final class B {{\n\n  private B() {{}}\n\n"
        "  public static int base() {{\n    return 2;\n  }}\n\n"
        "  public static int value() {{\n    return A.base() + 1;\n  }}\n}}\n"
    ),
}
DOMAIN_USES_IO = {
    "qualitysample/domain/UsesSql.java": (
        "package {pkg}.qualitysample.domain;\n\nimport java.sql.Connection;\n"
        "import java.sql.SQLException;\n\n"
        "public final class UsesSql {{\n\n  private UsesSql() {{}}\n\n"
        "  public static boolean isOpen(Connection connection) throws SQLException {{\n"
        "    return !connection.isClosed();\n  }}\n}}\n"
    ),
}
DOMAIN_USES_ADAPTERS = {
    "qualitysample/adapters/Db.java": (
        "package {pkg}.qualitysample.adapters;\n\n"
        "public final class Db {{\n\n  private Db() {{}}\n\n"
        "  public static int read() {{\n    return 1;\n  }}\n}}\n"
    ),
    "qualitysample/domain/UsesAdapter.java": (
        "package {pkg}.qualitysample.domain;\n\nimport {pkg}.qualitysample.adapters.Db;\n\n"
        "public final class UsesAdapter {{\n\n  private UsesAdapter() {{}}\n\n"
        "  public static int load() {{\n    return Db.read();\n  }}\n}}\n"
    ),
}


def project_package(project: Path) -> str:
    """ArchitectureTest.java の package 文から、プロジェクトのパッケージ名を読む。"""
    test_file = next((project / "src" / "test" / "java").rglob("ArchitectureTest.java"))
    for line in test_file.read_text(encoding="utf-8").splitlines():
        if line.startswith("package "):
            return line.removeprefix("package ").rstrip(";").strip()
    raise AssertionError(f"{test_file} に package 文が無い")


@pytest.mark.parametrize(
    ("samples", "rules"),
    [
        (CYCLE, {"FEATURES_ARE_FREE_OF_CYCLES"}),
        (DOMAIN_USES_IO, {"DOMAIN_DOES_NOT_DEPEND_ON_IO"}),
        # クリーンアーキテクチャでは、層の向き (domain → adapters) の違反でもある
        (
            DOMAIN_USES_ADAPTERS,
            {"DOMAIN_DOES_NOT_DEPEND_ON_IO"} | ({"LAYERS_DEPEND_INWARD"} if CLEAN else set()),
        ),
    ],
)
def test_architecture_test_detects_violation(
    tmp_path: Path, samples: dict[str, str], rules: set[str]
) -> None:
    project = copy_project(tmp_path / "project")
    package = project_package(project)
    base = project / "src" / "main" / "java" / Path(*package.split("."))
    for name, source in samples.items():
        path = base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source.format(pkg=package), encoding="utf-8")
    result = gradle(project, "test", "--tests", "*ArchitectureTest")
    assert result.returncode != 0, result.stdout + result.stderr
    assert failed_tests(project) == rules


def failed_tests(project: Path) -> set[str]:
    """JUnit の結果 (XML) から、失敗したテストの名前を読む。"""
    failed = set()
    for report in (project / "build" / "test-results" / "test").glob("*.xml"):
        for case in ElementTree.parse(report).getroot().iter("testcase"):
            if case.find("failure") is not None:
                failed.add(case.get("name", ""))
    return failed


# ミューテーションテスト (tools/quality/mutation.py と PIT) で、生き残る変異が出る例
MUTATION_CODE = (
    "package qualitysamples;\n\n"
    "/** 価格の計算。 */\n"
    "public final class Pricing {\n\n"
    "  private static final int DISCOUNT_COUNT = 10;\n\n"
    "  private Pricing() {}\n\n"
    "  /** 10 個以上なら 1 割引く。 */\n"
    "  public static int totalPrice(int unitPrice, int count) {\n"
    "    int total = unitPrice * count;\n"
    "    if (count >= DISCOUNT_COUNT) {\n"
    "      return total * 9 / 10;\n"
    "    }\n"
    "    return total;\n"
    "  }\n}\n"
)
# 割引の境目 (10 個) を確かめていない弱いテスト
WEAK_MUTATION_TEST = (
    "package qualitysamples;\n\n"
    "import static org.junit.jupiter.api.Assertions.assertEquals;\n\n"
    "import org.junit.jupiter.api.Test;\n\n"
    "class PricingTest {\n\n"
    "  @Test\n"
    "  void totalPrice() {\n"
    "    assertEquals(300, Pricing.totalPrice(100, 3));\n"
    "  }\n}\n"
)


def git(project: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=project, check=True, capture_output=True)


def test_mutation_reports_survivors_on_changed_lines(tmp_path: Path) -> None:
    project = copy_project(tmp_path / "project")
    git(project, "init", "-q", "-b", "main")
    git(project, "add", "-A")
    git(project, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "init")
    git(project, "update-ref", "refs/remotes/origin/main", "HEAD")
    add_samples(project, {"Pricing.java": MUTATION_CODE})
    test_dir = project / "src" / "test" / "java" / "qualitysamples"
    test_dir.mkdir(parents=True)
    (test_dir / "PricingTest.java").write_text(WEAK_MUTATION_TEST, encoding="utf-8")

    result = subprocess.run(
        [sys.executable, "tools/quality/mutation.py", "--tool", "pit"],
        cwd=project,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    pricing = "src/main/java/qualitysamples/Pricing.java"
    assert f"{pricing}:13 生き残った: totalPrice: changed conditional boundary" in result.stdout
    assert f"{pricing}:14 テストが無い" in result.stdout


# property-based テスト (jqwik) が、具体的な値の例では見落とす誤りを見つける例。
# 割り切れないときに、合計が total にならない (端数を捨てている)
PROPERTY_CODE = (
    "package qualitysamples;\n\n"
    "import java.util.Arrays;\n\n"
    "/** 分け方。 */\n"
    "public final class Split {\n\n"
    "  private Split() {}\n\n"
    "  /** total を count 個に、なるべく均等に分ける。 */\n"
    "  public static int[] splitEvenly(int total, int count) {\n"
    "    int[] parts = new int[count];\n"
    "    Arrays.fill(parts, total / count);\n"
    "    return parts;\n"
    "  }\n}\n"
)
PROPERTY_TEST = (
    "package qualitysamples;\n\n"
    "import static org.junit.jupiter.api.Assertions.assertArrayEquals;\n"
    "import static org.junit.jupiter.api.Assertions.assertEquals;\n\n"
    "import java.util.stream.IntStream;\n"
    "import net.jqwik.api.ForAll;\n"
    "import net.jqwik.api.Property;\n"
    "import net.jqwik.api.constraints.IntRange;\n"
    "import org.junit.jupiter.api.Test;\n\n"
    "class SplitTest {\n\n"
    "  @Test\n"
    "  void splitEvenly() {\n"
    "    assertArrayEquals(new int[] {3, 3, 3}, Split.splitEvenly(9, 3));\n"
    "  }\n\n"
    "  @Property\n"
    "  void keepsTotal(\n"
    "      @ForAll @IntRange(max = 10_000) int total,\n"
    "      @ForAll @IntRange(min = 1, max = 100) int count) {\n"
    "    assertEquals(total, IntStream.of(Split.splitEvenly(total, count)).sum());\n"
    "  }\n}\n"
)


def test_property_test_finds_counterexample(tmp_path: Path) -> None:
    project = copy_project(tmp_path / "project")
    add_samples(project, {"Split.java": PROPERTY_CODE})
    test_dir = project / "src" / "test" / "java" / "qualitysamples"
    test_dir.mkdir(parents=True)
    (test_dir / "SplitTest.java").write_text(PROPERTY_TEST, encoding="utf-8")

    result = gradle(project, "test")
    assert result.returncode != 0, result.stdout + result.stderr
    # 例のテストは通り、性質のテストだけが反例を見つけて落ちる
    assert failed_tests(project) == {"keepsTotal"}


# 重複の検出 (CPD) の例。テストのクラスでよく並ぶ import は、それだけで 50 トークンを超える
DUPLICATE_IMPORTS = "".join(
    f"import java.util.{name};\n"
    for name in ("List", "Map", "Set", "Optional", "HashMap", "ArrayList", "Objects", "Collections")
)
DUPLICATE_METHOD = """
  static int total(List<Integer> values, Map<String, Integer> weights) {
    int sum = 0;
    for (int value : values) {
      if (value > 10) {
        sum += value * weights.getOrDefault("big", 2);
      } else {
        sum += value * weights.getOrDefault("small", 1);
      }
    }
    return sum;
  }
"""


def duplicated_classes(body: str) -> dict[str, str]:
    """同じ import と中身 (body) を持つ 2 つのクラス。"""
    return {
        f"{name}.java": f"package qualitysamples;\n\n{DUPLICATE_IMPORTS}\nfinal class {name} {{\n{body}}}\n"
        for name in ("First", "Second")
    }


def test_cpd_detects_duplicated_code(tmp_path: Path) -> None:
    project = copy_project(tmp_path / "project")
    add_samples(project, duplicated_classes(DUPLICATE_METHOD))
    result = gradle(project, "cpdCheck")
    output = result.stdout + result.stderr
    assert result.returncode != 0, output
    assert "First.java" in output
    assert "Second.java" in output


def test_cpd_does_not_count_same_imports(tmp_path: Path) -> None:
    project = copy_project(tmp_path / "project")
    add_samples(project, duplicated_classes(""))
    result = gradle(project, "cpdCheck")
    assert result.returncode == 0, result.stdout + result.stderr


clean_only = pytest.mark.skipif(not CLEAN, reason="architecture: clean のときだけ")

# 層の向きの検査で落ちる例 (値の {pkg} はプロジェクトのパッケージ名)
DOMAIN_USES_USECASE = {
    "qualitysample/usecase/Port.java": (
        "package {pkg}.qualitysample.usecase;\n\n"
        "/** 例。 */\npublic interface Port {{\n\n  /** 例。 */\n  int read();\n}}\n"
    ),
    "qualitysample/domain/UsesPort.java": (
        "package {pkg}.qualitysample.domain;\n\nimport {pkg}.qualitysample.usecase.Port;\n\n"
        "public final class UsesPort {{\n\n  private UsesPort() {{}}\n\n"
        "  public static int load(Port port) {{\n    return port.read();\n  }}\n}}\n"
    ),
}
USECASE_USES_IO = {
    "qualitysample/usecase/UsesSql.java": (
        "package {pkg}.qualitysample.usecase;\n\nimport java.sql.Connection;\n"
        "import java.sql.SQLException;\n\n"
        "public final class UsesSql {{\n\n  private UsesSql() {{}}\n\n"
        "  public static boolean isOpen(Connection connection) throws SQLException {{\n"
        "    return !connection.isClosed();\n  }}\n}}\n"
    ),
}


@clean_only
@pytest.mark.parametrize(
    ("samples", "rules"),
    [
        (DOMAIN_USES_USECASE, {"LAYERS_DEPEND_INWARD"}),
        (USECASE_USES_IO, {"USECASE_DOES_NOT_DEPEND_ON_IO"}),
    ],
)
def test_clean_architecture_test_detects_violation(
    tmp_path: Path, samples: dict[str, str], rules: set[str]
) -> None:
    test_architecture_test_detects_violation(tmp_path, samples, rules)


@clean_only
def test_new_usecase_scaffold_passes_lint(tmp_path: Path) -> None:
    project = copy_project(tmp_path / "project")
    script = [sys.executable, "tools/clean/new_usecase.py", "order", "PlaceOrder"]
    created = subprocess.run(
        [*script, "--port", "OrderRepository"],
        cwd=project,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )
    assert created.returncode == 0, created.stdout + created.stderr

    base = project / "src" / "main" / "java" / Path(*project_package(project).split("."))
    for name in ("PlaceOrder.java", "OrderRepository.java", "package-info.java"):
        assert (base / "order" / "usecase" / name).is_file(), name
    module_map = (project / ".okf" / "architecture" / "module-map.md").read_text("utf-8")
    assert "/order/` |" in module_map
    result = gradle(
        project, "spotlessCheck", "checkstyleMain", "checkstyleTest", "pmdMain", "pmdTest"
    )
    assert result.returncode == 0, result.stdout + result.stderr
    # 同じものをもう一度は作らない
    again = subprocess.run(script, cwd=project, capture_output=True, encoding="utf-8", check=False)
    assert again.returncode != 0
    assert "もうある" in again.stderr
