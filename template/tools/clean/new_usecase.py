"""クリーンアーキテクチャの、新しいユースケースの雛形を作る。

機能のパッケージ (domain・usecase・adapters) が無ければ作り、
ユースケースのクラスとテストの雛形を置く。
--port を付けると、ユースケースが外側に求めるインターフェース (ポート) の雛形も置く。
機能が新しければ、モジュールの地図 (.okf/architecture/module-map.md) に行を足す。

雛形の中身 (説明・入力・出力・処理・テスト) は、
お手本の todo (AddTodo と AddTodoTest) と同じ形で書く。
execute は空の Result を返すだけ。テストの雛形はわざと失敗するので、
中身を書くまで push の検査を通らない。

使い方:
    uv run --no-project python tools/clean/new_usecase.py order PlaceOrder
    uv run --no-project python tools/clean/new_usecase.py order PlaceOrder --port OrderRepository
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "quality"))

from module_map import MAP, package_root

ROOT = Path(__file__).resolve().parents[2]
LAYERS = {
    "domain": "{feature} の業務の決まり。IO・フレームワーク・ほかの層に依存しない。",
    "usecase": (
        "{feature} のユースケースと、外側に実装を求めるインターフェース (ポート)。"
        "domain にだけ依存する。"
    ),
    "adapters": (
        "{feature} のポートの実装 (DB・HTTP・画面などとの境目)。usecase と domain に依存してよい。"
    ),
}

PACKAGE_INFO = """\
/** {description} */
@NullMarked
package {package};

import org.jspecify.annotations.NullMarked;
"""

USECASE = """\
package {package};

/** ({name} が何をするかを 1 文で書く。お手本は todo の AddTodo。) */
public final class {name} {{

  /** 入力。 */
  public record Command() {{}}

  /** 出力。 */
  public record Result() {{}}

  /** (入力を受けて何をし、何を返すかを書く。) */
  public Result execute(Command command) {{
    return new Result();
  }}
}}
"""

USECASE_TEST = """\
package {package};

import static org.junit.jupiter.api.Assertions.fail;

import org.junit.jupiter.api.Test;

class {name}Test {{

  @Test
  void execute() {{
    fail("{name} の振る舞いを確かめるテストを書く (お手本は todo の AddTodoTest)");
  }}
}}
"""

PORT = """\
package {package};

/** ({name} が何を表すかを書く。実装は adapters に置き、実装が 1 つでもインターフェースにする。) */
public interface {name} {{}}
"""


def write_new(path: Path, text: str) -> None:
    if path.exists():
        raise SystemExit(f"[new-usecase] もうある: {path.relative_to(ROOT).as_posix()}")
    path.parent.mkdir(parents=True, exist_ok=True)
    # 改行は OS に依らず LF にする (Windows の既定の CRLF では、Spotless が止める)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"[new-usecase] 作った: {path.relative_to(ROOT).as_posix()}")


def add_to_map(place: str) -> None:
    """地図の表の最後の行のあとに、機能の行を足す (もうあれば何もしない)。"""
    map_path = ROOT / MAP
    lines = map_path.read_text(encoding="utf-8").splitlines()
    if any(f"`{place}`" in line for line in lines):
        return
    last_row = max(i for i, line in enumerate(lines) if line.startswith("|"))
    lines.insert(last_row + 1, f"| `{place}` | (この機能の役割を書く) | なし |")
    map_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"[new-usecase] 地図に足した: {place} (役割を書く)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("feature", help="機能の名前 (英小文字と数字。例 order)")
    parser.add_argument("usecase", help="ユースケースのクラス名 (例 PlaceOrder)")
    parser.add_argument("--port", help="ポートのインターフェース名 (例 OrderRepository)")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[a-z][a-z0-9]*", args.feature):
        parser.error("機能の名前は、英小文字で始め、英小文字と数字だけにする")
    for name in (args.usecase, args.port):
        if name is not None and not re.fullmatch(r"[A-Z][A-Za-z0-9]*", name):
            parser.error(f"クラス名は、英大文字で始め、英字と数字だけにする: {name}")

    main_root = package_root(ROOT)
    if main_root is None:
        parser.error("src/main/java にパッケージが無い")
    relative = main_root.relative_to(ROOT / "src" / "main" / "java")
    package = ".".join((*relative.parts, args.feature))
    feature_dir = main_root / args.feature
    test_dir = ROOT / "src" / "test" / "java" / relative / args.feature

    for layer, description in LAYERS.items():
        info = feature_dir / layer / "package-info.java"
        if not info.exists():
            text = description.format(feature=args.feature)
            write_new(info, PACKAGE_INFO.format(description=text, package=f"{package}.{layer}"))
    usecase_package = f"{package}.usecase"
    write_new(
        feature_dir / "usecase" / f"{args.usecase}.java",
        USECASE.format(package=usecase_package, name=args.usecase),
    )
    write_new(
        test_dir / "usecase" / f"{args.usecase}Test.java",
        USECASE_TEST.format(package=usecase_package, name=args.usecase),
    )
    if args.port:
        write_new(
            feature_dir / "usecase" / f"{args.port}.java",
            PORT.format(package=usecase_package, name=args.port),
        )
    add_to_map(feature_dir.relative_to(ROOT).as_posix() + "/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
