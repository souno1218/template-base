---
type: Decision
title: Python の検査を強め、外から入るデータと domain の決まりをはっきりさせる
description: ruff と ty の検査を足し、CI は uv sync --locked にし、外から入るデータは adapters で検証して domain は Pydantic に依存させないと決めた判断。
tags: [quality, python, ci, architecture]
status: stable
generated: { by: "claude/claude-code", at: "2027-01-01T17:00:00Z" }
---

# 判断

v0.8.2 で、次のようにする。2027-01-01 に、人間が会話の中で項目ごとに承認した（Proposal は書いていない）。

- ruff に `ANN`・`BLE`・`PTH` を足す。下限は、`ANN101` が無い 0.8 にする。
- ty の `possibly-unresolved-reference` を error にする。
- CI の `uv sync` を `uv sync --locked` にする。
- 外から入るデータは入口で検証する、というレビュー観点を足す。
- `<パッケージ>/<機能>/domain` は Pydantic に依存しない。import-linter の契約で検査する。
- Pydantic は、テンプレートの依存には入れない。要るプロジェクトが足し、`adapters` で使う。

# 理由

- 型ヒントの無い関数や、`if` の中でしか代入していない変数を外で使うコードが、ruff と ty を通っていた（生成したプロジェクトに悪い例を置いて確かめた）。
- `dataclass`・`TypedDict`・型ヒントは、実行時の値を確かめない。外からの入力が無いプロジェクトもあるので、Pydantic は必要になったときに足せばよい。
- 入力の形の検査は `adapters`、業務の決まりは `domain` に分ける。業務の決まりを Pydantic のモデルだけに書くと、別の入口から `domain` のオブジェクトを作ったときに検査されない。
- `domain` を後から締めるより、重複が負担になったプロジェクトで緩めるほうが簡単。

# 影響

- 既存のプロジェクトは、取り込むと新しい違反が出る可能性がある。することは更新メモ（`template/docs/template-updates.md`）に書いた。
- `domain` とは別に `adapters` のモデルを書くので、同じ項目を 2 回書くことがある。
- 会社のミラーで作った `uv.lock` を GitHub の CI で使うと、`--locked` で止まる可能性がある（未確認）。
- ruff の `S` は、足していない（今のコードで、テストの `assert` などが 200 件ほど出る。採否は未定）。
