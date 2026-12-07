---
type: Reference
title: 会社の環境の制約
description: テンプレートから作ったプロジェクトを会社で使うときの、環境の制約。テンプレートの検査と CI は、この制約の中で動くように作る。会社の名前やホスト名は書かない（このリポジトリは公開）。
tags: [company, windows, environment]
generated: { by: "claude/claude-code", at: "2026-12-07T11:25:00Z" }
sources:
  - id: proposal
    resource: /proposals/company-environment.md
    title: 会社の環境で検査が同じように効くようにする提案（人間が会社で使ってみた結果を記録）
  - id: base-proposal
    resource: /proposals/ai-code-quality.md
    title: AI が書くコードの質を上げる提案（使う環境の前提）
---

# 制約

| 項目 | 会社 | 家 | テンプレートでの扱い |
|---|---|---|---|
| OS | Windows。WSL は使えない[^proposal] | Windows では WSL を使う。CI は Linux[^proposal] | Windows で動くように作り、CI の Windows の job で確かめる |
| Node（npx） | 使えない[^proposal] | 使える | Node の要る道具を、検査に使わない |
| Python のパッケージ | ミラーに、出たばかりの版がしばらく入らない。mutmut 3.10.0 が、出て 5 日後に入らなかった（3.9.0 は入った）。期間は分からない[^proposal] | PyPI | 依存の下限と固定する版は、出てから 2 週間以上たったものにする。下限の版で動くことを CI で確かめる |
| ミューテーションテスト | mutmut は Windows で動かないので、Python は回らない。Java の PIT は回る[^proposal] | WSL か CI で回す | mutmut が動かない環境では、理由を出して飛ばす |
| AI | M365 Copilot（チャットのみ。リポジトリを読めず、コマンドも実行できない）[^base-proposal] | Claude Code | チャットに渡すレビュー依頼文を作る（`review_prompt.py`） |
| git のホストと CI | GitLab。CI の Runner は使えない[^base-proposal] | GitHub Actions | 手元の pre-commit・pre-push を最後の砦にする |

# まだ分からないこと

- Java の依存（Maven）と Gradle の配布物を、会社で取れるか。まだ試していない。
- パッケージのミラーに新しい版が入るまでの期間。

[^proposal]: proposal
[^base-proposal]: base-proposal
