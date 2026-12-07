---
type: Proposal
title: 会社の環境 (Windows・Node 無し・遅れて入るパッケージ) で、テンプレートの検査が同じように効くようにする
description: 会社の環境の制約を記録し、Windows での検査を CI で確かめ、Node の要る重複の検査を言語ごとの道具に置き換え、Windows で動かない mutmut をはっきり飛ばし、Python にも property-based テストのお手本を置く提案。
tags: [quality, windows, company, ci, python, java]
status: draft
generated: { by: "claude/claude-code", at: "2026-12-07T11:30:00Z" }
sources:
  - id: base-proposal
    resource: /proposals/ai-code-quality.md
    title: AI が書くコードの質を上げる提案（家と会社のどちらの環境でも同じ基準が効くようにする）
  - id: updates
    resource: https://github.com/souno1218/template-base/blob/main/template/docs/template-updates.md
    title: テンプレートの更新メモ（v0.7.2 で mutmut の下限を下げた経緯）
---

# 目的

最初の提案は、家と会社のどちらの環境でも同じ基準が効くことを目的にしていた。[^base-proposal] ところが、ここまでの確認は家の Linux だけで行っていて、会社で使ってみると次の問題が出た。

- 出たばかりの版の依存（mutmut 3.10）が会社のパッケージのミラーに無く、`uv sync` が失敗した（v0.7.2 で直した）。[^updates]
- 会社の PC では npx が使えない。重複の検査（jscpd）は「npx が無い」と警告して飛ばされ、会社では効いていない。
- 会社の PC は Windows で、WSL も使えない。mutmut は Windows で動かないので、Python のミューテーションテストは回らない。
- Windows でテンプレートの検査（check.py・フック・`gradlew` など）が動くかを、まだ一度も確かめていない。

会社の環境の制約を記録し、それを CI で真似て確かめることで、会社で初めて壊れていると気づくことを無くす。

# 範囲

1. **会社の環境を記録する**: `.okf/references/company-environment.md`（Reference）に、会社の環境の制約を書く。このリポジトリは公開なので、会社の名前やホスト名は書かず、制約だけを書く。
   - OS は Windows。WSL は使えない。
   - Node（npx）は使えない。
   - Python のパッケージのミラーには、出たばかりの版がしばらく入らない（mutmut 3.10.0 が出て 5 日後に入らなかった。期間は分からないが、1 週間前後と見ている）。
   - AI は M365 Copilot（チャットのみ）。git のホストは GitLab で、CI の Runner は使えない。
   - 家の Windows では WSL を使う。
2. **Windows での検査を CI で確かめる**: テンプレートの CI に、GitHub Actions の Windows の runner で、Python と Java のプロジェクトを作って push までの検査と道具のテストを回す job を足す。Python の依存は下限の版で入れる（`--lowest`）。この job で見つかった、Windows で動かない所を直す。
3. **重複の検査を、Node の要らない道具に置き換える**: jscpd をやめ、言語ごとの profile に移す。家と会社で同じ道具を使う。
   - Java: PMD の CPD（重複を見つける機能）を Gradle から回す。PMD は既に入っているので、新しい依存は要らない見込み。
   - Python: pylint の `duplicate-code` だけを有効にして回す（pylint はこの検査だけに使い、ほかのルールは ruff に任せる）。
   - 今の基準（Java は 50 トークン、import の並びは数えない）に近い設定にする。`.jscpd.json` と、`common.toml` の duplication の検査は消す。
4. **mutmut が動かない環境では、はっきり飛ばす**: `mutation.py --tool mutmut` を Windows で動かしたときは、「mutmut は Windows で動かない。WSL で回すか、CI の週 1 回の結果を見る」と出して、失敗ではなく飛ばす（npx が無いときと同じ扱い）。Java の PIT は Windows でも動くので、そのまま。
5. **Python にも property-based テストのお手本を置く**: Java の `App.add` と同じくらいの小さな関数と、そのテスト（具体的な値の例と、Hypothesis の `@given` を 1 つ）を、Python のプロジェクトに入れる。
6. 更新メモに新しい版の節を書く。AGENTS.md（テンプレートとこのリポジトリ）の、重複の検査と mutmut についての記述を直す。

# 範囲外

- 会社の GitLab の CI を動かすこと（Runner が使えないため）。
- Windows で mutmut の代わりになる、Python のミューテーションテストの道具に乗り換えること。
- template-ml-research への適用。あちらは家の Linux でだけ使うので、jscpd のままにする。文字コードの修正（v0.7.1）の写しは、別に行う。
- 会社のパッケージのミラーの遅れを、CI で正確に真似ること（遅れの期間が分からないため）。下限の版の検査（v0.7.2）と、版の決め方（出てから 2 週間以上）で代える。
- Java の依存（Maven）が会社で取れるかの確認。会社でまだ試していないので、試して問題が出たら別に扱う。

# 受け入れ基準

- `.okf/references/company-environment.md` があり、`validate.py --strict` が通る。
- テンプレートの CI の Windows の job で、Python（依存は下限の版）と Java のプロジェクトの、push までの検査と道具のテストが通る。
- 重複の検査:
  - Java: 同じ 50 トークン以上のコードを 2 か所に置くと、push までの検査が止まる。import の並びが同じだけでは止まらない。
  - Python: 同じ数行以上のコードを 2 か所に置くと、push までの検査が止まる。
  - どちらも、npx が無い環境で動く。`tools/quality/tests` などのテストで確かめる。
- Windows で `mutation.py --tool mutmut` を動かすと、理由を出して飛ばす（失敗しない）。テストで確かめる（OS の判定を差し替えて確かめる）。
- Python のプロジェクトに、property-based テストのお手本があり、push までの検査（カバレッジを含む）が通る。
- `check_template.py` が、Linux の 4 つの言語（none・python・java・java-clean）で通る。前の版からの `copier update` でも通る。

# 未決事項

1. Python の重複の基準（何行以上で止めるか）。案は、pylint の `min-similarity-lines` を 6 にし、コメント・docstring・import は数えない。
2. pylint の版。版の決め方に従い、出てから 2 週間以上たった版を下限にする。
3. 版の出し方。案は 2 つに分ける。
   - v0.8.0: 1・3・4・5（重複の検査の道具が変わるので、minor の版にする）。
   - v0.8.1 以降: 2 の Windows の job と、そこで見つかった問題の修正。
   - 2 を先に入れると、どこが壊れているかが先に分かる。ただ、重複の検査を置き換えたあとでないと、Windows の job が jscpd（npx）の分だけ会社と違ってしまう。そのため 3 を先にする。

# 方法

1. この提案の承認を得て、Decision を書く。
2. 1（記録）を書く。
3. 3・4・5 を作り、Linux で `check_template.py` を回して、v0.8.0 の Pull Request にする。`tools/quality/` の変更には `Quality-Ack` が要るので、commit の前に許可をもらう。
4. 2 の Windows の job を足し、落ちた所を直して、次の版の Pull Request にする。直す量が多いときは、止まって相談する。

# 承認

承認待ち。承認後は status を stable にし、判断を Decision に書く。

[^base-proposal]: base-proposal
[^updates]: updates
