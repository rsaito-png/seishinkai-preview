# GEMINI.md — 星心会 公式HP（Google Antigravity 用の引き継ぎルール）

このリポジトリを直す AI（Google Antigravity など）が、毎回最初に読むルール書です。
新しい会話でも記憶が引き継がれないので、作業の前に必ずこのファイルを読んでください。

## 1. プロジェクト概要

- **一般社団法人星心会（三重県四日市市）の公式ホームページ**。福祉サービスや企業向け事業を紹介する静的サイトです。
- 公開URL：https://psr-seishinkai.org/
- 公開方法：GitHub の `rsaito-png/seishinkai-preview` を、GitHub Pages で `main` ブランチのルート（`/`）から公開しています。
- 作り：Python 3.12（標準ライブラリのみ）の `_src/build.py` が、`content/*.md` とスクリプト内の原稿から HTML を作ります。お問い合わせフォームだけ Supabase（東京リージョン）につながっています。
- `CNAME`（psr-seishinkai.org）と `.nojekyll` は公開に必要なファイルです。削除・変更しないでください。職員ポータルは別リポジトリ（`rsaito-png/portal`）です。

## 2. 絶対ルール（個人情報・秘密・言葉づかい）

**このリポジトリは公開されています。** `_src/` や `content/`、過去のコミットも含め、誰でも見られます。

- 利用者・保護者・職員の**実名**、受給者証番号、電話番号以外の個人連絡先（自宅住所、個人のメールアドレス、LINE など）や個人の電話番号を、コード・原稿・コメント・画像・テストデータ・**コミットメッセージのどこにも一切書かない**。掲載してよい電話番号は、すでに公開している法人・事業所の窓口のものです。
- パスワード、APIキー、トークン、Supabase の **service role キー**、DB の接続文字列などを、コミットメッセージも含めて一切書かない。
- お問い合わせの実データや、利用者を特定できる写真（位置情報などのメタデータを含む）を置かない。テストには架空のデータを使う。
- **梁山泊は「グループホーム」と呼ばず、「住まい」と書く。** 一般の賃貸住居です。既存の FAQ にある「グループホームではありません」という説明文は、齊藤さんの確認なしに一括置換しない。
- **「リーダー」という言葉は使わない。**
- 公開している問い合わせ方法は、電話と問合せフォームのみ。公式LINEは公開しない。
- 迷ったら書かない。

## 3. 作業のルールとデザイン方針

1. **迷ったら作業前に齊藤さんへ短く確認する。** 何を変えるかを短く伝え、「いいよ」「あ」「OK」をもらってから始める。
2. **デザイン**：「無難は嫌、少しひねりたい」。見出しや写真の見せ方に少し工夫を入れつつ、既存のトーンは崩さない。基本は白地に緑（`--hi: #2e7d32`、`assets/site.css`）で、余白が広く読みやすい。事業ごとに専用のデザインがある（レオは絵本風、茶夢と金斗雲は喫茶のメニュー風、ストレスチェック実施者養成研修は黄色と赤など）。
3. 利用者や家族、企業の方が読むサイトなので、文章はやわらかく分かりやすく保つ。PC とスマホの両方で表示を確認する。見た目を大きく変えるときは、PC用・スマホ用の画面見本を見せて選んでもらう。
4. 料金、空き状況、日時、支援内容などの事実を推測で書き換えない。
5. ページやデータを齊藤さんの承認なしに削除しない。休止中・工事中のページを勝手に公開しない。

## 4. どこを直すか

**多くの HTML はビルドのたびに上書きされる生成物です。直接直しても、次のビルドで消えます。** 下の表の元データを直してください。

### 原稿とスクリプト（元データ）

