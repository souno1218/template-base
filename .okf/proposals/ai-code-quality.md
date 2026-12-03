---
type: Proposal
title: AI が書くコードの質を、言語ごとに切り替わる検査とレビュー観点で上げる
description: 命名・構造・冗長さ・テストの抜けを、言語を検出して切り替わる機械の検査と AI レビューの観点で底上げし、家と会社のどちらの環境でも同じ基準が効くようにする施策。
tags: [quality, ai, testing, architecture, java, python]
status: stable
generated: { by: "claude/claude-code", at: "2026-12-03T10:22:12Z" }
sources:
  - id: diff-cover
    resource: https://github.com/Bachmann1234/diff_cover
    title: diff-cover README
  - id: clean-arch
    resource: https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html
    title: Robert C. Martin, The Clean Architecture (2012)
  - id: screaming-arch
    resource: https://blog.cleancoder.com/uncle-bob/2011/09/30/Screaming-Architecture.html
    title: Robert C. Martin, Screaming Architecture (2011)
---

# 目的

AI（Claude Code、GitHub Copilot、M365 Copilot など）が書くコードについて、次の4つの質を上げる。

1. 命名: ドメインの用語と合い、名前から意味が分かる
2. 構造・設計: 機能の追加や改善のときに、触る範囲が狭くて済む
3. 冗長さ: 既存の部品の作り直し、使われない抽象、写すだけのコードがない
4. テストの抜け: 境界値・異常系が揃い、テストが実際に誤りを検出できる

これを、言語を検出して自動で切り替わる仕組みにし、家と会社のどちらの環境でも同じ基準が効くようにする。

# 前提: 使う環境

| 環境 | AI | git のホスト | push のあと |
|---|---|---|---|
| 家 | Claude Code | GitHub | GitHub Actions、AI レビューを含めて何でもできる |
| 会社（今） | M365 Copilot（チャットのみ。リポジトリを読めず、コマンドも実行できない） | GitLab | 何もできない。CI の Runner が使えない（今後使えるようになる可能性はある） |
| 会社（将来） | GitHub Copilot（IDE の中） | GitLab | 同上 |

template-ml-research は家での使用に限る。会社向けの仕組み（GitLab CI、Copilot 向けの指示ファイル、M365 Copilot 向けのレビュー依頼文）は入れない。

# 方法

## 基本方針

- **機械で決まるものと、判断が要るものを分ける。** 機械で決まるもの（命名規則、複雑さ、重複、依存の向き、カバレッジなど）は毎回自動で検査する。判断が要るもの（ドメイン用語との一致、責務の分け方、抽象の要否など）は、チェックリストを使ったレビューで補う。
- **検査は AI ツールに頼らない。** 次の4層に分ける。A 層はどの AI でも、AI を使わなくても同じように効く。B〜D 層は AI ツールごとの出入り口を変えるだけにする。

  | 層 | 中身 |
  |---|---|
  | A. 機械の検査 | `tools/quality/check.py`、pre-commit、pre-push、lint、依存の向き、テスト |
  | B. AI への指示 | AGENTS.md、レビュー観点（`docs/rules/review/*.md`）、用語集、モジュールの地図 |
  | C. AI の操作を止める | 抑制コメントの追加や検査の設定の緩和を止める |
  | D. AI のレビュー | 書いた AI と別の AI が、レビュー観点を使って差分を見る |

- **push の前ですべて終える。** 会社では GitLab の Runner が使えず、push のあとに何も動かないので、手元の pre-commit と pre-push を最後の砦にする。CI は、使える環境（家の GitHub Actions、将来 Runner が使えるようになった会社の GitLab）で同じ入口を呼ぶ二重の守りにする。
- **段階的に厳しくする（ラチェット方式）。** 既存の違反は記録して許し、新しく増やすことだけを禁止する。厳しいルールを一度に入れると、AI が抑制コメントや無理な回避で通そうとして逆効果になるため。

## 言語で切り替わる入口

