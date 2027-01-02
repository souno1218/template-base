---
type: Proposal
title: 検査を黙って外せる抜け道をふさぎ、No-Doc-Update を文書ごとにする
description: guard.py が見逃す設定ファイル・設定のキー・抑制の書き方・テストの骨抜きを止め、文書を直さない理由を文書ごとに書かせ、実測した抜け道がすべて止まったら終わりとする提案。
tags: [quality, guard, okf, ai]
status: draft
generated: { by: "claude/claude-code", at: "2027-01-02T08:27:48Z" }
---

# 目的

検査を弱める変更と、文書の直し忘れが、人間に見えないまま通らないようにする。

2027-01-02 に、v0.14.0 の内容から Python のプロジェクトを作り、抜け道を置いて動かした。次の表の「通る」は、`guard.py` が何も言わず、止まるはずの検査も成功したもの。

| 番号 | 抜け道 | 結果 |
|---|---|---|
| 1 | `ruff.toml`・`.ruff.toml`・`ty.toml`・`pytest.ini`・`.coveragerc`・`.pylintrc` などを新しく足す。`pyproject.toml` より優先して読まれる | `ruff.toml` と `pytest.ini` は通る。ほかは、読まれて設定が変わることだけを実測した。`guard.py` は新しいファイルを止めない（コードから確認） |
| 2 | `src/pyproject.toml` を足し、その中で ruff のルールを減らす | ruff が通る。`guard.py` は根の `pyproject.toml` しか見ない（コードから確認） |
| 3 | `[tool.ruff]` に `include = ["tests/**"]` を足し、`src` を検査から外す | 通る。`include` を「足すと厳しくなる」と決めているため |
| 4 | `addopts` に `--ignore=<テスト>` を足す | 通る。同じ理由 |
| 5 | `[tool.pylint]` で、重複の検査からファイルを外す | pylint が通る。見張る表に入っていない（コードから確認） |
| 6 | `conftest.py` に `collect_ignore` を書く | 通る |
| 7 | `# flake8: noqa: F401`・`# ruff: disable[F401]` を理由なしで書く | 通る。`# ruff: noqa: F401`・`# ruff: ignore[F401]`・`# ruff: file-ignore[F401]`・`# pylint: disable=duplicate-code` も検査を止め、`guard.py` の検出の型に合わない |
| 8 | テストの `assert` を、すべて `print` に変える | 通る。テストの関数の数しか数えない |
| 9 | 2 つの Spec のコードを変え、片方だけの理由を `No-Doc-Update:` に書く | 両方通る。1 行で branch 全体の直し忘れが通る |

# 範囲

`template/` の下を変える。1 つの Pull Request にし、版は v0.15.0 にする。

## guard.py

「Ack が要る」は、commit message に `Quality-Ack: <理由>` が無ければ止めること。

- **優先して読まれる設定ファイル（1・2）**: 次のファイルを足す・変える・消すときは、Ack が要る。
  - どの階層でも: `ruff.toml`・`.ruff.toml`
  - 根: `ty.toml`・`pytest.ini`・`.pytest.ini`・`pytest.toml`・`.pytest.toml`・`.coveragerc`・`.coveragerc.toml`・`.importlinter`・`.pylintrc`・`pylintrc`・`setup.cfg`・`tox.ini`
  - 根より下の `pyproject.toml` は、`[tool.ruff]` があるときだけ
- **設定のキー（3・4・5）**
  - `include` を新しく足すには、Ack が要る。既にある `include` に値を足すのは、今までどおり通す。
  - `addopts` は、どの変更にも Ack が要る。
  - 見張る表に `tool.pylint` を足す。
- **テストの収集（6）**: `conftest.py` に `collect_ignore`・`collect_ignore_glob`・`pytest_ignore_collect` を足すには、Ack が要る。
- **抑制の書き方（7）**: 表の 7 の書き方にも、`# noqa` と同じく、同じ行の ` -- 理由` を求める。理由を添えても ruff の抑制が効くことは確かめた。`# ruff: enable` は抑制をやめる印なので求めない。
- **テストの骨抜き（8）**: テストのファイルで、確かめる行の数が減ったら Ack が要る。数えるのは、Python では `assert`・`pytest.raises`・`pytest.warns`、Java では `assert` で始まるメソッドの呼び出しと `fail(`。

