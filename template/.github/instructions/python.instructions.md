---
applyTo: "**/*.py"
---

<!-- tools/quality/sync_instructions.py が生成する。直接編集せず、AGENTS.md と docs/rules/review/ を直してから生成し直す -->

# レビュー観点 (Python)

共通の観点 (`common.md`) に加えて見る。ruff・ty・pytest で見つかるものは、ここには書かない。

- 型ヒントは、`Any` や広すぎる型 (`dict`・`object`) で逃げていないか。構造のあるデータは `dataclass` や `TypedDict` で表しているか。
- 外から入るデータ (API のリクエストや応答・設定ファイル・環境変数・CSV・DB の行・LLM の出力など) を、`User(**data)` のように確かめずに詰めていないか。`dataclass`・`TypedDict`・型ヒントは、実行時の値を確かめず、`json.load` などの戻り値は型検査も素通りする。入口で検証して変換しているか (項目が多い・入れ子なら Pydantic などを使う)。自分のコードの中で作って渡すデータは、`dataclass` でよい。
- 可変の値 (リスト・辞書) を、引数の既定値やモジュールの変数として共有していないか。
- 例外は、`except Exception:` でまとめて捕まえていないか。捕まえる例外を絞っているか。
- ファイルや接続は `with` で閉じているか。
- パスは `pathlib.Path` で扱い、文字列の連結で作っていないか。
- 標準ライブラリや既存の依存で書けるものに、新しい依存を足していないか。
- テストは `pytest` の書き方 (fixture・parametrize) を使い、同じ形のテストをコピーで増やしていないか。
- property-based テストは Hypothesis (`@given` と `hypothesis.strategies`) で書いているか。入力の範囲は、関数が受け付ける範囲に strategy で絞り、`assume` で大半を捨てていないか。