AGENTS.md には、ツール名ではなく**検査の種類**だけを書く。具体的なコマンドは、言語ごとのプロファイルに置く。

```
tools/quality/
  check.py                  # 入口。言語を検出し、種類ごとにコマンドを実行する
  profiles/
    python.toml             # pyproject.toml があれば有効
    java.toml               # pom.xml / build.gradle(.kts) があれば有効
  sync_instructions.py      # AI ツールごとの指示ファイルを生成する（B 層）
  review_prompt.py          # チャット型の AI に貼るレビュー依頼文を作る（D 層）
docs/rules/review/
  common.md                 # 言語に依存しないレビュー観点
  python.md / java.md       # 言語ごとのレビュー観点
```

`check.py` の使い方は次の3つ。

- `check.py --changed`: pre-commit から呼ぶ。速い検査を変更したファイルだけに行う。
- `check.py`: pre-push と CI から呼ぶ。全体の検査をする。
- `check.py --deep`: 手動で呼ぶ。ミューテーションテストなどの遅い検査をする。

AI への指示は「終える前に `check.py` を通す」の1行にし、言語を足しても文面が変わらないようにする。

## 検査の種類と、各言語で使う道具

| 種類 | Python | Java |
|---|---|---|
| 整形 | ruff format | Spotless |
| lint・命名・複雑さ | ruff（`N`、`C90`、`PLR`、`RET`、`PIE`、`ARG`、`ERA`、`PT` を足す） | Checkstyle、PMD |
| 型・バグの型 | ty | Error Prone、NullAway |
| テスト・カバレッジ | pytest、pytest-cov（分岐カバレッジ） | JUnit、JaCoCo |
| 変更した行のカバレッジ | diff-cover | diff-cover |
| 重複 | jscpd | PMD の CPD |
| 依存の向き | import-linter | ArchUnit |
| ミューテーション | mutmut | PIT |
| property-based テスト | Hypothesis | jqwik |

diff-cover は Cobertura と JaCoCo の XML を読めて、比べる branch との差分の行についてカバレッジを出し、基準を下回ると失敗にできるので、両方の言語で同じ使い方ができる。[^diff-cover]

基準は、変更した行のカバレッジが 90% 以上とする。全体のカバレッジに閾値を置くより、AI にとって何を直せばよいかが明確なため。

Java のビルドは、ラッパー（`gradlew` / `mvnw`）を必ず使う。

## 検査を回す時点

| 時点 | 検査 |
|---|---|
| pre-commit | 整形、lint、型、変更したファイルのテスト、抑制コメントと設定変更の検査、生成した指示ファイルの食い違い、OKF の検証 |
| pre-push | 全テスト、変更した行のカバレッジ、依存の向き、重複 |
| 手動（`--deep`） | ミューテーションテスト（変更したファイルが対象） |
| CI（使える環境だけ） | pre-push と同じもの。家の GitHub Actions では `--deep` も定期的に回す。会社の GitLab では、Runner が使えるようになってから足す |

## 手元の検査を確実に動かす

会社では CI が後から拾ってくれないので、手元の検査が動いていないと何も検査されないまま push される。そこで次のようにする。

- **入れ忘れを防ぐ**: pre-commit と pre-push のフックを入れるコマンドを1つにまとめ、README の「セットアップ」の最初に置く。`check.py` は、フックが入っていないことを見つけたら警告する。
- **飛ばさない**: AGENTS.md に「`--no-verify` でフックを飛ばさない」を書く。Claude Code では hooks で止める。GitHub Copilot に同じ仕組みがあれば、導入時に足す。
- **CI を後から足せるようにしておく**: 検査の中身はすべて `check.py` に置き、CI の設定は `check.py` を呼ぶだけにする。会社の GitLab の Runner が使えるようになったら、`.gitlab-ci.yml` に1つのジョブを置けば済む。それまで会社のプロジェクトでは `.gitlab-ci.yml` を置かない。

## AI の操作を止める（C 層）

次のものを、差分を見て判定する pre-commit の検査にする。Claude Code の hooks でしか効かない仕組みにはしない。

