# プロジェクト名

<このプロジェクトの目的を1〜2文で>

## セットアップ

<環境構築の手順>

git のフックを入れる。commit・commit message・push の 3 つのフックがまとめて入る。

```bash
uvx pre-commit install
```

重複の検出（jscpd）は Node で動く。Node が無いときは、検査を飛ばして警告する。

## 使い方

<実行方法・成果物の見方>

## 開発

```bash
uv run --no-project python tools/quality/check.py              # 検査 (push まで)
uv run --no-project python tools/quality/check.py --stage commit  # 速い検査だけ
uv run --no-project python tools/quality/check.py --list       # 有効な検査の一覧
uv run --no-project python tools/quality/review_prompt.py      # チャット型の AI に渡すレビュー依頼文 (review.md)
```

フックで動く検査は次のとおり。中身はすべて `tools/quality/` にある。

| いつ | 検査 |
|---|---|
| commit | `check.py --stage commit`（言語の lint・整形・型、重複、AI 向け指示ファイルの食い違い、OKF の検証） |
| commit message を書いたあと | `guard.py`（理由のない抑制コメント、検査の設定を弱める変更、テストの削除） |
| push | `check.py --only-stage push`（テスト、変更した行のカバレッジ、push する commit すべての guard） |

- 抑制コメントには理由を書く（例: `import foo  # noqa: F401 -- 再エクスポートのため`）。
- 検査を弱める変更が本当に必要なときは、確認したうえで commit message に `Quality-Ack: <理由>` の行を書く。
- 変更した行のカバレッジの基準と、比べる branch は `tools/quality/config.toml` にある。

```bash
# コミット時にフックがファイルを書き換えたら（Failed になる）、
# 修正後のファイルを add してからコミットし直す
git add -u
git commit

# "Stashed changes conflicted with hook auto-fixes... Rolling back fixes..." が出たら、
# 未ステージの変更が自動修正とぶつかっている。ファイルは元に戻っているので、
# 未ステージの変更を先に片付けて（add するか stash する）からコミットし直す
git status
```

CI は GitHub Actions（`.github/workflows/ci.yml`）と GitLab CI（`.gitlab-ci.yml`）の両方を用意している。使わないほうは消してよい。GitLab の Runner が使えないあいだは `.gitlab-ci.yml` を置かない。

## ドキュメント

知識ドキュメント（提案・判断・実験・設計・参照）は `.okf/` にあります（Open Knowledge Format）。入口は [.okf/index.md](.okf/index.md)、AI エージェント向けの規約は [AGENTS.md](AGENTS.md) を参照（`CLAUDE.md` はこれを読み込むだけ）。
