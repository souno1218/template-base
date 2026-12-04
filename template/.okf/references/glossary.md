---
type: Reference
title: 用語集
description: このプロジェクトのドメインの用語と、名前の付け方の決まり。名前を付けるとき・レビューのときに読む。
tags: [naming, glossary]
generated: { by: "claude/claude-code", at: "2026-12-04T10:00:00Z" }
---

# 用語

ドメインの用語と、コードで使う名前。新しい用語が出てきたら、コードを書く前にここに足す。同じものに 2 つの名前を付けない。

| 用語 | 意味 | コードでの名前 | 使わない言い方 |
|---|---|---|---|
| <用語> | <意味を 1 文で> | <コードでの名前> | <同じものの別名・紛らわしい名前> |

# 名前の付け方

例は Python の名前で書く。Java では同じ語を camelCase にする（`timeout_sec` → `timeoutSec`、`is_valid` → `isValid`）。

| 対象 | 決まり | 例 |
|---|---|---|
| 単位のある値 | 名前の末尾に単位を付ける。Java では、時間は `Duration`、時刻は `Instant` などの型を先に考える | `timeout_sec`・`size_bytes` |
| 割合 | 0〜1 なら `_ratio`、0〜100 なら `_percent` | `hit_ratio`・`cpu_percent` |
| bool | `is_`・`has_`・`can_`・`should_` で始め、真のときの意味を書く。否定の形（`is_not_`）にしない | `is_valid`・`has_children` |
| 個数 | 末尾を `_count` にする。`num_`・`n_` にしない | `retry_count` |
| コレクション | 複数形にする。対応表は `<値>_by_<キー>` にする | `users`・`user_by_id` |
| 関数・メソッド | 動詞で始める。値を返すだけなら、返すものを名前にしてよい。IO をするなら、IO が分かる動詞（`load_`・`save_`・`fetch_`・`send_`）にする | `parse_header`・`load_config`・`total_price` |
| モジュール・パッケージ | 中身を表す名前にする。`utils`・`helpers`・`common`・`misc` にしない | `pricing`・`csv_export` |

# 略語

使ってよい略語は、誰でも分かるもの（`id`・`url`・`http`・`api`・`io`・`db`・`json`・`csv`）と、下の「使ってよい略語」にあるものだけ。

| 使わない | 代わりに |
|---|---|
| `cnt`・`num` | `count` |
| `idx` | `index`（短いループの `i` はよい） |
| `cfg`・`conf` | `config` |
| `msg` | `message` |
| `mgr` | 何を管理するかを表す名前 |
| `val`・`tmp`・`obj`・`res`・`ret` | 何の値かを表す名前 |

使ってよい略語（プロジェクトで決めたもの）:

| 略語 | 元の語 |
|---|---|
| <略語> | <元の語> |

# 関連

- モジュールの地図（`.okf/architecture/module-map.md`）
- 共通のレビュー観点（`docs/rules/review/common.md`）の「命名」