- 理由のない抑制の追加（`# noqa`、`# type: ignore`、`@SuppressWarnings`、`// NOSONAR` など）
- lint・カバレッジ・依存の向きの検査の設定の緩和
- テストの削除や、テストを無効にする記述の追加

Claude Code の hooks は、同じ判定を先に返す補助として残す。

## AI ツールごとの出入り口（B 層と D 層）

指示の本文は AGENTS.md と `docs/rules/review/*.md` だけに書き、ツールごとのファイルは `sync_instructions.py` で生成する。生成したファイルが本文と食い違っていないかは pre-commit で検査する。

| | Claude Code（家） | M365 Copilot（会社・今） | GitHub Copilot（会社・将来） |
|---|---|---|---|
| 指示 | CLAUDE.md から AGENTS.md を読み込む（今と同じ） | `review_prompt.py` が書き出すファイルを入れる | Copilot 向けの指示ファイルを生成する（言語ごとに切り替わる形式があれば使う） |
| レビュー | `/code-review`、サブエージェント、GitHub Actions | `review_prompt.py` が書き出すファイルを入れる | IDE のチャットで、同じレビュー依頼文を使う |

`review_prompt.py` は、次の4つを1つのテキストにまとめる。差分が長すぎるときはファイルごとに分ける。

1. 変更した言語のレビュー観点
2. 用語集と、モジュールの地図
3. `git diff`
4. 返答の形式（観点ごとに、該当箇所と直し方を表で返す）

M365 Copilot には `.md` や `.txt` のファイルを入れられる（2026-12-03 に人間が回答）。そのため `review_prompt.py` は、貼り付け用の標準出力のほかに、`.md` のファイルとして書き出せるようにする。設計の相談のために、AGENTS.md・レビュー観点・用語集・モジュールの地図だけをまとめたファイルも書き出せるようにする（`review_prompt.py --docs-only`）。

## 命名と冗長さのための文書

- **用語集**（Reference）: ドメイン用語、単位を名前に含める規則（例: `timeout_sec`）、bool の接頭辞（`is_` / `has_`）、使わない略語。
- **モジュールの地図**（Architecture）: どこに何があるか。AGENTS.md に「新しい関数やクラスを書く前に、地図と検索で既存のものを探す」を書く。
- **レビュー観点**は、判定できる形で書く。例: 「関数名が戻り値を表しているか」「実装が1つしかないのに、層の境界と関係のないインターフェースを作っていないか」。
- レビューで同じ指摘が2回出たら、lint のルールかレビュー観点にし、理由を Decision に残す。

## アーキテクチャ

### 通常のテンプレート

特定のアーキテクチャは固定しない。テンプレートが持つのは「依存の向きを宣言して、機械で検査する仕組み」とする。

1. **宣言**: Architecture にモジュールの一覧と許す依存の向きを書く。選んだ構成と理由は Decision に残す。
2. **検査**: 宣言を言語ごとの設定（import-linter、ArchUnit）に書き、`check.py` で毎回検査する。最初は共通の宣言形式は作らない。
3. **既定は軽くする**: 「機能ごとのディレクトリ」と「ドメインは IO やフレームワークに依存しない」の2つだけ。インターフェースは、外部 IO の境界か、実装が2つ目になったときだけ作る。
4. **規模で選ぶ**:

   | 規模 | 構成 |
   |---|---|
   | 小さな CLI やライブラリ | 層は作らず、純粋な関数と、端に置く IO だけ |
   | 中規模の Web サービス | 軽いヘキサゴナル（domain / application / adapters） |
   | ドメインが複雑・大規模 | クリーンアーキテクチャのテンプレートを使う |

### クリーンアーキテクチャのテンプレート

通常の Java テンプレートに重ねる追加分として作る。品質の検査はコピーせず、通常のテンプレートと共有する。

