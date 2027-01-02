# テンプレートの更新メモ

テンプレート（template-base）の版ごとに、何が変わり、プロジェクト側で何をすればよいかを書く。新しい版が上。
`copier update` のあとは、取り込んだ版までの節を読み、衝突（`<<<<<<<` の印）と新しいルールの違反を直してから commit する。

## v0.14.0

- 変わったこと: 質問に答える材料と、理由へのリンクを足した。
  - Spec の雛形に「設定」「失敗したとき」「制約と未対応」の見出しを足した。
  - `x-code` を書いた Spec に、空か雛形のままの見出しがあると止まる。
  - Spec と Architecture の `x-decisions` で、理由の Decision を指す。同じ branch で Decision を足して `x-code` のコードも変えたら、`x-decisions` に入れないと止まる。
  - モジュールの地図に、パッケージの直下の単独のファイルも載せる。
- プロジェクト側ですること:
  - `.okf/architecture/module-map.md` に、パッケージの直下のソースのファイルを足す（足りないと commit のときに名前が出る）。
  - `x-code` を書いた Spec の空の見出しを埋める（無ければ「なし」）。

## v0.13.0

- 変わったこと: AI が 1 回の読み込みで、質問の答えがある文書を選べるようにした。
  - `.okf/index.md` に、全部の文書の一覧（説明と対応するコード）を自動で作る道具（`tools/quality/doc_index.py`）を足した。一覧が古いと commit のときに止まる。
  - `AGENTS.md` に、質問への答え方を足した。
  - `review_prompt.py --docs-only` の出力に、`.okf/index.md` を入れる。
- プロジェクト側ですること: `.okf/index.md` の衝突を直したあと、`uv run --no-project --with pyyaml python tools/quality/doc_index.py --write` を 1 回実行して commit する。

## v0.12.0

- 変わったこと: コードと文書の食い違いを、レビューで見るようにした。
  - 共通のレビュー観点に、対応する Spec・Architecture との食い違いを足した。
  - レビュー依頼文（`review_prompt.py`）に、変更したファイルを `x-code` で指す文書を入れる。
- プロジェクト側ですること: `review_prompt.py` は `uv run --no-project --with pyyaml python tools/quality/review_prompt.py` で動かす（`--with pyyaml` が無いと、対応する文書が入らない）。Python では、`pyproject.toml` の `ruff` の下限を `>=0.12` にする（古い版は、道具の抑制コメントを不要と判定する）。

## v0.11.0

- 変わったこと: 知識ドキュメントとコードのリンクを、push と CI で確かめる（`tools/quality/doc_links.py`）。
  - 書いた Spec には、`x-code` と `x-tests` が要る。パッケージの直下の機能のディレクトリは、どれかの Spec の `x-code` に入れる。
  - `x-code` のコードを変えたら、その文書も直す（または `No-Doc-Update: <理由>`）。
- プロジェクト側ですること:
  - 機能のディレクトリごとに、`.okf/specs/` に Spec を書いて、`x-code` と `x-tests` を足す（1 つの Spec で複数の機能を指してもよい）。書くまで push が止まる。

## v0.10.0

- 変わったこと:
  - 決まりを変えた branch に `.okf/decisions/` の Decision が無いと、push と CI で止まる（`tools/quality/decision_record.py`）。記録の要らない変更は、commit message の `No-Decision: <理由>` の行で通る。
  - Claude Code のクラウドのセッションの開始時に、git のフックが入る（`.claude/settings.json`）。guard は、このファイルの変更に `Quality-Ack` を求める。
- プロジェクト側ですること:
  - この版を取り込む branch には、Decision を書くか `No-Decision:` の行を書く。
  - `.claude/settings.json` を自分で作っていて衝突したら、両方のフックを残す。

## v0.9.0

- 変わったこと: 知識ドキュメントを、今の状態を書くものと経緯を残すものに分けた。
  - 今の仕様を書く `.okf/specs/`（`type: Spec`）を足した。作業の前に読み、振る舞いを変えたら直す。
  - `.okf/experiments/` を外した。`type` の標準は Spec / Architecture / Proposal / Decision / Reference。
