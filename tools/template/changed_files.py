"""テンプレートの 2 つの版のあいだで、変わったファイルと消えたファイルを一覧にする。

会社の GitLab に置いたテンプレートの写しを、新しい版に合わせるときに使う。
一覧のファイルを 1 つずつ運び、消えたファイルを消してから、写しにも同じ版のタグを付ける。

使い方:
    python tools/template/changed_files.py v0.1.0 v0.2.0
    # 変わったファイルを、ディレクトリに写す
    python tools/template/changed_files.py v0.1.0 v0.2.0 --export /tmp/v0.2.0
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-c", "core.quotePath=false", *args],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    ).stdout


def changes(old: str, new: str) -> tuple[list[str], list[str]]:
    """(足したか変えたファイル, 消したファイル)。名前の変更は、削除と追加に分ける。"""
    changed, deleted = [], []
    for line in git("diff", "--name-status", "--no-renames", old, new).splitlines():
        status, path = line.split("\t", 1)
        (deleted if status == "D" else changed).append(path)
    return changed, deleted


def export(new: str, paths: list[str], destination: Path) -> None:
    for path in paths:
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        content = subprocess.run(
            ["git", "show", f"{new}:{path}"], cwd=ROOT, check=True, capture_output=True
        ).stdout
        target.write_bytes(content)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("old", help="前の版 (タグか commit)")
    parser.add_argument("new", help="新しい版 (タグか commit)")
    parser.add_argument("--export", type=Path, help="変わったファイルを、このディレクトリに写す")
    args = parser.parse_args(argv)

    changed, deleted = changes(args.old, args.new)
    print(f"# {args.old} → {args.new}\n")
    print(f"## 足したか変えたファイル ({len(changed)})\n")
    print("\n".join(f"- {path}" for path in changed) or "なし")
    print(f"\n## 消したファイル ({len(deleted)})\n")
    print("\n".join(f"- {path}" for path in deleted) or "なし")
    if args.export:
        export(args.new, changed, args.export)
        print(f"\n{len(changed)} 個のファイルを {args.export} に写した", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