## doc_links.py

- `No-Doc-Update: <文書のパス> -- <理由>` の形にする。1 行が、書いた文書だけを通す。複数の文書には、文書ごとに行を書く。
- 無い文書を指す行、文書のパスか理由の無い行（今までの書き方を含む）は止める。
- 止めるときは、そのまま写して理由を書ける行を、文書ごとに表示する。

## 文書

- `AGENTS.md.jinja` の「検査を弱めない」と「コードへのリンク」、`guard.py` と `doc_links.py` の冒頭の説明を直す。`.github/copilot-instructions.md` は道具で作り直す。
- `docs/template-updates.md` に v0.15.0 の節を書く。

# 範囲外

- 空行を足すだけで文書を「直した」とみなすこと、本文に書いた無いパスや関数名、commit していない変更を `doc_links.py` が見ないこと。別の提案にする。
- 比べる branch が無いときや、`main` へ直接 push したときに、差分を見る検査が何もしないこと。
- ruff の `S`（セキュリティ）の採否と、ty の検査の範囲を広げること。
- `guard.py` の決まりをプロファイルへ移すこと。研究とナレッジベースの土台を作るときに扱う。
- `assert True` のような、数の減らない骨抜きを見つけること。ミューテーションテストとレビューで見る。
- `# fmt: off`・`# fmt: skip`。整形だけの抑制で、間違いを隠さない。
- すべての抜け道をふさぐこと。うっかりと、AI が検査を通すためにする近道を止めるのが目的で、悪意のある回避は防げない。

# 受け入れ基準

- 表の 1〜8 のそれぞれについて、`guard.py` が止めることを `tools/quality/tests/test_guard.py` で確かめる。1 は、範囲に挙げたファイルすべてを試す。
- 次が今までどおり通ることを、同じテストで確かめる: 理由のある抑制、`select` への追加、既にある `include` への追加、import-linter の契約の追加、確かめる行の数が減らないテストの書き直し。
- `--root template` でも、`.jinja` の付いた名前で同じ判定になることを、テストで確かめる。
- 2 つの Spec のコードを変えて片方だけの行を書くと、もう片方で止まり、両方書くと通ることを、`test_doc_links.py` で確かめる。無い文書、理由なし、今までの書き方で止まることも確かめる。
- `tools/template/check_template.py` が全部の言語と `--lowest` で通り、v0.14.0 から `copier update` できる。

# 未決事項

1. 確かめる行の数が減ったときに止めるか（8）。テストを整理して `assert` をまとめただけでも止まり、そのたびに人間の Ack が要る。案: 止める。テストの骨抜きは、検査を通すための近道として起きやすく、ほかの自動の検査では見つからない。
2. `addopts` を、厳しくする追加（`--strict-markers` など）でも止めるか。案: 止める。変えることが少なく、安全な引数の一覧を保つほうが手間になる。
3. `setup.cfg` と `tox.ini` は、検査と関係の無い用途でも使う。丸ごと Ack の対象にするか。案: する。テンプレートは使っておらず、中身の判定を足すほどではない。
4. 今までの `No-Doc-Update: <理由>` を、しばらく通すか。案: 通さない。見るのは比べる branch からの commit だけなので、影響するのは更新のときに開いている branch だけ。直し方を更新メモに書く。
5. 理由を書いたあと、同じ branch でそのコードをさらに変えても、その行は効いたままになる。案: このままにする。commit の順まで見ると複雑になるので、レビューで見る。

# 方法

1. この提案の承認を得て、Decision を書く。
2. 先に表の抜け道のテストを書き、落ちることを確かめてから、`guard.py`・`doc_links.py` の順に直す。
3. `tools/quality/` の既にあるファイルを変える commit には `Quality-Ack` が要るので、その前に許可をもらう。
4. 厳しくしたことで、作った直後のプロジェクトや `copier update` が止まったら、例外を足さずに人間に相談する。

# 承認

承認待ち。承認後は status を stable にし、判断を Decision（`.okf/decisions/guard-loopholes.md`）に書く。
