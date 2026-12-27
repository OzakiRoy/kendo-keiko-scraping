# 剣道稽古ナビ

一般参加できる剣道の稽古会・錬成会・練習試合を、開催日・地域・参加条件・団体から探せる静的Webサービスです。

- 本番：https://kendo-keiko.com/
- リポジトリ：`OzakiRoy/kendo-keiko-scraping`
- 公開ページ：`/`、`/keiko/`、`/renseikai/`、`/area/kanto/`、`/area/tokyo/`

## 本番構成

```text
Route 53
  ↓
CloudFront + WAF
  ↓
S3（静的HTML、events.json、CSS、画像）

EventBridge Scheduler（毎日05:00 JST）
  ↓
Step Functions: KendoKeikoScraperWorkflow
  ├─ ListSources Lambda
  ├─ ScraperWorker Lambda × 有効な取得元
  └─ Publisher Lambda
       ├─ DynamoDBの自動取得イベント
       └─ data/manual_events.jsonの手動イベント
            ↓ 統合・静的生成
          S3へ公開
```

定時実行は `KendoKeikoScraperWorkflowDaily` の1経路です。旧式の
`KendoKeikoScraperDaily` は通常運用では無効化し、Rollback用として保持します。
2つの定時経路を同時に有効化してはいけません。

Publisherは同じ公開payloadから、次をまとめて生成します。

- `events.json`
- `index.html`
- `keiko/index.html`
- `renseikai/index.html`
- `area/kanto/index.html`
- `area/tokyo/index.html`
- `sitemap.xml` と公開アセット

## データと掲載方針

- 自動取得イベントはスクレイパーがDynamoDBへ保存する
- 自動取得しない団体のイベントは `data/manual_events.json` で管理する
- Publisherが自動取得イベントと手動イベントを統合して公開する
- イベントの最終確認は各団体の公式情報を優先する
- 画面には公式情報へのリンクと、参加前に公式情報を確認する案内を表示する

## 運用

### 定時公開

毎日05:00 JSTにWorkflowが取得・保存・公開を行います。取得元ごとの成功・警告・失敗はCloudWatch Logsで確認し、Publisherの成功結果とS3の公開ファイルを確認します。

### 手動イベント

```bash
source .venv/bin/activate
python manage_manual_events.py list
python manage_manual_events.py list-review-due
```

登録・更新・中止・アーカイブ・再確認の手順は [`docs/manual-events.md`](docs/manual-events.md) を参照してください。

### 公開前の検証

```bash
source .venv/bin/activate
python -m unittest discover -s tests -v
git diff --check
```

手動イベントやPublisherの公開手順は [`docs/manual-events-runbook.md`](docs/manual-events-runbook.md)、Workflow Lambdaの構成は [`docs/step-functions-scraper.md`](docs/step-functions-scraper.md) を参照してください。本番公開は、最新main・cleanな作業ツリー・upstream一致を確認してから行います。

## 開発時の参照先

- [カテゴリ一覧とブラウザテスト](docs/category-listings.md)
- [地域ページとカレンダー](docs/regional-calendar.md)
- [CloudFrontカテゴリURL runbook](docs/cloudfront-category-urls.md)
- [手動イベント公開runbook](docs/manual-events-runbook.md)
- [ロードマップ](docs/roadmap.md)

変更時は、既存のイベントデータ、検索条件、公式情報リンク、SEO用の静的ページを維持し、対象外のAWS構成・IAM・スクレイピング仕様を変更しないでください。