| ファイル | 役割 |
|---|---|
| `content/<名前>.md` | 事業ページの本文原稿。`/kintoun/` → `content/kintoun.md`、`/leo/parent-training/` → `content/leo-parent-training.md` のように、URL の `/` を `-` に置き換えた名前 |
| `_src/build.py` | ビルド本体。ページの型、初期値、検索用タイトル（`SEO`）、共通ヘッダー・フッター（`header` / `footer`）、原稿のないページ |
| `_src/content_io.py` | Markdown を読み取る処理。Google ドキュメントから書き出した原稿にも対応 |
| `_src/enhance.py` | ビルドの最後に、FAQや追加ブロックを各ページへ差し込む。梁山泊ページの装飾（`style_ryozanpaku`） |
| `_src/leo_llmo.py` | レオの基本情報、レオの FAQ（`/leo/faq/`）、検索エンジン向けの構造化データ（JSON-LD） |
| `_src/agent_consulting/` | AIエージェントコンサルの本文（`main.html`）と専用 CSS（`page.css`）。画像は `img/dojo/` |
| `assets/` | 共通 CSS（`site.css`）、事業別 CSS（`leo.css`、`chamu.css`、`kintoun.css`、`ryozanpaku.css`、相談ボタン用 `cta-inline.css`）、共通 JavaScript（`site.js`）。直接編集できる |
| `img/` | 画像・動画・PDF。直接置ける |

- `content/*.md` は、先頭の `audience`（`self` / `family` / `parents` / `partners`）と、`## 見出し`、`## リード文`、`## 本文`、`## 進め方`、`## 対象・費用・場所`、`## よくある質問` など、読む欄が決まっています。**大見出しの名前は変えず**、既存の形式に合わせて書いてください。新しく作った欄は無視されることがあります。
- 原稿ファイルを `content/` に追加しただけでは、新しいページはできません。新しいページは `_src/build.py` の `PAGES` などにも登録が必要です。
- `content/top.md` は、共通ナビ・フッター（「共通ナビ・フッター（全ページ共通）」）と、`_src/build.py` の事業一覧（`SVCS`）に影響します。トップページ本体の `index.html` には反映されません。

### ページごとの地図

| 公開ページ | 内容 | 直す場所 |
|---|---|---|
| `index.html` | トップページ | **手置きHTML。`index.html` を直接直す** |
| `leo/index.html` | レオ（児童発達支援・放課後等デイサービス） | **手置きHTML。`leo/index.html` を直接直す**（自動挿入部分を除く） |
| `leo/assessment/` | レオの発達検査 | **手置きHTML。`leo/assessment/index.html` を直接直す** |
| `leo/parent-training/` | レオのペアレントトレーニング | `content/leo-parent-training.md`、料金などの追加欄は `_src/enhance.py` の `eval_detail` |
| `leo/faq/` | レオのよくある質問 | `_src/leo_llmo.py` の `FAQ` |
| `kintoun/` | 金斗雲（居宅介護） | `content/kintoun.md`、レイアウトは `_src/build.py` の `kintoun_page`、FAQ・訪問地域は `_src/enhance.py` |
| `chamu/` | 茶夢（生活介護） | **手置きHTML。`chamu/index.html` を直接直す**（自動挿入部分を除く） |
| `ryozanpaku/` | 梁山泊（住まい） | `content/ryozanpaku.md`、レイアウトは `_src/enhance.py` の `style_ryozanpaku` と `assets/ryozanpaku.css`、FAQ は `_src/enhance.py` |
| `rydeen/`、`suishodama/` | RYDEEN、水晶玉。どちらも休止中 | **手置きHTML。各 `index.html` を直接直す**。再開は齊藤さんの指示が必要。旧原稿は `archive/paused-20261108/` |
| `shichirin/` | しちりんの会 | `content/shichirin.md` |
| `kokyu/` | オンライン呼吸法教室 | `content/kokyu.md`、レイアウトは `_src/build.py` の `kokyu_page` |
| `business/` | 企業・支援機関向け | `business/stress-check-training/`（ストレスチェック実施者養成研修）は `content/business-stress-check-training.md` と `sct_page`。`business/agent-consulting/` は `_src/agent_consulting/`。それ以外は工事中（`under_construction`）で、原稿を直しても表示されない |
| `news/` | お知らせ | `_src/build.py` の `NEWS` |
| `about/`、`access/`、`access/nagoya/`、`faq/`、`guide/jukyushasho/`、`privacy/`、`sitemap/`、`404.html` | 法人情報、アクセス、FAQ、受給者証ガイド、プライバシーポリシー、サイトマップ、404 | `_src/build.py` の各関数・データ（`about`、`access`、`nagoya`、`FAQ` / `FAQ_CATS`、`guide`、`priv`、`smap`） |
| `contact/` | 問合せフォーム | **手置きHTML。`contact/index.html` を直接直す**（8章の注意を守る） |
| `企業様/`、`保護者様/`、`当事者様/`、`福祉-教育-医療関係者様/` など | 旧URLから現在のページへの転送ページ | `_src/build.py` の `RED`。古いリンクが残っているので削除しない |
| `archive/`、`design-gallery/` | 休止前の控え、過去のデザイン案 | 現行サイトではないので、基本的に触らない |

