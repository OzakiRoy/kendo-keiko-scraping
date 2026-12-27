# EventBridge Scheduler 運用

## 現行設定

本番の定時実行は、毎日05:00 JSTの次のSchedulerです。

| Scheduler | 状態 | 実行先 |
| --- | --- | --- |
| `KendoKeikoScraperWorkflowDaily` | ENABLED | `KendoKeikoScraperWorkflow` |
| `KendoKeikoScraperDaily` | DISABLED | `KendoKeikoScraper`（Rollback用） |

現行経路は次のとおりです。

```text
EventBridge Scheduler
  ↓
Step Functions: KendoKeikoScraperWorkflow
  ├─ KendoKeikoListSources
  ├─ KendoKeikoScraperWorker × 有効な取得元
  └─ KendoKeikoPublisher
```

`KendoKeikoScraperDaily`は旧式の一体型Lambdaです。スクレイピングとS3公開を同時に行うため、Workflowと同時に有効化してはいけません。停止・削除ではなく、Rollback用に設定とLambdaを保持します。

## 確認コマンド

```bash
aws scheduler get-schedule \
  --name KendoKeikoScraperWorkflowDaily \
  --region ap-northeast-1

aws scheduler get-schedule \
  --name KendoKeikoScraperDaily \
  --region ap-northeast-1
```

確認項目は、Workflow側が `ENABLED`、Legacy側が `DISABLED`、Timezoneが `Asia/Tokyo`、Cronが `cron(0 5 * * ? *)` であることです。

## 実行後の確認

1. Step Functions実行が `SUCCEEDED` である
2. `source_count`、成功・警告・失敗件数を確認する
3. Publisherの公開フラグを確認する
4. S3の `events.json`、5一覧ページ、`sitemap.xml` の更新時刻を確認する
5. CloudFront経由でトップ・カテゴリ・地域ページを確認する

Lambdaや取得対象を更新するときは、[`docs/step-functions-scraper.md`](step-functions-scraper.md) と公開runbookを確認し、定時実行経路を二重化しないでください。