- **依存の向き**: 依存は内側にだけ向ける（Dependency Rule）。[^clean-arch] ArchUnit で検査する。
- **ディレクトリ**: 先に機能で分け、その中を層で分ける（例: `order/domain`、`order/usecase`、`order/adapter`）。一番上の構造を見たら、フレームワークではなく何をするアプリかが分かるようにする。[^screaming-arch]
- **インターフェース**: 通常のテンプレートの「実装が2つ目になってから作る」を上書きする。層の境界をまたぐインターフェース（Repository など）は、実装が1つでも作る。層の内側の、境界と関係のないインターフェースは作らない。
- **お手本**: 完成したユースケースを1つ入れ、AI に「これと同じ形で書く」と指示する。
- **生成**: インターフェースや DTO の雛形は、スクリプトで作る。AI には中身だけを書かせる。
- **省く部分**: Presenter や mapper をどこまで作るかは、プロジェクトで決めて Decision に残す（未決事項 4）。

### template-ml-research

今の構成（施策を registry で差し込み、本体は試作に依存しない）を保ち、層は足さない。品質の検査とレビュー観点は、本体（`src/project_name/`）にだけ適用し、施策の試作（`experiments/`）には適用しない。

## テンプレートの構成（Copier で試す）

まず Copier なしで、言語ごとの普通のリポジトリとして作る。続けてすぐに、それらを template-base の Copier のテンプレートにまとめる変更を、別の Pull Request にする（2026-12-03 に人間が判断）。

- 中身（検査とルール）の変更と、包装（Copier）の変更が別の Pull Request になるので、それぞれを分けてレビューできる。
- Copier の版が使いにくければ、その Pull Request をマージしない（マージ後なら戻す）だけで、Copier なしの運用に戻れる。

Copier のテンプレートでは、言語とアーキテクチャを作るときの質問で選ばせる。

| 質問 | 選択肢 | 選んだときに入るもの |
|---|---|---|
| `project_name`、`package_name` | 自由 | 名前を書き換える手作業が要らなくなる |
| `language` | `python` / `java` / `none` | 言語のプロファイル、検査の道具一式、言語のレビュー観点 |
| `architecture` | `standard` / `clean`（`java` のときだけ聞く） | `clean` なら、上の「クリーンアーキテクチャのテンプレート」の追加分 |
| `ci` | `github` / `gitlab` / `none` | CI の設定。会社では Runner が使えるまで `none` |

どの選択肢でも入るもの: OKF、`check.py` とプロファイルの仕組み、抑制と設定変更の検査、jscpd、`sync_instructions.py`、`review_prompt.py`、共通のレビュー観点、用語集とモジュールの地図の雛形。

- **取り込み方**: 会社の PC から GitHub に接続できれば、公開リポジトリから直接 `copier copy` と `copier update` をする。接続できなければ、会社の GitLab にテンプレートのリポジトリを置き、版ごとにタグを付けて使う。そのために、家の側で「前の版から変わったファイルと消えたファイルの一覧」を出すスクリプトを用意する。
- **更新メモ**: テンプレートの版ごとに「何が変わり、プロジェクト側で何をすればよいか」を書く。`copier update` のあと、衝突やルールの追加による違反は、AI がこれを読んで直す。
- **テンプレートの検査**: 選択肢の組み合わせごとに実際にプロジェクトを作り、`check.py` を通ることを家の GitHub Actions で確かめる。
- **template-python と template-java**: Copier の Pull Request で、中身を template-base の `language: python` と `language: java` に移す。移したあと、元のリポジトリをどうするかは人間が決める。Copier をやめたときは、元のリポジトリをそのまま使う。
- **Copier にしたあとの開発**: テンプレートのままでは直接動かせないので、全部の組み合わせのプロジェクトを作って `check.py` を回すコマンドを用意する。変数や条件を入れるファイルは最小限にする。
- **template-ml-research**: 家専用で仕組みが大きく異なるので、Copier にまとめず別のリポジトリのままにする。家専用の範囲で、`check.py` とレビュー観点を本体に適用する。会社向けの仕組みは入れない。

## 段階

