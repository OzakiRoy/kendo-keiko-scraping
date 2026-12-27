# アーキテクチャ

## 本番の配信と定時公開

```text
Route 53
  ↓
CloudFront + WAF
  ↓
S3（静的サイト）

EventBridge Scheduler（毎日05:00 JST）
  ↓
KendoKeikoScraperWorkflow（Step Functions Standard）
  ├─ KendoKeikoListSources
  ├─ KendoKeikoScraperWorker × 有効な取得元
  └─ KendoKeikoPublisher
       ↓
     S3 events.json / 5一覧ページ / sitemap / 公開アセット
```

Workflowは取得元ごとに処理し、一部の取得失敗があっても成功した取得結果と既存データを使ってPublisherを実行します。全取得元が失敗した場合は公開を行いません。

`KendoKeikoScraperDaily`は旧式の直接実行経路です。通常運用では無効化し、Rollback用にLambdaとScheduler設定を保持します。Workflowと同時に有効化すると、異なるテンプレートやデータでS3を上書きするため、同時利用しません。

## データの流れ

```text
公式サイト
  ↓ スクレイパー
DynamoDB（自動取得イベント）
                          ┐
data/manual_events.json ──┴→ Publisher（統合・静的生成）→ S3 → CloudFront
```

手動イベントはDynamoDBへ複製せず、Git管理JSONをPublisherが読み込みます。

## Lambdaパッケージ

`ListSources`、`ScraperWorker`、`Publisher`は、共通のアプリケーションパッケージをそれぞれのHandlerで実行します。取得対象や共通テンプレートを変更した場合は、3つのWorkflow Lambdaを同じmainから更新し、定時実行前に取得対象・公開ページ・S3原本を確認します。
