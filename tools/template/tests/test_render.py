"""テンプレートから、選んだ言語と CI のファイルだけが入ったプロジェクトができることを確かめる。

ここでは作るだけで、検査は回さない (検査を回すのは tools/template/check_template.py)。
"""

from __future__ import annotations

import itertools
from pathlib import Path

import copier
import pytest

ROOT = Path(__file__).resolve().parents[3]

LANGUAGE_FILES = {
    "python": [
        "pyproject.toml",
        ".python-version",
        "src/sample_app/__init__.py",
        "tests/test_smoke.py",
        "src/sample_app/allocation.py",
        "tests/test_allocation.py",
        "tests/quality/test_lint_rules.py",
        "tests/quality/test_import_rules.py",
        "tests/quality/test_mutation_rules.py",
        "tests/quality/test_duplication_rules.py",
        ".github/instructions/python.instructions.md",
    ],
    "java": [
        "build.gradle.kts",
        "settings.gradle.kts",
        "gradlew",
        "buildSrc/src/main/kotlin/quality-conventions.gradle.kts",
        "config/checkstyle/checkstyle.xml",
        "src/main/java/org/sample/app/App.java",
        "src/main/java/org/sample/app/package-info.java",
        "src/test/java/org/sample/app/AppTest.java",
        "src/test/java/org/sample/app/ArchitectureTest.java",
        "tools/quality/tests/test_java_rules.py",
        ".github/instructions/java.instructions.md",
    ],
}
CI_FILES = {"github": [".github/workflows/ci.yml"], "gitlab": [".gitlab-ci.yml"]}
COMMON_FILES = [
    ".copier-answers.yml",
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    ".gitattributes",
    ".gitignore",
    ".pre-commit-config.yaml",
    ".okf/index.md",
    ".okf/architecture/dependencies.md",
    ".okf/architecture/module-map.md",
    ".okf/references/glossary.md",
    ".okf/specs/overview.md",
    ".claude/settings.json",
    "tools/quality/decision_record.py",
    "tools/quality/doc_links.py",
    "tools/quality/check.py",
    "tools/quality/guard.py",
    "tools/quality/module_map.py",
    "tools/quality/mutation.py",
    "tools/quality/proposal_sections.py",
    "tools/okf/templates/proposal.md.tmpl",
    "docs/rules/review/common.md",
    "docs/template-updates.md",
]


# 書き換え忘れの名前と、Jinja の書き残し
LEFTOVERS = ("project-name", "project_name", "com.example.projectname", "{{", "{%")


CLEAN_FILES = [
    "src/main/java/org/sample/app/todo/usecase/AddTodo.java",
    "src/main/java/org/sample/app/todo/domain/package-info.java",
    "src/test/java/org/sample/app/todo/usecase/AddTodoTest.java",
    "tools/clean/new_usecase.py",
]


def answers(language: str, ci: str) -> dict[str, str]:
    data = {"project_name": "sample-app", "language": language, "ci": ci}
    if language == "python":
        data["package_name"] = "sample_app"
    if language == "java":
        data["java_package"] = "org.sample.app"
    return data


def render(destination: Path, data: dict[str, str]) -> Path:
    copier.run_copy(str(ROOT), destination, data=data, vcs_ref="HEAD", defaults=True, quiet=True)
    return destination


def files(project: Path) -> set[str]:
    return {p.relative_to(project).as_posix() for p in project.rglob("*") if p.is_file()}


@pytest.mark.parametrize(
    ("language", "ci"), list(itertools.product(["none", "python", "java"], CI_FILES | {"none": []}))
)
def test_only_chosen_files_are_rendered(tmp_path: Path, language: str, ci: str) -> None:
    project = render(tmp_path / "project", answers(language, ci))
    rendered = files(project)

    for name in COMMON_FILES:
        assert name in rendered
    for lang, names in LANGUAGE_FILES.items():
        for name in names:
            assert (name in rendered) == (lang == language), name
    for kind, names in CI_FILES.items():
        for name in names:
            assert (name in rendered) == (kind == ci), name
    assert not [name for name in rendered if name.endswith(".jinja") or "{" in name]
    # 選ばなかった言語のディレクトリが、空のまま残っていない
    empty = [
        d.relative_to(project).as_posix()
        for d in project.rglob("*")
        if d.is_dir() and not any(d.iterdir())
    ]
    assert not empty


@pytest.mark.parametrize("language", ["none", "python", "java"])
def test_names_are_filled_in(tmp_path: Path, language: str) -> None:
    project = render(tmp_path / "project", answers(language, "github"))
    readme = (project / "README.md").read_text(encoding="utf-8")
    assert readme.startswith("# sample-app\n")
    for name in files(project):
        if name.startswith("tools/") or name == ".copier-answers.yml":
            continue
        try:
            text = (project / name).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # gradle-wrapper.jar などのバイナリ
        for leftover in LEFTOVERS:
            assert leftover not in text, (name, leftover)
    answers_file = (project / ".copier-answers.yml").read_text(encoding="utf-8")
    assert f"language: {language}" in answers_file


@pytest.mark.parametrize("architecture", ["standard", "clean"])
def test_clean_architecture_files_only_when_chosen(tmp_path: Path, architecture: str) -> None:
    data = answers("java", "none") | {"architecture": architecture}
    project = render(tmp_path / "project", data)
    rendered = files(project)
    for name in CLEAN_FILES:
        assert (name in rendered) == (architecture == "clean"), name
    arch_test = project / "src/test/java/org/sample/app/ArchitectureTest.java"
    assert ("LAYERS_DEPEND_INWARD" in arch_test.read_text(encoding="utf-8")) == (
        architecture == "clean"
    )
    module_map = (project / ".okf/architecture/module-map.md").read_text(encoding="utf-8")
    assert ("/todo/" in module_map) == (architecture == "clean")
    assert (project / ".okf/specs/todo.md").exists() == (architecture == "clean")


def test_java_package_sets_group_and_main_class(tmp_path: Path) -> None:
    project = render(tmp_path / "project", answers("java", "none"))
    build = (project / "build.gradle.kts").read_text(encoding="utf-8")
    assert 'group = "org.sample"' in build
    assert 'mainClass = "org.sample.app.App"' in build


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("project_name", "Sample App"),
        ("package_name", "sample-app"),
        ("java_package", "Sample"),
    ],
)
def test_invalid_names_are_rejected(tmp_path: Path, key: str, value: str) -> None:
    language = "java" if key == "java_package" else "python"
    data = answers(language, "none") | {key: value}
    with pytest.raises(ValueError, match="英小文字"):
        render(tmp_path / "project", data)
