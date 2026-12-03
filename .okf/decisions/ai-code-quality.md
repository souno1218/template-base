---
type: Decision
title: AI が書くコードの質を、言語ごとに切り替わる検査とレビュー観点で上げる施策を始める
description: 4 層の仕組み（機械の検査・AI への指示・AI の操作を止める・AI のレビュー）を、段階 1・2・2C・3 の順に作ると決めた判断。
tags: [quality, ai, testing, architecture, java, python]
status: stable
generated: { by: "claude/claude-code", at: "2026-12-03T14:53:08Z" }
---

# 判断

[AI が書くコードの質を上げる Proposal](../proposals/ai-code-quality.md) を採用し、施策を始める。2026-12-03 に人間が承認した。

決めたことは次のとおり。詳細は Proposal に書いてある。

- 仕組みを 4 層（機械の検査、AI への指示、AI の操作を止める、AI のレビュー）に分ける。機械の検査は、AI ツールに依存しない `tools/quality/check.py` に集め、言語は実行時にファイルを見て切り替える。
- 会社の GitLab では Runner が使えないので、手元の pre-commit と pre-push を最後の砦にする。CI は、使える環境で同じ入口を呼ぶ二重の守りにする。
- AI ツールごとの違いは、指示とレビューの出入り口だけで吸収する。家は Claude Code、会社は今は M365 Copilot（`.md` のファイルを入れる）、将来は GitHub Copilot。
- アーキテクチャは固定せず、依存の向きを宣言して機械で検査する仕組みを持つ。クリーンアーキテクチャは、Java の上に重ねる版として段階 3 で作る。
- まず Copier なしで、言語ごとの普通のリポジトリとして作る。段階 2 の直後に、Copier でまとめる変更を別の Pull Request にして試す。使いにくければ Copier なしに戻す。
- template-ml-research は家専用とし、会社向けの仕組みは入れない。

# 理由

- 機械の検査を AI ツールから切り離せば、家・会社・将来のどの環境でも同じ基準が効く。
- 段階に分け、Copier を別の Pull Request にすることで、中身と包装を別々にレビューでき、合わなければ戻せる。

# 影響

- 段階 1 として、template-python に ruff のルールの拡張、抑制と設定変更の検査、diff-cover、jscpd を入れる。
- 段階 2 の前に、template-java のリポジトリ（公開）を用意する。
- 段階ごとに Pull Request にし、人間がマージしてから次に進む。
