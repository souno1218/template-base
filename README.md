# template-base

AI と一緒に開発するプロジェクトを作るための [Copier](https://copier.readthedocs.io/) のテンプレート。作るときに言語（Python・Java・なし）と CI を選ぶと、その言語の検査の道具一式、レビュー観点、AI 向けの規約、知識ドキュメント（OKF）の入ったプロジェクトができる。

## プロジェクトを作る

uv と git が要る。

```bash
uvx copier@9.19.1 copy gh:souno1218/template-base my-project
```

質問に答えると、`my-project/` ができる。

| 質問 | 選択肢 | 入るもの |
|---|---|---|
| `project_name` | 自由（英小文字・数字・ハイフン） | README の題、`pyproject.toml` や `settings.gradle.kts` の名前 |
| `language` | `python` / `java` / `none` | 言語の検査の道具（ruff・ty・pytest、または Gradle の Spotless・Checkstyle・PMD・Error Prone・NullAway・JUnit・JaCoCo） |
| `package_name` | Python のとき | `src/<package_name>/` |
| `java_package` | Java のとき | `src/main/java/<パッケージ>/`、`build.gradle.kts` の `group` と `mainClass` |
| `architecture` | Java のとき。`standard` / `clean` | `clean` なら、機能の中を `domain`・`usecase`・`adapters` に分ける構成、お手本の機能 `todo`、層の向きの検査、ユースケースの雛形を作る `tools/clean/new_usecase.py` |
| `ci` | `github` / `gitlab` / `none` | CI の設定。会社の GitLab で Runner が使えないあいだは `none` |

どの選択肢でも入るもの: 検査をまとめて回す `tools/quality/check.py`、検査を弱める変更を止める `guard.py`、git のフックの設定、共通のレビュー観点、チャット型の AI に渡すレビュー依頼文を作る `review_prompt.py`、OKF のバンドル。

作ったら、git のフックを入れる。

```bash
cd my-project
git init -b main && git add -A && git commit -m "テンプレートから作る"
uvx pre-commit install   # Python のプロジェクトでは uv sync のあと uv run pre-commit install
```

## テンプレートの新しい版を取り込む

作ったプロジェクトで、作業を commit してから実行する。

```bash
uvx copier@9.19.1 update
```

何が変わり、プロジェクト側で何をすればよいかは、プロジェクトの `docs/template-updates.md` にある。

## 会社の PC から GitHub に接続できないとき

会社の GitLab に、このリポジトリの写しを置いて使う。

1. 家で、前の版から変わったファイルと消えたファイルの一覧を出す。
   ```bash
   python tools/template/changed_files.py v0.1.0 v0.2.0 --export /tmp/v0.2.0
   ```
2. 一覧のファイルを写しに運び、消えたファイルを消して commit し、同じ版のタグ（`v0.2.0`）を付けて push する。
3. プロジェクトでは、写しを指して作る・更新する（`uvx copier@9.19.1 copy <写しの URL> my-project`）。

## このテンプレートを開発する

構成と規約は [AGENTS.md](AGENTS.md) にある。テンプレートの施策の提案・判断は [.okf/index.md](.okf/index.md) から読む。
