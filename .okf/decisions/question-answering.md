---
type: Decision
title: ディレクトリを渡した AI が、少ない読み込みで質問に答えられるようにする
description: 文書の一覧の自動生成と質問への答え方の規約を先に入れ、次に答える材料と理由へのリンクを足すと決めた判断。
tags: [okf, process, ai]
status: stable
generated: { by: "claude/claude-code", at: "2027-01-02T04:30:00Z" }
---

# 判断

[AI が少ない読み込みで質問に答えられるようにする Proposal](../proposals/question-answering.md) を採用する。2027-01-02 に人間が、未決事項を案のとおりで承認した。

- 段階 1（一覧と答え方、v0.13.0）、段階 2（書く場所と理由へのリンク、空欄の検査、v0.14.0）の順に、別々の Pull Request で入れる。
- 受け入れの確認の質問は、Claude が、会話を持たない別のエージェントを起動して行う。

段階 1 の実装で、次のようにした。

- 一覧には、Spec・Architecture・Decision・Proposal だけでなく、Reference など `type` のある文書をすべて載せる（用語の質問に、一覧から行けるようにする）。
- 雛形の `index.md` は、構成で一覧が変わるので `index.md.jinja` にした。
- `index.md.jinja` にしたので、描画前の `template/.okf` の検証を、このリポジトリのフックと CI から外した。描画前だと最上位の `index.md` が無いという警告で止まる。作ったプロジェクトの検査が、描画したあとの `.okf` を同じ検証にかける。2027-01-02 に人間が承認した。

段階 2 の実装で、次のようにした。

- `x-decisions` に入れる検査は、その branch で `x-code` のコードを変えた文書のすべてに、足した Decision を求める。`No-Doc-Update:` の行では飛ばせない。
- 地図に載せる単独のファイルは、`.py`・`.java`・`.kt` で、`__init__.py` と `package-info.java` は除く。

# 理由

業務では、ディレクトリを丸ごと AI に渡して質問する。手で保つ索引は直し忘れるので、frontmatter から作り、古ければ検査で止める。

# 影響

作成済みのプロジェクトは、更新のあとに一覧を 1 回作る。