### 手置きHTMLの中にある自動挿入部分

手置きHTMLでも、次の部分はビルドのたびに追加・置換されます。**この中を直接直さず、元のスクリプトを直してください。**

- `<!--enh:ID-->` から `<!--/enh:ID-->` まで：`_src/enhance.py`（FAQ、茶夢の1日、レオの評価と基本情報など）。
- レオの `#leo-extra-css`、`#leo-consult`、`#leo-days`、`#leo-soudan`：`_src/build.py` の `patch_preserved_leo`。レオの JSON-LD は `_src/leo_llmo.py`。
- ビルドの最後に、手置きHTMLを含む各ページで、アクセス解析の設定と canonical / og:url が揃えられます。
- 手置きHTMLはファイルが存在することで残る仕組みなので、**削除しない**でください。トップの作り直しに使う `REBUILD_TOP` や、原稿を書き出す `DUMP` は、齊藤さんの指示がない限り使わないでください。

### 検索エンジン・AI向けファイル

`sitemap.xml`、`llms.txt`、`robots.txt` はすべて `_src/build.py` の末尾で毎回作り直されます。直接直さず、そこを直してください。

- `sitemap.xml`：`SVCS` と `INFO` から作った `ALL` をもとに生成。休止中と工事中のページは除外（`indexable`）。更新日を入れるときは `LASTMOD`。
- `llms.txt`：AI向けのサイト概要。`AUD`・`SVCS` と、同じ場所に書かれた補足文から生成。
- `robots.txt`：`/archive/` と `/design-gallery/` を除外。休止ページは noindex を読ませるため除外していません。
- AIエージェント向けの事業所情報：ビルドの最後に `_src/agent_data.py` が、トップと各事業所ページの JSON-LD、`llms.txt` の「事業所ごとの比較情報」、`robots.txt` の AI クローラー許可を追加します。事業所の情報を変えたら、このファイルも直してください。
- 事業の名前・料金・休止状況を変えるときは、本文だけでなく、関連する原稿、手置きHTML、FAQ、`SEO`、`llms.txt` の元データにも同じ情報がないか検索してください。

## 5. ローカルでの確認

リポジトリの一番上のフォルダで実行します。

```bash
OUT=. CONTENT=content python3 _src/build.py
git status --short
git diff
python3 -m http.server 8000
```

- **`OUT=.` と `CONTENT=content` を必ず付けてください。** 付けないと、別の場所へ出力されたり、`content/` を読まずに作られたりします。
- Windows の PowerShell では、先に `$env:OUT="."; $env:CONTENT="content"` を実行してから `python3 _src/build.py` を実行します。
- `http://localhost:8000/` を開いて確認します。ビルド時に出る `placeholders` や `DUP` の表示は以前からあるものもあるので、新しく増えていないかを見てください。
- CSS を変えたら、読み込み元の `?v=...` を新しい値にします。生成ページは `_src/build.py`（梁山泊は `_src/enhance.py` の `style_ryozanpaku`）、手置きHTMLはそのHTML自身に書かれています。
- 問い合わせフォームや計測を変えたときは、次のテストも実行します（本番には送信されません）。

```bash
node --test _src/contact_intake/*.test.mjs _src/consult_events.test.mjs
```

## 6. 自動ビルドと公開の仕組み

