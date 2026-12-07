"""テンプレートからプロジェクトを作り、そのプロジェクトで検査が通ることを確かめる。

テンプレート (template/) はそのままでは動かせないので、言語ごとにプロジェクトを作って
tools/quality/check.py と、検査の道具のテスト (tools/quality/tests) を回す。
Python のプロジェクトの検査が見ない道具 (Java のクリーンアーキテクチャ版の tools/clean など) は、
ここで lint と型検査をする。
作業中の (commit していない) 変更も、テンプレートに含めて作る。

使い方 (Copier が要るので、この形で呼ぶ):
    uv run --no-project --with copier==9.19.1 python tools/template/check_template.py
    ... --language python          # 1 つの言語だけ
    ... --quick                    # 言語なしのプロジェクトで、commit 段の検査だけ (pre-commit 用)
    ... --update-from v0.1.0       # その版から作ったプロジェクトを、今の版に copier update する
    ... --keep /tmp/projects       # 作ったプロジェクトを消さずに残す
    ... --lowest                   # Python の依存を、pyproject.toml に書いた下限の版で入れる
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import copier

ROOT = Path(__file__).resolve().parents[2]
# java-clean は、Java でクリーンアーキテクチャを選んだもの
LANGUAGES = ("none", "python", "java", "java-clean")
CHECK = ["uv", "run", "--no-project", "python", "tools/quality/check.py"]
TOOL_TESTS = [
    *("uv", "run", "--no-project", "--with", "pytest", "--with", "pyyaml"),
    *("pytest", "-q", "-o", "addopts=", "tools/quality/tests"),
]
# tools/ の下で、Python のプロジェクトの検査 (ruff・ty) が見るもの。okf は外から取り込んだもの
TOOLS_CHECKED_ELSEWHERE = {"quality", "okf"}
RUFF = ["uv", "run", "--no-project", "--with", "ruff==0.17.6", "ruff"]
TY = ["uv", "run", "--no-project", "--with", "ty==1.1.0", "ty"]


def answers(language: str) -> dict[str, str]:
    """組み合わせごとの答え。名前は、テンプレートの既定の名前と違うものにする。"""
    language, _, architecture = language.partition("-")
    data = {"project_name": "sample-app", "language": language, "ci": "github"}
    if language == "python":
        data["package_name"] = "sample_app"
    if language == "java":
        data["java_package"] = "org.sample.app"
        data["architecture"] = architecture or "standard"
    return data


def render(destination: Path, data: dict[str, str], vcs_ref: str = "HEAD") -> None:
    copier.run_copy(
        str(ROOT),
        destination,
        data=data,
        vcs_ref=vcs_ref,
        defaults=True,
        unsafe=False,
        quiet=True,
    )


def run(command: list[str], cwd: Path) -> bool:
    print(f"[template] {cwd.name}: {' '.join(command)}", flush=True)
    # このスクリプトを動かす uv の環境を、作ったプロジェクトに持ち込まない
    env = {key: value for key, value in os.environ.items() if key != "VIRTUAL_ENV"}
    return subprocess.run(command, cwd=cwd, env=env, check=False).returncode == 0


def git_commit(project: Path, message: str) -> None:
    for args in (["add", "-A"], ["commit", "-q", "--no-verify", "-m", message]):
        subprocess.run(["git", *args], cwd=project, check=True)


def git_init(project: Path) -> None:
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=project, check=True)
    for key, value in (("user.name", "template-check"), ("user.email", "check@example.com")):
        subprocess.run(["git", "config", key, value], cwd=project, check=True)
    git_commit(project, "テンプレートから作る")


def extra_tools(project: Path) -> list[str]:
    """Python のプロジェクトの検査が見ない、道具のディレクトリ (tools/ からの名前の順)。"""
    tools = project / "tools"
    if not tools.is_dir():
        return []
    return sorted(
        f"tools/{path.name}"
        for path in tools.iterdir()
        if path.is_dir() and path.name not in TOOLS_CHECKED_ELSEWHERE
    )


def check_extra_tools(project: Path) -> bool:
    """道具を、できるプロジェクトと同じ ruff のルール (ruff.toml) と ty で検査する。"""
    paths = extra_tools(project)
    if not paths:
        return True
    config = ["--config", str(ROOT / "ruff.toml")]
    commands = [
        [*RUFF, "check", *config, *paths],
        [*RUFF, "format", "--check", *config, *paths],
        # 道具は tools/quality の部品 (module_map など) を import する
        [*TY, "check", "--python-version", "3.12", "--extra-search-path", "tools/quality", *paths],
    ]
    return all([run(command, project) for command in commands])


def lock_lowest(project: Path) -> bool:
    """直接の依存を、pyproject.toml に書いた下限の版で uv.lock に固定する。

    このあとの uv run が uv.lock を最新の版で作り直さないように、UV_FROZEN を立てる
    (立てないと、uv.lock の選び方が既定と違うので、作り直される)。
    `uv run --no-project --with` で一時的に入れる道具は、uv.lock を使わないので下限の版にならない。
    """
    if not run(["uv", "lock", "--resolution", "lowest-direct"], project):
        return False
    os.environ["UV_FROZEN"] = "1"
    return True


def check_project(project: Path, *, quick: bool) -> bool:
    if quick:
        return run([*CHECK, "--stage", "commit"], project)
    return run(CHECK, project) and run(TOOL_TESTS, project) and check_extra_tools(project)


def update_project(project: Path, data: dict[str, str]) -> bool:
    """前の版から作ったプロジェクトを、今の版 (作業中の変更を含む) に更新する。

    新しい版で足した質問にも、同じ答え (data) を渡す。
    """
    copier.run_update(project, data=data, vcs_ref="HEAD", defaults=True, overwrite=True, quiet=True)
    leftovers = [
        path.relative_to(project).as_posix()
        for path in project.rglob("*")
        if path.is_file() and ".git" not in path.parts and has_conflict(path)
    ]
    if leftovers:
        print(f"[template] {project.name}: 衝突が残った: {leftovers}", file=sys.stderr)
        return False
    # 同じ版への更新 (タグを付けた commit の CI など) では、変わるものが無い
    changed = subprocess.run(
        ["git", "status", "--porcelain"], cwd=project, check=True, capture_output=True, text=True
    ).stdout
    if changed:
        git_commit(project, "テンプレートを更新する")
    return True


def has_conflict(path: Path) -> bool:
    """衝突の .rej か、衝突の印 (<<<<<<<) が残っているか。"""
    if path.suffix == ".rej":
        return True
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return False
    return any(line.startswith(("<<<<<<< ", ">>>>>>> ")) for line in lines)


@contextmanager
def workspace(keep: Path | None) -> Iterator[Path]:
    if keep:
        keep.mkdir(parents=True, exist_ok=True)
        yield keep
        return
    path = Path(tempfile.mkdtemp(prefix="template-check-"))
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def check_language(base: Path, language: str, args: argparse.Namespace) -> bool:
    project = base / f"{language}-project"
    if project.exists():
        shutil.rmtree(project)
    render(project, answers(language), vcs_ref=args.update_from or "HEAD")
    git_init(project)
    if args.update_from and not update_project(project, answers(language)):
        return False
    if args.lowest and (project / "pyproject.toml").is_file() and not lock_lowest(project):
        return False
    return check_project(project, quick=args.quick)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--language", choices=LANGUAGES, action="append", help="言語 (複数可)")
    parser.add_argument("--quick", action="store_true", help="言語なしで、commit 段の検査だけ")
    parser.add_argument("--update-from", metavar="REF", help="この版から作って更新する")
    parser.add_argument("--keep", type=Path, help="作ったプロジェクトを置くディレクトリ")
    parser.add_argument(
        "--lowest",
        action="store_true",
        help="Python の依存を、下限の版で入れる (新しい版がまだ入らない会社のミラーで動くか)",
    )
    args = parser.parse_args(argv)
    languages = args.language or (["none"] if args.quick else list(LANGUAGES))

    failed = []
    with workspace(args.keep) as base:
        for language in languages:
            if not check_language(base, language, args):
                failed.append(language)
    if failed:
        print(f"[template] 失敗した言語: {', '.join(failed)}", file=sys.stderr)
        return 1
    print(f"[template] {len(languages)} 個の言語で、作ったプロジェクトが検査を通った")
    return 0


if __name__ == "__main__":
    sys.exit(main())
