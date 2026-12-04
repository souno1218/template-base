# テンプレートの更新メモ

テンプレート（template-base）の版ごとに、何が変わり、プロジェクト側で何をすればよいかを書く。新しい版が上。
`copier update` のあとは、取り込んだ版までの節を読み、衝突（`<<<<<<<` の印）と新しいルールの違反を直してから commit する。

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