- プロジェクト側ですること:
  - `.okf/specs/overview.md` に、今の仕様を書く。
  - `.okf/index.md`・`.okf/log.md`・`.okf/decisions/adopt-okf.md` が衝突したら、両方の内容を残す。
  - Experiment を書いていたら、書いたファイルは残るが、テンプレートの `.okf/experiments/index.md` は消える（直していなければ）。使い続けるなら `index.md` を作り直して `.okf/index.md` からリンクし、標準でない `type` を使う理由を Decision に残す。

## v0.8.2

- 変わったこと: Python の検査を強め、レビュー観点を見直した。
  - `domain` が Pydantic に依存しないことを検査する、import-linter の契約を足した。検査される配置（`<パッケージ>/<機能>/domain`）を、`.okf/architecture/dependencies.md` と `AGENTS.md` に書いた。
  - CI の `uv sync` を `uv sync --locked` にした。`uv.lock` が無いか、`pyproject.toml` と合っていないと、CI が止まる。
  - ruff のルールに `ANN`（型ヒントの書き忘れ）・`BLE`（`except Exception` などで、まとめて捕まえる）・`PTH`（`os.path` ではなく `pathlib` を使う）を足した。
  - ty の `possibly-unresolved-reference`（`if` の中でしか代入していない変数を、外で使う）を error にした。
  - レビュー観点に、外から入るデータを入口で検証しているかを足した。ruff で見つかるようになった項目は外した。
- プロジェクト側ですること:
  - `pyproject.toml` が衝突したら、`select` に `ANN`・`BLE`・`PTH` を残し、`ruff` の下限を `>=0.8` にする（古い版は `self` の型ヒントまで求める）。
  - 検査を回し（`uv run --no-project python tools/quality/check.py`）、新しく出る違反を直す。型ヒントのない関数が多いと、直す所も多い。
  - 外からのデータを確かめずに `dataclass` などに詰めている所があれば直す。
  - Python: `domain` で Pydantic を使っていたら、検証を `adapters` に移し、`domain` には `dataclass` などで渡す。
  - Python: `uv lock` を実行し、`uv.lock` を commit する。

## v0.8.1

- 変わったこと: Windows で、作ったプロジェクトの検査が通るようにした。テンプレートの CI に、Windows で Python（依存は下限の版）・Java・言語なしのプロジェクトを作って検査する job を足し、そこで見つかった所を直した。
  - 改行を LF にそろえる `.gitattributes` を足した（`.bat`・`.cmd` は CRLF）。Windows の git（`core.autocrlf=true`）が CRLF で取り出すと、Java の整形の検査（Spotless）が、すべての行を違反として止めていた。
  - `check.py` が動かす道具を、Python の UTF-8 モード（`PYTHONUTF8=1`）で動かすようにした。Windows の既定の文字コードでは、日本語を出力できずに落ちる道具があった（import-linter の契約の名前など）。pre-commit のフックも、`python -X utf8` で動かす。
  - 道具のテスト（`tools/quality/tests`）が Windows でも通るようにした（道具の出力を UTF-8 で読む、PATH の区切りを OS に合わせる）。
  - Java のクリーンアーキテクチャ版で、ユースケースの雛形を作る道具（`tools/clean/new_usecase.py`）が、Windows でも LF でファイルを書くようにした（CRLF で書くと、作った直後のファイルを Spotless が止めていた）。
- プロジェクト側ですること:
  - `.pre-commit-config.yaml` を直していたら、衝突を直す。
  - Windows で、Java の整形の検査が改行で止まったら、`uv run --no-project python tools/quality/check.py --fix` で直す（Spotless が LF に書き直す）。CRLF のまま commit したファイルがあれば、`git add --renormalize .` で LF にして commit する。

## v0.8.0

