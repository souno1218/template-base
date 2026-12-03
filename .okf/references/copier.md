---
type: Reference
title: Copier 9.19.1 の仕様（テンプレートで使うところ）
description: テンプレートを Copier にまとめるとき（段階 2C）に、一次資料で確かめた Copier の仕様。質問の条件、ファイルの出し分け、更新と衝突の扱い。
tags: [copier, template]
resource: https://pypi.org/project/copier/9.19.1/
generated: { by: "claude/claude-code", at: "2026-12-03T22:55:00Z" }
sources:
  - id: copier-docs
    resource: https://pypi.org/project/copier/9.19.1/
    title: Copier 9.19.1 の配布物 (sdist) に含まれる docs/ (creating.md・configuring.md・updating.md・changelog.md)
---

# 確かめたこと

- `.jinja` で終わるファイルだけを Jinja で書き換える。条件でファイルを出し分けるとき、`.jinja` は条件の外に書く必要があり、そうすると中身も Jinja で書き換わる。[^copier-docs]
- `_exclude` の各要素は Jinja で書け、できたプロジェクトでのパスに対して gitignore と同じ形で効く。1 つの要素に複数行の型を書けるのは 9.18.0 から。[^copier-docs]
- `_subdirectory` を指定すると、テンプレートの中身をそのディレクトリに分けられ、`_exclude` の既定値は空になる。1 つのリポジトリに 1 つのテンプレートが推奨（版をタグで管理するため）。[^copier-docs]
- 質問の `when` が偽なら質問を飛ばし、答えは記録しない。既定値は、書き換えのときに使える。`validator` が空でない文字列になると、答えを受け付けない。[^copier-docs]
- ディレクトリ名に `/` を入れずに階層を作るには、`_copier_conf.sep` で区切る。[^copier-docs]
- `copier update` は、タグを PEP 440 で比べて最新の版を取り込む。プロジェクトは git で管理され、`git status` がきれいである必要がある。衝突は既定で `<<<<<<<` の印をファイルに入れ（`--conflict rej` なら `.rej` を作る）、これを commit しないためのフックを置くことが推奨されている。[^copier-docs]
- 手元の git リポジトリのテンプレートを `HEAD` で使うと、commit していない変更も含めて書き換える（警告が出る）。[^copier-docs]
- `.copier-answers.yml` は手で直さない。答えを変えるときは `copier update` で答え直す。[^copier-docs]

# テンプレートでの使い方

- `copier.yml` の `_exclude` で、選ばなかった言語と CI のファイルを外す。Jinja で書き換えるファイルは、名前や言語で中身が変わるものだけにする。
- できるプロジェクトの pre-commit に、衝突の印と `.rej` を止めるフックを入れる。

[^copier-docs]: Copier 9.19.1 の配布物 (sdist) に含まれる docs/
