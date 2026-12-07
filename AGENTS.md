# テンプレートのリポジトリの規約

このリポジトリは、プロジェクトを作るための Copier のテンプレート。AI エージェント（Claude Code、Codex など）向けの規約。本文はこのファイルだけに書く（Claude Code は `CLAUDE.md` からこのファイルを読み込む）。

## 構成

| 場所 | 中身 |
|---|---|
| `copier.yml` | 作るときの質問（名前・言語・CI）と、選ばなかった言語のファイルを外す設定 |
| `template/` | できるプロジェクトに入るファイル。`.jinja` で終わるファイルだけが、答えで書き換わる |
| `template/AGENTS.md.jinja` | できるプロジェクトの AI 向けの規約 |
| `template/docs/template-updates.md` | 版ごとの更新メモ（何が変わり、プロジェクト側で何をすればよいか） |
| `tools/template/` | テンプレートからプロジェクトを作って検査する道具と、そのテスト |
| `.okf/` | このテンプレート自体の知識ドキュメント（提案・判断・参照） |

## 開発

`template/` はそのままでは動かせない。変えたら、プロジェクトを作って検査する。

```bash
uv run --no-project --with copier==9.19.1 --with pytest pytest -q tools/template/tests   # 選んだファイルだけが入るか
uv run --no-project --with copier==9.19.1 python tools/template/check_template.py         # 全部の言語で検査 (Java は数分)
uv run --no-project --with copier==9.19.1 python tools/template/check_template.py --language python --keep /tmp/p  # 作ったものを残す
uv run --no-project --with copier==9.19.1 python tools/template/check_template.py --language python --lowest  # 依存を下限の版で入れて検査
```

- `.jinja` のファイルと、変数や条件を入れたファイル名は最小限にする。言語で変わるのは、ファイルの有無（`copier.yml` の `_exclude`）で分けるのを先に考える。
- 言語に依らないファイル（`tools/quality/`・`docs/rules/review/` など）は、どの言語のプロジェクトにも同じものを入れる。
- 新しい関数やクラスを書く前に、同じ働きのものが既にないかを検索で確かめる。レビュー観点は `template/docs/rules/review/` にある。
- 依存の版は、会社でも入る版にする。会社のパッケージのミラーには、出たばかりの版がしばらく入らない（mutmut 3.10.0 が、出て 5 日後に入らなかった）。
  - 新しく足す・上げる版（下限と、固定する版の両方）は、出てから 2 週間以上たったものにする。最新版をそのまま書かない。
  - Python の下限は、使う機能がある最も古い版にする。`--lowest` の検査（CI でも回る）で、下限の版で動くことを確かめる。

## 検査を弱めない

できるプロジェクトの規約（`template/AGENTS.md.jinja` の「検査を弱めない」）は、ここでも `template/` の下のファイルに効く。`git commit` のフックで `template/tools/quality/guard.py --root template` が動く。

- **AI は `Quality-Ack` を自分で書かない。** 必要なときは、どの変更がなぜ必要かを説明して、人間に commit してもらうか、その commit について明示的な許可をもらう。
- **`--no-verify` でフックを飛ばさない。**

## 版を出す

1. `template/docs/template-updates.md` に、新しい版の節（変わったこと・プロジェクト側ですること）を書く。
2. Pull Request を人間がマージしたあと、人間が `main` に `vX.Y.Z` のタグを付ける。`copier update` はタグの版を取り込む。
3. 会社の GitLab の写しを更新するときは、`python tools/template/changed_files.py <前の版> <新しい版>` で、運ぶファイルと消すファイルの一覧を出す。

## 知識ドキュメントは OKF で書く

このテンプレートの知識ドキュメントは `.okf/` の Open Knowledge Format (OKF) v0.3 バンドルに置く。検討や実装を始める前に、`.okf/index.md`、関係する種別の `index.md`、関係する Decision を読むこと。書き方は `template/AGENTS.md.jinja` の「知識ドキュメントは OKF で書く」と同じ。終わる前に次を実行し、エラーと警告を直す。

```bash
uv run --no-project --with pyyaml python template/tools/okf/validate.py .okf --strict
```

- Proposal は人間の承認を得てから実行に移す。承認後に Decision を書く。
- 勝手に既存ドキュメントを書き換えない。書き直しは提案して承認を得てから行う。
