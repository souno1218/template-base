"""モジュールの地図 (.okf/architecture/module-map.md) が、コードと食い違っていないかを確かめる。

地図の表の 1 列目に `場所` の形で書いたパスを、コードと比べる。次のどちらかがあれば失敗する。
    - パッケージか、その直下の機能のディレクトリやソースのファイルが、地図に無い
      (足したのに地図を直していない)
    - 地図に書いた場所が無い (消した・名前を変えたのに地図を直していない)

パッケージは、src/main/java・src/main/kotlin・src のうち最初にあるものから、
中身がディレクトリ 1 つだけのあいだ下りたところ (例: src/sample_app、src/main/java/org/sample/app)。

使い方:
    uv run --no-project python tools/quality/module_map.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from check import ROOT

MAP = Path(".okf/architecture/module-map.md")
SOURCE_BASES = ("src/main/java", "src/main/kotlin", "src")
# パッケージの一部でない、道具が作るディレクトリ
IGNORED = re.compile(r"^(\..*|__pycache__|.*\.egg-info)$")
CODE_SPAN = re.compile(r"`([^`]+)`")
SOURCE_SUFFIXES = {".py", ".java", ".kt"}
# パッケージの宣言だけのファイル。地図に書かなくてよい
PACKAGE_FILES = {"__init__.py", "package-info.java"}


def entries(directory: Path) -> list[Path]:
    return sorted(p for p in directory.iterdir() if not IGNORED.match(p.name))


def package_root(root: Path) -> Path | None:
    base = next((root / b for b in SOURCE_BASES if (root / b).is_dir()), None)
    if base is None:
        return None
    path = base
    while len(children := entries(path)) == 1 and children[0].is_dir():
        path = children[0]
    return path


def required_places(root: Path) -> list[str]:
    """地図に書くべき場所: パッケージと、その直下の機能のディレクトリとソースのファイル。

    ディレクトリは、末尾に / を付けて返す。
    """
    package = package_root(root)
    if package is None:
        return []
    children = entries(package)
    features = [p for p in children if p.is_dir()]
    files = [
        p
        for p in children
        if p.is_file() and p.suffix in SOURCE_SUFFIXES and p.name not in PACKAGE_FILES
    ]
    directories = [f"{p.relative_to(root).as_posix()}/" for p in [package, *features]]
    return [*directories, *(p.relative_to(root).as_posix() for p in files)]


def mapped_places(text: str) -> list[str]:
    """地図の表の 1 列目に書いた場所。"""
    places = []
    for line in text.splitlines():
        if line.startswith("|"):
            first_cell = line.split("|")[1]
            places += [span.strip().strip("/") for span in CODE_SPAN.findall(first_cell)]
    return places


def problems(root: Path) -> list[str]:
    required = required_places(root)
    map_path = root / MAP
    if not map_path.is_file():
        return [f"地図 ({MAP.as_posix()}) が無い"] if required else []
    mapped = mapped_places(map_path.read_text(encoding="utf-8"))
    missing = [f"地図に無い: {place}" for place in required if place.rstrip("/") not in mapped]
    stale = [f"地図にあるが、無い: {place}" for place in mapped if not (root / place).exists()]
    return missing + stale


def main() -> int:
    found = problems(ROOT)
    for problem in found:
        print(f"[module-map] {problem}", file=sys.stderr)
    if found:
        print(
            f"[module-map] {MAP.as_posix()} の表を、コードに合わせて直す"
            " (機能やファイルを足す・消す・名前を変えたときは、地図も一緒に直す)",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
