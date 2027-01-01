---
type: Spec
title: テンプレートの振る舞い
description: テンプレートが、できるプロジェクトと既存のプロジェクトに対して守ること。使い方は README.md、構成と開発の決まりは AGENTS.md にある。
tags: [spec, template]
x-code: [template/, copier.yml, tools/template/]
x-tests: [tools/template/tests/]
generated: { by: "claude/claude-code", at: "2027-01-01T18:00:00Z" }
---

# 守ること

| こと | 確かめ方 |
|---|---|
| どの言語を選んでも、作った直後のプロジェクトが `check.py` を通る | `tools/template/check_template.py` |
| 選んだ言語と CI のファイルだけが入る | `tools/template/tests/` |
| 最新のタグから作ったプロジェクトを、`copier update` で更新できる | CI の `update from the latest tag` |
| Windows で、Node を使わずに検査が動く。Python の依存は下限の版で動く | CI の `windows` の job と `--lowest` |

使う環境の制約は [会社の環境の制約](../references/company-environment.md) にある。
