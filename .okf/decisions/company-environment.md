---
type: Decision
title: 会社の環境で、テンプレートの検査が同じように効くようにする
description: 会社の環境の制約を記録し、重複の検査を Node の要らない言語ごとの道具に置き換え、Windows で動かない mutmut をはっきり飛ばし、Python にも property-based テストのお手本を置き、Windows での検査を CI で確かめると決めた判断。
tags: [quality, windows, company, ci, python, java]
status: stable
generated: { by: "claude/claude-code", at: "2026-12-07T11:25:00Z" }
---

# 判断

[会社の環境で検査が同じように効くようにする Proposal](../proposals/company-environment.md) を採用する。2026-12-07 に人間が承認した。

- 会社の環境の制約を、[Reference](../references/company-environment.md) に記録する。
- v0.8.0 で、次のものを出す。
  - 重複の検査を、jscpd（Node が要る）から、Java は PMD の CPD、Python は pylint の `duplicate-code`（6 行以上、コメント・docstring・import は数えない）に置き換える。
  - mutmut が動かない Windows では、`mutation.py` が理由を出して飛ばす。
  - Python のプロジェクトに、property-based テストのお手本を置く。
- 次の版で、テンプレートの CI に Windows の job を足し、そこで見つかった問題を直す。

# 理由

- 最初の提案の目的は、家と会社のどちらでも同じ基準が効くことだった。ところが確認は家の Linux だけで行っていて、会社では重複の検査が効かず、依存が入らないことがあった。
- 重複の検査を、Node の要らない、言語ごとに既にある道具に置き換えれば、家と会社で同じ道具・同じ基準になる。
- 重複の検査を先に置き換えると、Windows の job が会社と同じ条件（npx 無し）で回る。

# 影響

- jscpd の設定（`.jscpd.json`）と、`common.toml` の duplication の検査は無くなる。
- Python のプロジェクトの開発用の依存に、pylint が加わる（重複の検査だけに使う）。
- template-ml-research は家の Linux でだけ使うので、jscpd のままにする。