- 変わったこと: 会社の環境（Windows・Node 無し）でも、検査が同じように効くようにした。
  - 重複の検出を、Node の要る jscpd から、言語ごとの道具に置き換えた。家と会社で同じ道具を使う。
    - Java: PMD の CPD（`./gradlew cpdCheck`。commit の段の `gradle-lint` で回る）。50 トークン以上の同じ並びが 2 か所にあれば止まる。import は数えない。PMD と同じ版を使う。
    - Python: pylint の `duplicate-code` だけを回す（commit の段の `duplication`）。`src/` の中で、6 行以上の同じコードが 2 か所にあれば止まる。コメント・docstring・import・引数の並びは数えない。pylint は開発用の依存に足した（ほかの lint は今までどおり ruff）。
    - `.jscpd.json` と、jscpd のテストを消した。言語なしのプロジェクトでは、重複の検査は無くなった。
  - mutmut は Windows で動かないので、Windows で `mutation.py --tool mutmut` を回すと、理由を出して飛ばすようにした（今までは落ちていた）。WSL で回すか、CI の週に 1 回の結果を見る。Java の PIT は Windows でも回る。
  - Python のプロジェクトに、property-based テストのお手本を足した（`src/<パッケージ>/allocation.py` の `split_evenly` と、`tests/test_allocation.py`）。
- プロジェクト側ですること:
  - Python: `uv sync` で pylint を入れる。`pyproject.toml` は衝突しやすいので、`pylint` が入ったかを確かめる。
  - 検査を回し（`uv run --no-project python tools/quality/check.py`）、今まで見つかっていなかった重複があれば直す。jscpd は Python の `src/` 全体を見ていたが、基準（行数とトークン数）が変わるので、見つかるものが変わる。
  - `.jscpd.json` を直していたら、更新で消えずに残る。要らないので消す。
  - お手本（Python の `allocation`）は、プロジェクトの機能ができたら消してよい。

## v0.7.2

- 変わったこと: Python の開発用の依存の下限を、会社でも入る版に下げた。
  - mutmut の下限が、出たばかりの 3.10 になっていて、新しい版がしばらく入らないパッケージのミラーでは `uv sync` が失敗していた（開発用の依存が丸ごと入らない）。使う機能（変異の行の情報）がある最も古い 3.9 にした。
  - pyyaml の下限を、Python 3.12 で入る 6.0.2 にした（6.0 は入らない）。
  - テンプレートの CI で、依存を下限の版で入れて検査するようにした。
- プロジェクト側ですること:
  - `uv sync` が失敗していたら、`pyproject.toml` の `mutmut` の下限を `>=3.9,<4` にしてから `uv sync` する（衝突したときは、こちらの値にする）。
  - 依存を足す・上げるときは、出たばかりの版を下限にしない。

## v0.7.1

- 変わったこと: UTF-8 でないファイル（Windows で書いた Shift_JIS のソースなど）が差分に入ると、guard（`tools/quality/guard.py`）が `UnicodeDecodeError` で落ちていたのを直した。commit の段では、commit 自体ができなくなっていた。
  - git の出力を、行ごとに UTF-8 で読み、読めない行は cp932 で読み、それでも読めない文字は置き換えて読むようにした（`check.py` の `decode_text`）。commit message も同じように読む。
  - 同じ読み方を、ミューテーションテスト（`mutation.py`）とレビュー依頼文（`review_prompt.py`）にも使った。レビュー依頼文には、Shift_JIS のファイルの差分も読める文字で入る。
- プロジェクト側ですること: なし。Shift_JIS のファイルがあるプロジェクトでも、guard が抑制コメントの理由やテストの削除を見るようになる。

## v0.7.0

- 変わったこと: 施策の「やること・やらないこと」を Proposal に書かせるようにした。
  - Proposal の雛形（`tools/okf/templates/proposal.md.tmpl`）の節を、目的・範囲・範囲外・受け入れ基準・未決事項・方法・承認にした。前の「成功・中止の条件」は、受け入れ基準と方法に分けた。
  - Proposal の節の検査（`tools/quality/proposal_sections.py`）を、commit の段に足した。承認待ち（`status` が `stable`・`deprecated` でない）の Proposal で、雛形にある見出しが無いか、節が空か雛形の `<...>` のままのときに止まる。承認済みの Proposal は見ない。
  - 要る節は、雛形の `# ` の見出しから読む。プロジェクトに合わせて雛形の見出しを足す・消すと、検査の基準も変わる（`tools/okf/` の変更なので `Quality-Ack` が要る）。
  - AGENTS.md の「人間の承認」に、範囲に無いことはしない、迷ったら止まって聞く、受け入れ基準を確かめてから終える、の決まりを足した。
