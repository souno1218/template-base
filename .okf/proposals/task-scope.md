---
type: Proposal
title: 施策の「やること・やらないこと」を Proposal に書かせ、必要な節をプロジェクトごとに決められるようにする
description: できるプロジェクトの Proposal に、範囲・範囲外・受け入れ基準・未決事項の節を足して、承認前に節がそろっているかを機械で確かめる。必要な節はプロジェクトの Proposal の雛形の見出しで決め、プロジェクトごとに変えられるようにする提案。
tags: [process, okf, ai]
status: stable
generated: { by: "claude/claude-code", at: "2026-12-07T00:16:39Z" }
sources:
  - id: jetbrains-air
    resource: https://www.jetbrains.com/help/air/agentization-cookbook.html
    title: JetBrains Air, Agentization cookbook
  - id: takt
    resource: https://raw.githubusercontent.com/nrslib/takt/main/README.md
    title: nrslib/takt README
  - id: ml-proposals
    resource: https://github.com/souno1218/template-ml-research/blob/main/src/project_name/lab/proposals.py
    title: template-ml-research の Proposal の検査（REQUIRED_SECTIONS）
---

# 目的

AI が推測で仕様を足したり、頼まれていない範囲まで手を広げたりするのを減らす。そのために、施策ごとに「何をするか・何をしないか・何ができたら終わりか・何が決まっていないか」を、人間が承認する前に Proposal に書かせる。

今のテンプレートは、コードの質の検査（`tools/quality/`）と記録（OKF）は持っているが、その施策の範囲を書く場所が決まっていない。外部の道具（takt など）も、何を作るかは人間か AI が別に書く前提になっている。[^takt] 作業の依頼書に範囲・受け入れ基準・確かめ方を書くことは、AI に作業を任せるときの基本として勧められている。[^jetbrains-air]

必要な節はプロジェクトの性質で変わる。たとえば template-ml-research の Proposal は、「問いと仮説」「予測」「合格の基準」などを要る節としている。[^ml-proposals] そのため、節を検査のコードに埋め込まず、プロジェクトの側で決められるようにする。

# 範囲

- できるプロジェクトの Proposal の雛形（`template/tools/okf/templates/proposal.md.tmpl`）を、次の節にする。
  - 目的
  - 範囲（やること）
  - 範囲外（やらないこと）
  - 受け入れ基準（何がどうなれば終わりか。どう確かめるか）
  - 未決事項（無ければ「なし」と書く）
  - 方法
  - 承認
  - 今の「成功・中止の条件」は、「受け入れ基準」と「方法」に分けて吸収する。
- Proposal の節の検査（`tools/quality/proposal_sections.py`）を足す。check.py の commit の段で回す。
  - **要る節は、そのプロジェクトの Proposal の雛形の `# ` の見出しから読む。** 雛形の見出しを足す・消す・名前を変えると、検査の基準がそのまま変わる。別の設定ファイルは作らない。
  - 見るのは `status: draft` の Proposal（承認待ちのもの）だけ。承認済みの古い Proposal は書き直さなくてよい。
  - 見出しが無い、または中身が雛形の `<...>` のままの節があれば止める。
- AGENTS.md（`template/AGENTS.md.jinja`）の「人間の承認」に、次の決まりを足す。
  - Proposal の「範囲」に書いていないことは実装しない。「範囲外」に書いたことはしない。
  - 作業中に、範囲に入るか分からないことや、未決事項に関わる判断が出てきたら、推測で決めずに止まって人間に聞く。
  - 「受け入れ基準」を満たしたことを、書いた確かめ方で確かめてから終える。
- `template/docs/template-updates.md` に新しい版の節を書く。検査のテストを `template/tools/quality/tests/` に足す。

# 範囲外

- takt や pstack のような、手順の順番を強制する実行役や、作業の手引きの集まりを、テンプレートに入れること。入れたくなったら、各自のマシンやユーザーの設定に入れる。
- OKF の検査（`tools/okf/validate.py`）を書き換えること。OKF の仕様の検査は OKF から写したものなので、プロジェクトの決まりは別のファイルで検査する。
- Proposal 以外の type（Decision・Experiment など）の節の検査。
- template-ml-research への適用。あちらは研究用の要る節を既に持っている。範囲外・未決事項を足すかは、別に決める。
- このリポジトリ（template-base）自身の `.okf/` への検査の適用。この提案は新しい節の形で書くが、検査は回さない。

# 受け入れ基準

- 雛形のままの Proposal（`status: draft`）を置くと、check.py の commit の段が、空の節の名前を出して止まる。節を埋めると通る。
- 雛形から「範囲外」の見出しを消すと、その節が無い Proposal でも通る。雛形に新しい見出しを足すと、その節が無い Proposal で止まる（プロジェクトごとに基準を変えられることの確認）。
- `status: stable` の Proposal は、節がそろっていなくても止まらない。
- 雛形が無いプロジェクトや、`.okf/proposals/` が無いプロジェクトでは、検査を飛ばす。
- 上の 4 つを、`tools/quality/tests/` のテストで確かめる。
- `tools/template/check_template.py` が、すべての言語（none・python・java・java の clean）で通る。前の版からの `copier update` でも通る。
- このリポジトリの `.okf` が `validate.py --strict` で通る。

# 未決事項

なし。次の 3 点は、2026-12-07 に人間と決めた。

1. 検査は `tools/quality/proposal_sections.py` に置く。`tools/okf/` は OKF から写した道具の置き場なので、そこには足さない。
2. 要る節は、雛形の見出しから読む。`tools/okf/templates/` は guard が守っているので、プロジェクトで雛形の見出しを変えるには、その commit に `Quality-Ack` が要る。節を消すのは検査を弱める変更なので、人間が確かめる。
3. 未決事項に項目が残っていても、検査は止めない。承認待ちの Proposal は、人間に聞きたいことを並べる場所なので。承認のときに人間が中身を見る。検査は節が書かれているかだけを見て、中身の良し悪しは見ない。

# 方法

1. この提案の承認を得て、Decision を書く。
2. 雛形・検査・テスト・AGENTS.md・更新メモを変える。`tools/okf/templates/` と `tools/quality/` の変更には `Quality-Ack` が要るので、その commit の前に許可をもらう。
3. `check_template.py` と `copier update` で確かめて、Pull Request を出す。版は v0.7.0 にする（AGENTS.md に決まりを足し、新しい検査で止まる場面が増えるため）。

# 承認

2026-12-07 に人間が承認した。判断は [Decision](../decisions/task-scope.md) に書いた。

[^jetbrains-air]: jetbrains-air
[^takt]: takt
[^ml-proposals]: ml-proposals
