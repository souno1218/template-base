# 知識ベースの履歴

## 2027-01-02

* **Creation**: [検査の抜け道をふさぐ提案](proposals/guard-loopholes.md)を書いた（承認待ち）。
* **Creation**: [質問に答えられるかの試し](references/question-trial.md)を記録し、[判断](decisions/question-answering.md)に段階 2 の実装で決めたことを足した。
* **Creation**: [質問に答えやすくする判断](decisions/question-answering.md)を書き、[提案](proposals/question-answering.md)を承認済みにした。
* **Creation**: [AI が少ない読み込みで質問に答えられるようにする提案](proposals/question-answering.md)を書いた（承認待ち）。
* **Update**: [同期させる判断](decisions/doc-sync.md)に、食い違いのレビューの実装で決めたことを足した。

## 2027-01-01

* **Update**: [同期させる判断](decisions/doc-sync.md)に、リンクの実装で決めたことを足した。
* **Update**: [同期させる判断](decisions/doc-sync.md)に、フックをクラウドのセッションだけで入れることを足した。
* **Creation**: [コードと知識ドキュメントを同期させる判断](decisions/doc-sync.md)を書き、[提案](proposals/decision-required.md)を承認済みにした。
* **Update**: [Decision の必須化の提案](proposals/decision-required.md)を、コードと知識ドキュメントを同期させる提案に広げた（承認待ち）。
* **Creation**: [知識ドキュメントの構造の判断](decisions/okf-structure.md)と[テンプレートの振る舞いの仕様](specs/overview.md)を書き、[提案](proposals/okf-structure.md)を承認済みにした。
* **Creation**: [知識ドキュメントの構造を見直す提案](proposals/okf-structure.md)を書いた（承認待ち）。Decision の必須化の提案は、この構造が決まってから直す。
* **Creation**: [Decision の必須化とフックの自動導入の提案](proposals/decision-required.md)を書いた（承認待ち）。
* **Creation**: [Python の検査を強める判断](decisions/python-strictness.md)を書いた。

## 2026-12-07

* **Creation**: [会社の環境の制約](references/company-environment.md)を書いた。
* **Creation**: [会社の環境で検査が同じように効くようにする判断](decisions/company-environment.md)を書き、[提案](proposals/company-environment.md)を承認済みにした。
* **Creation**: [会社の環境で検査が同じように効くようにする提案](proposals/company-environment.md)を書いた（承認待ち）。
* **Creation**: [施策の範囲を Proposal に書かせる判断](decisions/task-scope.md)を書き、[提案](proposals/task-scope.md)を承認済みにした。
* **Creation**: [施策の範囲を Proposal に書かせる提案](proposals/task-scope.md)を書いた（承認待ち）。

## 2026-12-03

* **Creation**: [Copier 9.19.1 の仕様の参照メモ](references/copier.md)を書いた（段階 2C）。
* **Creation**: [AI が書くコードの質を上げる施策を始める判断](decisions/ai-code-quality.md)を書き、[提案](proposals/ai-code-quality.md)を承認済みにした。
* **Update**: [AI が書くコードの質を上げる提案](proposals/ai-code-quality.md)を、まず Copier なしで作り、直後に Copier でまとめる Pull Request を出す順番に直した。
* **Update**: [AI が書くコードの質を上げる提案](proposals/ai-code-quality.md)に、テンプレートを Copier で1つにまとめて試す方針を反映した。
* **Update**: [AI が書くコードの質を上げる提案](proposals/ai-code-quality.md)に、M365 Copilot に `.md` を入れられること、会社の PC に uv があること、ファイルの渡し方の制約を反映した。
* **Update**: [AI が書くコードの質を上げる提案](proposals/ai-code-quality.md)に、会社のプロジェクトの言語（一部が Java と Gradle）、テンプレートの持ち込み、M365 Copilot に `.txt` で入れることを反映した。
* **Update**: [AI が書くコードの質を上げる提案](proposals/ai-code-quality.md)に、会社の GitLab の Runner が今は使えない前提と、手元の検査を確実に動かす方法を足した。
* **Creation**: [AI が書くコードの質を上げる提案](proposals/ai-code-quality.md)を書いた（承認待ち）。

## 2026-11-25

* **Update**: Proposal・Experiment・Architecture・Reference に一覧の index.md を置き、[入口](index.md)のリンクを index.md にそろえた。

## 2026-11-22

* **Creation**: OKF v0.3 のバンドルを初期化し、[OKF の採用](decisions/adopt-okf.md)を記録した。
