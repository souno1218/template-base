"""決まりを変えた branch に、判断の記録 (Decision) があるかを確かめる。

比べる branch (config.toml の compare_branch) から HEAD までに、対象のファイル
(config.toml の decision_required_paths) の変更があれば、`.okf/decisions/` の
Decision の追加か変更を求める。index.md だけの変更は、記録とみなさない。

記録の要らない変更は、commit message に `No-Decision: <理由>` の行を書くと通る。
比べる branch が無ければ (作ったばかりのリポジトリなど)、理由を出して飛ばす。
内容が正しいかは確かめられないので、レビューで見る。

使い方:
    uv run --no-project python tools/quality/decision_record.py
    uv run --no-project python tools/quality/decision_record.py --root . --path 'template/*'
"""

from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
import tomllib
from pathlib import Path

from check import QUALITY_DIR, ROOT, decode_text

CONFIG = QUALITY_DIR / "config.toml"
DECISIONS = ".okf/decisions/"
NO_DECISION = re.compile(r"^No-Decision:[ \t]*(\S.*)$", re.MULTILINE)


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-c", "core.quotePath=false", *args], cwd=root, check=True, capture_output=True
    )
    return decode_text(result.stdout)


def has_ref(root: Path, ref: str) -> bool:
    command = ["git", "rev-parse", "--verify", "--quiet", ref]
    return subprocess.run(command, cwd=root, capture_output=True, check=False).returncode == 0


def changed_files(root: Path, base: str) -> list[tuple[str, str]]:
    """base と分かれてから HEAD までの (状態, パス)。名前の変更は、削除と追加にする。"""
    out = git(root, "diff", "--name-status", "--no-renames", "--relative", f"{base}...HEAD")
    return [(line[0], line.split("\t")[-1]) for line in out.splitlines()]


def is_decision(status: str, path: str) -> bool:
    return (
        status != "D"
        and path.startswith(DECISIONS)
        and path.endswith(".md")
        and not path.endswith("/index.md")
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT, help="プロジェクトの根")
    parser.add_argument(
        "--path",
        action="append",
        help="対象のファイルの型 (何度も書ける)。指定すると、config.toml の一覧の代わりに使う",
    )
    args = parser.parse_args(argv)
    config = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
    patterns = args.path or [str(p) for p in config.get("decision_required_paths", [])]
    base = str(config.get("compare_branch", "origin/main"))
    if not has_ref(args.root, base):
        print(f"[decision-record] {base} が無いので、飛ばす", file=sys.stderr)
        return 0

    changes = changed_files(args.root, base)
    targets = [path for _, path in changes if any(fnmatch.fnmatch(path, p) for p in patterns)]
    if not targets or any(is_decision(status, path) for status, path in changes):
        return 0
    reasons = NO_DECISION.findall(git(args.root, "log", "--format=%B", f"{base}..HEAD"))
    if reasons:
        for reason in reasons:
            print(f"[decision-record] 記録なしで通す: {reason}")
        return 0
    print("[decision-record] 次の変更に、判断の記録が無い:", file=sys.stderr)
    for path in targets:
        print(f"  - {path}", file=sys.stderr)
    print(
        f"  {DECISIONS} に Decision を書くか、記録が要らないなら commit message に"
        " `No-Decision: <理由>` の行を書く",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
