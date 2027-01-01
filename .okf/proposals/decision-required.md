---
type: Proposal
title: コードと知識ドキュメントを同期させる
description: 文書からコードとテストへのリンクを必須にし、コードを変えたら文書の見直しと判断の記録を求め、git のフックを自動で入れて、今の状態は正しく理由は辿れる状態を保つ提案。
tags: [process, okf, quality, ai]
status: stable
generated: { by: "claude/claude-code", at: "2027-01-01T18:20:00Z" }
---

# 目的

`.okf/` を AI が読めば、今の仕様と設計が正しく分かり、なぜそうなったかを辿れる状態を保つ（2027-01-01 に人間が理想として説明）。

今は、文書の書き忘れ・直し忘れを止める検査が無い。OKF の検証は書かれた文書の形式だけを見て、`proposal_sections.py` は承認待ちの Proposal の節だけを見る。実際に、Python の検査を強める変更（v0.8.2）は、人間が気づくまで Decision が無かった。クラウドのセッションでは git のフックも入っていなかった。

すべての変更を書き写すことは目指さない。何が変わったかは git の履歴に、どの関数が何をするかはコードに任せ、`.okf/` には今の状態と理由を書く。

# 範囲

版を分けて、上から順に入れる。検査は push の段と CI で回し、テンプレートから作るプロジェクトとこのリポジトリの両方にかける。

## 1. 判断の記録と、フック

- 対象のファイルを変えたのに `.okf/decisions/` の Decision の追加も変更も無ければ止める。commit message の `No-Decision: <理由>` の行で通せる。
  - 対象は `tools/quality/config.toml` に並べる。既定は、`tools/quality/`・`tools/okf/`・`docs/rules/`・`.okf/architecture/`・`AGENTS.md`・`.pre-commit-config.yaml`・CI の設定・`.claude/settings.json`・`pyproject.toml`・`build.gradle.kts`・`buildSrc/`・`config/`・`ArchitectureTest.java`。このリポジトリでは `template/`・`copier.yml`・`tools/`。
- `.claude/settings.json` の SessionStart のフックで `pre-commit install` を実行し、このファイルを guard が守る。

## 2. リンク

- Spec の frontmatter に `x-code`（対応するコードのパス）と `x-tests`（確かめるテストのパス）を書く。Architecture には `x-code` を書く。パスはリポジトリの根からの相対パスにする。
- 次のときは止める。
  - 雛形のままでない Spec に `x-code` か `x-tests` が無い。
  - リンク先のパスが無い。
  - パッケージの直下の機能のディレクトリが、どの Spec の `x-code` にも入っていない。
- `x-code` の指すコードを変えたのに、その文書を変えていなければ止める。commit message の `No-Doc-Update: <理由>` の行で通せる。
- commit message に `Decision: <文書のパス>` の行を書いたら、その文書があることを確かめる。文書には commit のハッシュを書かない（commit の前には分からず、rebase や squash で変わる。`git log --grep` で辿る）。

## 3. 内容の食い違いのレビュー

- 共通のレビュー観点に、「差分の振る舞いと、対応する Spec・Architecture が食い違っていないか」を足す。
- `review_prompt.py` のレビュー依頼文に、変更したファイルを `x-code` で指す文書を含める。

# 範囲外

- 文書の内容が正しいか、リンク先が内容に合っているかの機械の検査（3 のレビューと、人が見ることで補う）。
- Proposal が先に書かれたか、承認されたかの検査。
- Claude Code 以外の AI 向けの、フックの自動導入。
- GitLab や GitHub の URL へのリンク（会社の AI は GitLab に接続できない。手元の git で辿る）。

# 受け入れ基準

`tools/quality/tests/` のテストで、次を確かめる。

- 対象のファイルを変えて Decision が無ければ止まり、Decision を足すか、理由のある `No-Decision:` を書くと通る。
- `x-code`・`x-tests` の無い Spec、無いパスへのリンク、どこからも指されていない機能のディレクトリで止まる。雛形のままの Spec では止まらない。
- リンク先のコードだけを変えると止まり、文書も変えるか、理由のある `No-Doc-Update:` を書くと通る。
- 無い文書を指す `Decision:` の行で止まる。
- レビュー依頼文に、変更したコードを指す文書が入る。

そのほか、次を確かめる。

- `tools/template/check_template.py` が全部の言語で通り、前の版からの `copier update` も通る。
- 新しいクラウドのセッションで、`.git/hooks/` に 3 つのフックが入っている（手で確かめる）。

# 未決事項

1. `No-Decision:` と `No-Doc-Update:` を AI が書いてよいか。案: 書いてよいが、理由を Pull Request の説明にも書く。
2. 対象のファイルは上の既定でよいか。`pyproject.toml` を丸ごと入れるので、依存を足すだけでも Decision か理由が要る。案: よい。
3. リンク漏れを見る単位は、機能のディレクトリでよいか。パッケージ直下の 1 ファイルのモジュールは見ない。案: よい（モジュールの地図と同じ単位）。

# 方法

1. この提案の承認を得て、Decision を書く。
2. SessionStart のフックがクラウドのセッションで動くかを、一次資料と実際の動作で先に確かめる。動かなければ、人間に相談する。
3. 範囲の 1・2・3 を、別々の Pull Request にする（v0.10.0 から）。`tools/quality/`・CI・pre-commit の設定の変更には `Quality-Ack` が要るので、commit の前に許可をもらう。

# 承認

2027-01-01 に人間が、未決事項を案のとおりで承認した。判断は [Decision](../decisions/doc-sync.md) に書いた。