- プロジェクト側ですること:
  - 承認待ちの Proposal があれば、新しい節を埋める（未決事項が無ければ「なし」と書く）。承認済みのものは直さなくてよい。
  - 雛形の節がプロジェクトに合わなければ、人間が決めて雛形の見出しを直す（例: 研究なら「予測」「予算」を足す）。
  - 雛形や AGENTS.md の「人間の承認」を直していたら、衝突を直す。

## v0.6.0

- 変わったこと: property-based テスト（どんな入力でも成り立つ性質を、生成した多数の入力で確かめるテスト）の道具を足した。
  - Python: Hypothesis を開発用の依存に足した。見つけた反例を覚えておく `.hypothesis/` は `.gitignore` に入れた。
  - Java: jqwik を `buildSrc` のテスト用の依存に足した。`./gradlew test` で、JUnit のテストと一緒に回る。`.jqwik-database` は `.gitignore` に入れた。お手本として、`AppTest` に `@Property` のテストを 1 つ足した（クリーンアーキテクチャ版では、`TodoTest` の 1 つを `@Property` に書き換えた）。
  - レビュー観点（`docs/rules/review/`）に、入力の範囲が広い処理には property-based テストを書くこと、その書き方を足した。GitHub Copilot の指示ファイルも生成し直した。
- プロジェクト側ですること:
  - Python: `uv sync` で Hypothesis を入れる。`pyproject.toml` と `.gitignore` は衝突しやすいので、`hypothesis` と `.hypothesis/` が入ったかを確かめる。
  - Java: `AppTest`・`TodoTest` を直していたら、衝突を直す。
  - 計算・変換・解析をする既存のコードから、性質のテストを足していく。

## v0.5.1

- 変わったこと: guard（`tools/quality/guard.py`）の見落としを直した。
  - 空白を含むパスのファイルで、抑制コメントの理由とテストの数を見ていなかった。git が、差分のパスの後ろにタブを付けるため。
  - テンプレートの中（`--root template`）の `.jinja` のファイル（`pyproject.toml.jinja`・`ArchitectureTest.java.jinja` など）を、できるプロジェクトでの名前で判定するようにした。プロジェクト側の判定は変わらない。
  - `pyproject.toml` が TOML として読めないとき、guard がエラーで落ちていた。その旨を出して、`Quality-Ack` を求めるようにした。
- プロジェクト側ですること: なし。パスに空白を含むファイルを、今後変えるときに、理由のない抑制やテストの削除が止まるようになる。

## v0.5.0

- 変わったこと: Java のとき、構成を聞く質問 `architecture`（`standard` / `clean`）を足した。既定は `standard` で、選ばなければ今までと同じものが入る。
  - `clean` を選ぶと、次のものが入る。
    - 機能の中を `domain`・`usecase`・`adapters` に分ける構成
    - お手本の機能 `todo`（ユースケース 2 つ、ポート、メモリ上の実装と、そのテスト）
    - 層の向きの検査（`ArchitectureTest` の `LAYERS_DEPEND_INWARD`・`USECASE_DOES_NOT_DEPEND_ON_IO`）
    - ユースケースの雛形を作るスクリプト（`tools/clean/new_usecase.py`）
    - AGENTS.md の「クリーンアーキテクチャ」の節
  - `ArchitectureTest.java` は、IO・フレームワークのパッケージの一覧を定数（`OUTSIDE_PACKAGES`）にまとめた。規則は変わらない。
  - 重複の検出（`.jscpd.json`）で、Java の import の行を数えないようにした（`ignorePattern`）。テストのクラスどうしで import の並びが同じになるだけで、重複として止まっていたため。import 以外の重複は、今までどおり見つける。
- プロジェクト側ですること:
  - `standard` のまま: `ArchitectureTest.java` が更新される。規則を足していたら、衝突を直す。
  - `clean` に切り替える（`uvx copier@9.19.1 update` で答えを変える）: お手本の `todo` が入る。今ある機能を、お手本と同じ層に分け直す。分け直すまでは、`ArchitectureTest` が違反を出す。`todo` は、プロジェクトの機能ができたら消してよい（モジュールの地図の行も消す）。

## v0.4.0

