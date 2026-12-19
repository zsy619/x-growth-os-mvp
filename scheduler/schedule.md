# Scheduler — Europe/Dublin

建议在 Grok Bot 内创建四个重复任务。若 Grok Bot 不支持原生定时，则用本地 cron 触发“任务提示词”，不要用 cron 模拟 X 网页点击。

| 时间 | Job ID | Workflow | 输出 |
|---|---|---|---|
| 08:00 | xgos-intel-daily | workflows/01-daily-intelligence.md | 情报日报 |
| 10:00 | xgos-content-daily | workflows/02-content-production.md | 待审核草稿 |
| 16:00 | xgos-community-daily | workflows/03-community-engagement.md | 回复建议 |
| 22:00 | xgos-growth-daily | workflows/04-daily-review.md | 增长日报 |

## Cron 示例（只触发本地任务/通知）
```cron
CRON_TZ=Europe/Dublin
0 8 * * *  cd /opt/x-growth-os-mvp && ./scripts/run-job.sh intelligence
0 10 * * * cd /opt/x-growth-os-mvp && ./scripts/run-job.sh content
0 16 * * * cd /opt/x-growth-os-mvp && ./scripts/run-job.sh community
0 22 * * * cd /opt/x-growth-os-mvp && ./scripts/run-job.sh review
```
`run-job.sh` 需要由部署者接入 Grok Bot 可用的任务触发接口；本仓库不假定存在未公开 API。