- `main` への push に `content/` または `_src/` の変更が含まれると、`.github/workflows/build.yml`（**build-site**）が動きます。GitHub 上の手動実行 `workflow_dispatch` と、`repository_dispatch` の `docs-updated` でも動きます。
- このワークフローは `OUT=. CONTENT=content python3 _src/build.py` を実行し、差分があれば生成物を `site: rebuild from docs` というコミットで `main` に自動 push します。差分がなければコミットしません。
- 手置きHTML、`assets/`、`img/`、`supabase/` だけを変えた場合、**build-site は動きません**。ただし GitHub Pages は `main` の変更を公開します。
- **自動コミットとぶつからないよう、次の作業の前と push の前に必ず `git pull --rebase` してください。** 自動ビルド中に続けて push すると、どちらかの push が拒否されることがあります。build-site が終わるのを待ってから次を進めると安全です。

## 7. 反映手順

PR は作りません。**`main` ブランチへ直接コミット＆プッシュ**します。

1. 作業を始める前に `git pull --rebase` で最新にします。
2. 修正とローカル確認が終わったら、`git pull --rebase` → commit → `git push origin main` の順で反映します。
   - `git add <自分で変えた元データ>` のように、**自分が変えたファイルだけ**を指定します。ローカルでビルドした生成物も、差分を確認したうえで一緒にコミットしてかまいません。
   - コミットの前に `git diff --cached` で、個人情報や秘密がないか確認します。
   - 未コミットの変更があって pull できない場合は、先に自分の変更だけをコミットし、`git pull --rebase` → `git push origin main` とします。
3. `git stash` は使いません。無関係なファイルを追加・削除・上書きしません。`git push --force` もしません。競合（コンフリクト）が起きたら、無理に解決せず齊藤さんに確認します。
4. push の後、**通常1〜2分**で https://psr-seishinkai.org/ に反映されます。見えなければ再読み込みし、自動ビルドが作ったコミットも取り込んでください。
5. ワークフローの確認：
   - GitHub：https://github.com/rsaito-png/seishinkai-preview/actions で **build-site** と **pages-build-deployment** を見ます。
   - コマンド：`gh run list --repo rsaito-png/seishinkai-preview --limit 10`。失敗したときは `gh run view <実行ID> --repo rsaito-png/seishinkai-preview --log-failed` で原因を見ます。
   - 連続した公開では、先の pages-build-deployment がキャンセルされることがあります。最新のコミットの公開が成功していれば問題ありません。
   - ビルドに失敗しても、push した内容自体は公開されることがあります。失敗したら原因を直してください。

## 8. お問い合わせフォームと Supabase

- 流れ：`contact/index.html` のフォーム → `assets/contact-config.js`（受付のオン・オフと送信先）と `assets/contact-intake.mjs` → Supabase Edge Function `supabase/functions/site-contact-intake/` → DB の `site_contact.inquiries` → 職員ポータルで齊藤さんが確認。
- このフォームからは**通知メールも自動返信も送られません**。営業目的の内容は削除せず、別の区分（sales）に保存されます。
- `assets/contact-intake.mjs` は、ブラウザから `supabase/functions/site-contact-intake/shared.mjs` を読み込みます。**この `shared.mjs` を削除・移動するとフォームが動かなくなります。**
- 齊藤さんの指示なしに、送信先、受付スイッチ（`assets/contact-config.js`、`deploy_switch.mjs`）、入力項目の名前、スパム対策、送信回数の制限、閲覧権限（RLS）を変えないでください。`site_contact` スキーマを Data API に公開しないでください。
- このリポジトリの `supabase/config.toml` で、ポータル側の設定を上書きしないでください。
- アクセス解析（GA4）では、フォーム送信の成果として、サーバーが保存に成功した後の `contact_inquiry_accepted` だけを数えます。
- 確認のために本番のフォームへテスト送信しないでください。問い合わせ内容をログに出さないでください。
- **データベース（Supabase）の変更が必要なときは、自分で実行しないでください。** SQL を書いて齊藤さんに渡してください。個人情報を読める範囲を広げる SQL にしないでください。Edge Function は GitHub への push だけでは Supabase に反映されません。自分でデプロイせず、変更内容を齊藤さんに伝えてください。

## 9. コミュニケーション

- 齊藤さんには**シンプルな日本語**で、**短く、結論から**答えます。
- 専門用語はできるだけ使わず、使うときは一言で説明します。
- 何を変えたか、公開URL、確認してほしいことを短くまとめます。