- 変わったこと: 変更した行のミューテーションテストを足した（`tools/quality/mutation.py`、check.py の deep の段。手で回す）。比べる branch から変えた行の変異のうち、テストが見つけた割合が `tools/quality/config.toml` の `mutation_score_fail_under`（既定 80%）を下回ると失敗する。
  - Python: mutmut。`pyproject.toml` に `[tool.mutmut]` と開発用の依存を足した。生成物の `mutants/` は `.gitignore` に入れた。mutmut は Windows で動かないので、WSL で回す。
  - Java: PIT。`buildSrc` に gradle-pitest-plugin を足した。
  - GitHub Actions: 週に 1 回と、手で動かしたとき（workflow_dispatch）に、すべてのコードを対象に回す。
  - guard: `[tool.mutmut]` の変更に `Quality-Ack` が要る。`# pragma: no mutate` には理由が要る。
- プロジェクト側ですること:
  - Python: `uv sync` で mutmut を入れる。`pyproject.toml` と `.gitignore` は衝突しやすいので、`[tool.mutmut]` と `mutants/` が入ったかを確かめる。
  - 一度 `uv run --no-project python tools/quality/mutation.py --tool <mutmut か pit> --all` で全体を回し、今の割合を見る。基準に届かないなら、生き残った変異を見つけるテストを足していく（基準を下げるのは、人間が決めて `Quality-Ack` を付ける）。

## v0.3.0

- 変わったこと: 用語集（`.okf/references/glossary.md`）とモジュールの地図（`.okf/architecture/module-map.md`）の雛形を足した。`review_prompt.py` は、この 2 つをレビュー依頼文に含める。
  - 地図の検査（`tools/quality/module_map.py`）を、commit の段に足した。パッケージとその直下の機能のディレクトリが地図に無いとき、地図に書いた場所が無いときに止まる。`src/` が無いプロジェクトでは動かない。
  - AGENTS.md に、地図で既存の部品を探すこと、名前を用語集に従わせることを足した。
- プロジェクト側ですること:
  - 地図の表に、今あるパッケージと機能のディレクトリをすべて書き、役割と使い回す部品を埋める（`uv run --no-project python tools/quality/module_map.py` が、足りない場所を出す）。
  - 用語集に、このプロジェクトのドメインの用語と、使ってよい略語を書く。
  - 雛形と同じ名前のファイルを自分で作っていたら、衝突する。中身をまとめて、どちらか 1 つにする。

## v0.2.0

- 変わったこと: 依存の向きの検査を足した。既定の決まりは「機能のあいだで循環しない」と「`<機能>/domain` は IO・フレームワーク・adapters に依存しない」の 2 つで、宣言は `.okf/architecture/dependencies.md` にある。
  - Python: import-linter の契約を `pyproject.toml` の `[tool.importlinter]` に足し、push の前に `lint-imports` を回す。
  - Java: ArchUnit の `ArchitectureTest.java` を足した（`buildSrc` の `quality-conventions` に ArchUnit を足した）。
  - guard: import-linter の契約を変える・消す変更、`ArchitectureTest.java` の変更、`@ArchTest` を減らす変更に `Quality-Ack` が要る。
- プロジェクト側ですること:
  - Python: `uv sync` で import-linter を入れる。`pyproject.toml` は衝突しやすいので、`[tool.importlinter]` が入ったかを確かめる。
  - Java: `ArchitectureTest.java` は `src/test/java/<パッケージ>/` に入る。パッケージを変えていたら、正しい場所に移し、`package` 文と `@AnalyzeClasses` を直す。
  - どちらも: 検査を回し（`uv run --no-project python tools/quality/check.py`）、違反があれば直す。直せない既存の違反は、AI が勝手に契約を弱めず、人間に相談する。
  - `.okf/architecture/dependencies.md` を、このプロジェクトの実際の構成に合わせて書き直す。

## v0.1.1

- 変わったこと: 選ばなかった言語と CI のディレクトリ（`buildSrc/`・`config/`・`gradle/`・`src/main/` など）が、空のまま作られていたのを直した。
- プロジェクト側ですること: なし（空のディレクトリは git に入らないので、残っていても害はない。気になれば消してよい）。

## v0.1.0

Copier のテンプレートとしての最初の版。

- 変わったこと: template-python・template-java を、質問（言語・CI・名前）で選ぶ 1 つのテンプレートにまとめた。
- プロジェクト側ですること: なし（この版から作ったプロジェクトには、前の版が無い）。