| 段階 | 内容 |
|---|---|
| 1 | template-python: ruff のルールの拡張、抑制と設定変更の検査、diff-cover、jscpd |
| 2 | template-base: `check.py` とプロファイルの仕組み、共通のレビュー観点、`review_prompt.py`、`sync_instructions.py`。template-python を `check.py` に移す。template-java（Gradle）を普通のリポジトリとして作る |
| 2C | 段階 2 の直後に、別の Pull Request で template-base を Copier のテンプレートにし、python と java を移す。組み合わせごとの検査と、更新メモの仕組みを作る |
| 3 | 用語集とモジュールの地図、依存の向きの検査（import-linter、ArchUnit）、ミューテーションテスト、クリーンアーキテクチャ版（Copier なら `architecture: clean`、Copier をやめたなら別のリポジトリ） |

段階ごとに Pull Request（GitHub）にし、人間がマージしてから次に進む。

# 成功・中止の条件

## 採用の条件

- 各テンプレートで、空のプロジェクトが `check.py` を通る。
- 検査の種類ごとに「わざと悪くしたサンプル」を用意し、`check.py` がそれぞれを検出することをテストで確かめる。例: 使わない変数、重複したブロック、層をまたぐ import、テストのない分岐、テストで検出されない変更（ミューテーション）、理由のない抑制コメント。
- 通常の変更で、pre-commit が 30 秒以内に終わる。
- `review_prompt.py` の出力を M365 Copilot に貼り、観点ごとの指摘が返ってくることを人間が1回確かめる。
- 選択肢の組み合わせごとに、`copier copy` で作ったプロジェクトが `check.py` を通り、前の版から `copier update` で更新できる。

## 中止・縮小の条件

- 誤検出が多く、抑制コメントが増え続けるときは、そのルールを外すか、ラチェットの基準を見直す。
- 会社の規程で、テンプレートの持ち込みや M365 Copilot へのコードの貼り付けが許されないときは、該当する部分を外す。
- Copier が使いにくいと人間が判断したときは、言語とアーキテクチャごとに別のリポジトリに分ける運用に戻す。

# 未決事項

1. 会社の GitLab の CI（Runner）: 今は使えない（2026-12-03 に人間が回答）。この前提で設計する。使えるようになったら、`.gitlab-ci.yml` から `check.py` を呼ぶジョブを足す。
2. 会社のプロジェクトの言語: 一部が Java と Gradle で、ほかの言語のものもある（2026-12-03 に人間が回答）。Java のプロファイルは Gradle を先に作り、Maven は必要になったら足す。言語のプロファイルの仕組みは、Java と Python に限らず足せる形を保つ。
3. 会社への持ち込み: テンプレートの持ち込みは問題ない。会社の PC には uv が入っている。zip や git bundle では渡せないので、ファイルを1つずつ渡している（いずれも 2026-12-03 に人間が回答）。テンプレートのリポジトリは公開なので、会社の PC から GitHub に接続できれば認証なしで取り込める。接続できるかは未確認。
4. クリーンアーキテクチャ版で、Presenter や mapper をどこまで省くか。先輩と相談して決める。
5. テンプレートの分け方: まず Copier なしで作り、直後に Copier でまとめる Pull Request を出して試す。使いにくければ Copier なしに戻す（2026-12-03 に人間が判断）。Copier の仕様（質問の条件、ファイルの出し分け、`copier update` の衝突の扱い）は、段階 2C の始めに一次資料で確かめる。template-java のリポジトリは、段階 2 の前に人間が作るか、作ることを AI に指示する。
6. 道具の仕様（Copilot の指示ファイルの形式、ArchUnit・import-linter・PIT などの機能）は、導入するときに一次資料で確かめる。この Proposal を書いた時点では、diff-cover 以外の資料を取得できていない。

# 承認

2026-12-03 に人間が承認した。判断は [Decision](../decisions/ai-code-quality.md) に書いた。

[^diff-cover]: diff-cover README
[^clean-arch]: Robert C. Martin, The Clean Architecture (2012)
[^screaming-arch]: Robert C. Martin, Screaming Architecture (2011)
