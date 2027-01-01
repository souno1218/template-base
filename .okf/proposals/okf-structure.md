---
type: Proposal
title: 知識ドキュメントを、今の状態と経緯に分け、用途ごとに足せる構造にする
description: できるプロジェクトの .okf に今の仕様を書く specs/ を足し、研究向けの experiments/ を外して、共通の土台に用途ごとの置き場を足せる構造にする提案。
tags: [okf, process, ai]
status: stable
generated: { by: "claude/claude-code", at: "2027-01-01T17:50:00Z" }
---

# 目的

プロジェクトで「今、何がどう動くべきか」を、1か所を読めば分かるようにする。

今の `type` は Proposal・Decision・Experiment・Architecture・Reference で、試したことと判断の記録が中心になっている。今の仕様を書く場所が無く、知るには過去の Proposal を順に読み合わせる必要がある。

このテンプレートからは、ツールやバッチから複雑なものまで作る。将来は、ML の研究とナレッジベースもここから始めたい（2027-01-01 に人間が説明）。そのため、全部で同じ構造にせず、共通の土台に用途ごとの置き場を足せる形にする。

# 範囲

構造は次のようにする。この提案で作るのは「土台」と「コードを作る」だけ。

| 部分 | 置き場所 | 書き方 |
|---|---|---|
| 土台 | `decisions/`・`proposals/`・`references/` | 判断と提案は足していく |
| コードを作る | `specs/`（何ができるべきか）・`architecture/`（どういう作りか） | 常に今の状態に書き直す |

- `type` の標準に `Spec` を足す。
- `template/.okf/specs/` に、`index.md` と `overview.md`（何をするものか・使い方と入出力・業務の決まり・確かめ方）を置く。
- 仕様は `overview.md` の 1 ファイルから始める。読みにくくなったら、機能ごとに `specs/<機能>.md` に分ける。
- `template/tools/okf/templates/spec.md.tmpl` を足す。
- `template/.okf/experiments/` を外す。
- `template/AGENTS.md.jinja` に、作業の前に関係する Spec を読むことと、振る舞いを変えたら Spec を直すことを書く。
- レビュー依頼文（`review_prompt.py`）に含める文書に、`specs/overview.md` を足す。
- テスト、`.okf/index.md`、更新メモを直す。

# 範囲外

- 研究（`experiments/`）とナレッジベースの置き場を作ること。用途を選ぶ Copier の質問は、2 つ目の用途を作るときに足す（今は選択肢が 1 つしか無い）。
- Spec の直し忘れを検査で止めること。[Decision の必須化の提案](decision-required.md)を、この構造に合わせて直してから扱う。
- template-ml-research の取り込み。
- 作成済みのプロジェクトの仕様を書き起こすこと。

# 受け入れ基準

- `tools/template/check_template.py` が全部の言語で通り、できたプロジェクトに `specs/` があって `experiments/` が無い。
- できたプロジェクトの `.okf` が `validate.py --strict` で通る。
- 前の版から `copier update` でき、自分で書いた Experiment があるプロジェクトで、そのファイルが消えない（試して確かめる）。
- `review_prompt.py --docs-only` の出力に、仕様が入る。

# 未決事項

1. `experiments/` をコードのプロジェクトから外してよいか。案: 外す。要るプロジェクトは自分で足せる。
2. このリポジトリ（template-base）自身の `.okf` にも `specs/` を置くか。案: 置く。今の構成の説明は `AGENTS.md` と `README.md` にあるので、重ねて書かず、そこに無い振る舞いだけを書く。

# 方法

1. この提案の承認を得て、Decision を書く（`type` を足す理由も書く）。
2. 雛形・テスト・文書を変える。`tools/quality/` と `tools/okf/` の既にあるファイルを変える commit には `Quality-Ack` が要るので、その前に許可をもらう。
3. `check_template.py` と `copier update` で確かめて、Pull Request を出す。版は v0.9.0 にする。[Decision の必須化の提案](decision-required.md)は、そのあとの版にする。

# 承認

2027-01-01 に人間が承認した。判断は [Decision](../decisions/okf-structure.md) に書いた。
