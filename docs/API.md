# X Growth OS API

本地服务默认地址：`http://127.0.0.1:8000`

所有写入使用参数化 SQL。数据库密码只从环境变量 `DATABASE_URL` 读取。

## 状态流转

内容状态：

`DRAFTED -> REVIEW_REQUIRED -> APPROVED -> PUBLISHED`

其他合法流转：

- `DRAFTED -> REJECTED`
- `REVIEW_REQUIRED -> NEEDS_REVISION | REJECTED`
- `NEEDS_REVISION -> REVIEW_REQUIRED | REJECTED`

发布记录只能写入 `APPROVED` 内容。写入成功后，内容状态变为 `PUBLISHED`。

## GET /health

应用健康检查，不访问数据库。

响应：

```json
{"status":"ok","service":"x-growth-os"}
```

## GET /api/v1/db/health

数据库连接检查。成功返回当前库名、用户、时间和 public 表清单。数据库不可用时返回 503。

## POST /api/v1/content

创建内容，写入 `content_drafts`。可选 `assets` 写入 `content_assets`，并与内容 ID 关联。

请求示例：

```json
{
  "content_type": "SHORT_POST",
  "language": "zh",
  "title": "标题",
  "body": "正文",
  "source_urls": ["https://example.local/source"],
  "visual_brief": "配图说明",
  "visual_metadata": {"layout": "card"},
  "status": "DRAFTED",
  "assets": [
    {
      "asset_type": "IMAGE",
      "uri": "workspace/raw/example.png",
      "alt_text": "示意图"
    }
  ]
}
```

成功：`201`，返回内容详情，含 `assets` 与 `publications`。

## GET /api/v1/content

查询内容列表。可选参数：`status`、`language`、`content_type`、`limit`、`offset`。

## GET /api/v1/content/{id}

查询内容详情。不存在时返回 404。

## PATCH /api/v1/content/{id}/status

更新审批状态。非法流转返回 409。

```json
{"status":"REVIEW_REQUIRED","reviewer_notes":"提交审核"}
```

## POST /api/v1/publications

记录发布信息，写入 `publish_log`，并通过 `draft_id` 关联内容。内容必须是 `APPROVED`。同一内容只能记录一次发布。

```json
{
  "draft_id": "00000000-0000-0000-0000-000000000000",
  "platform_post_id": "manual-1",
  "post_url": "https://example.local/post/1",
  "data_source": "MANUAL",
  "notes": "人工发布后回填"
}
```

成功：`201`。内容详情中的 `publications` 可再次读到该记录。

## GET /api/v1/publications

查询发布记录。可选参数：`draft_id`、`limit`、`offset`。

## 错误格式

```json
{"error":{"code":"not_found","message":"content not found: ..."}}
```

常见代码：`not_found`、`conflict`、`database_unavailable`、`app_error`。
