# 实际测试结果

测试时间：2026-12-18 21:25 PST  
环境：本地 PostgreSQL `xgrowth`，API `http://127.0.0.1:8000`

## 开发前检查

- 现有业务表已存在，未删除、重建或覆盖数据库。
- `scripts/migrate.py`：`No pending migrations.`
- `scripts/init_db.py`：检测到已有 schema，基表保持不变。

## 自动化测试

```text
.venv/bin/pytest -q
......                                                                   [100%]
6 passed, 1 warning in 10.19s
```

覆盖：

1. 数据库连接测试
2. 内容新增测试
3. 内容查询测试
4. 内容状态更新测试
5. 发布记录写入测试
6. 数据库异常测试

写入后均重新读取验证。

## 实际 API 验收

| 接口 | 结果 |
|---|---|
| GET /health | 200 `{"status":"ok","service":"x-growth-os"}` |
| GET /api/v1/db/health | 200，库名 `xgrowth`，用户 `xgrowth` |
| POST /api/v1/content | 201，写入草稿和图片元数据 |
| GET /api/v1/content | 200，能列出刚写入的内容 |
| GET /api/v1/content/{id} | 200，读回 title/status/assets |
| PATCH /api/v1/content/{id}/status | 非法流转 409；`DRAFTED -> REVIEW_REQUIRED -> APPROVED` 成功 |
| POST /api/v1/publications | 未批准时 409；批准后 201 |
| GET /api/v1/publications | 200，按 `draft_id` 读回发布记录 |

发布后再次读取内容详情：状态为 `PUBLISHED`，`publications=1`，`assets=1`。  
验收数据已清理，业务表回到 0 行。
