---
type: Proposal
title: 決まりを変えたら Decision を書くことを検査し、git のフックを自動で入れる
description: 検査の設定・規約・構成を変えた branch に Decision が無ければ push と CI で止め、Claude Code のセッションの開始時に git のフックが入るようにする提案。
tags: [process, okf, quality, ai]
status: draft
generated: { by: "claude/claude-code", at: "2027-01-01T17:35:00Z" }
---

# 目的

判断を `.okf/` に書かないまま変更が通ることを、機械で止める。

2027-01-01 の時点で、Decision の書き忘れを止める検査は、テンプレートにも、できるプロジェクトにも無い。OKF の検証は書かれた文書の形式だけを見て、`proposal_sections.py` は承認待ちの Proposal の節だけを見る。実際に、Python の検査を強める変更（v0.8.2）は、人間が気づくまで Decision が無かった。

あわせて、クラウドのセッションでは git のフックが入っていなかったので、commit と push のときに検査が自動で動かなかった。

# 範囲

- 検査 `template/tools/quality/decision_record.py` を足す。
  - 比べる branch（`compare_branch`）からの差分に、対象のファイルの変更があり、`.okf/decisions/` の Decision（`index.md` を除く）の追加か変更が無ければ止める。
  - commit message に `No-Decision: <理由>` の行があれば通し、その理由を表示する。理由の無い行は認めない。
  - 対象のファイルは `tools/quality/config.toml` に並べる。既定は次のもの。
    - `tools/quality/`・`tools/okf/`・`docs/rules/`・`.okf/architecture/`
    - `AGENTS.md`・`.pre-commit-config.yaml`・CI の設定・`.claude/settings.json`
    - `pyproject.toml`・`build.gradle.kts`・`buildSrc/`・`config/`・`ArchitectureTest.java`
  - push の段で回す（CI でも同じものが動く）。
- このリポジトリ自体にも同じ検査をかける。対象は `template/`・`copier.yml`・`tools/`・`.pre-commit-config.yaml`・CI の設定で、見る Decision は直下の `.okf/decisions/`。
- `.claude/settings.json` に SessionStart のフックを置き、`pre-commit install` を実行する。このリポジトリと、できるプロジェクトの両方に入れる。
- `.claude/settings.json` を、guard が守るファイルに足す。
- テスト、`template/AGENTS.md.jinja`、更新メモを直す。

# 範囲外

- Proposal が先に書かれたか、承認されたかの検査。機械では、会話での承認を確かめられない。
- Decision の中身の良し悪しの検査。
- Claude Code 以外の AI（Codex・Copilot など）向けの、フックの自動導入。
- git を使わずに `tools/quality/check.py` だけを回す場合の強制。

# 受け入れ基準

`tools/quality/tests/` のテストで、次を確かめる。

- 対象のファイルを変え、Decision が無ければ止まる。
- Decision を足すか直すと通る。`.okf/decisions/index.md` だけの変更では止まる。
- 理由のある `No-Decision:` で通り、理由が無ければ止まる。
- 対象でないファイルだけの変更は通る。比べる branch が無ければ、理由を出して飛ばす。

そのほか、次を確かめる。

- `tools/template/check_template.py` が、全部の言語で通る。前の版からの `copier update` も通る。
- 新しいクラウドのセッションで、`.git/hooks/` に 3 つのフックが入っている（手で確かめる）。

# 未決事項

1. `No-Decision:` を AI が書いてよいか。案: 書いてよいが、理由を Pull Request の説明にも書く。`Quality-Ack` と同じく人間だけにすると、誤字の修正でも人間の手が要る。
2. 対象のファイルは、上の既定でよいか。`pyproject.toml` を丸ごと対象にするので、依存を足すだけでも Decision か `No-Decision:` が要る。

# 方法

1. この提案の承認を得て、Decision を書く。
2. SessionStart のフックがクラウドのセッションで動くかを、一次資料と実際の動作で先に確かめる。動かなければ、止めて人間に相談する。
3. 検査・テスト・設定・文書を変える。`tools/quality/`・CI・pre-commit の設定の変更には `Quality-Ack` が要るので、commit の前に許可をもらう。
4. 版は v0.9.0 にする（新しい検査で止まる場面が増えるため）。

# 承認

承認待ち。承認後は status を stable にし、判断を Decision に書く。
