# X Growth OS v0.1.0 — 7-Day MVP

基于 Grok Bot 原生专家团队的 X 账号增长运营工作台。

## MVP 目标
- 收集和整理 AI / Agent / 开源项目情报
- 对候选内容进行来源核验和价值分析
- 生成中文、英文推文及长推草稿
- 管理人工审核、发布记录和增长数据
- 生成每日运营报告

## 安全边界
本项目默认采用 Human-in-the-loop：
- Agent 可以研究、起草、评分、整理和生成建议。
- 发布、回复、点赞、关注、私信由账号所有者人工决定。
- 不使用浏览器脚本模拟 X 网站操作，不做批量关注/取关/点赞/回复。
- 如未来接入 X API，必须先核对当前开发者条款、权限、速率限制和自动化规则。
- 所有内容保留原始来源 URL；未经核实的事实不得写成确定性结论。

## 技术结构
- Agent：Grok Bot 原生专家配置（本仓库提供角色定义、任务契约和 Skills）
- 数据库：PostgreSQL 15+
- API：FastAPI + psycopg 连接池
- 编排：Grok Bot 任务调度；可选 cron 触发任务
- 内容审核：Markdown 文件 + 数据库状态
- 数据输入：手动导入、允许使用的官方 API / RSS / GitHub API；X 内容可先由用户提供链接或导出数据

## 快速开始
1. 复制 `.env.example` 为 `.env` 并填写数据库连接。密码只放在 `.env`，不要写入源码。
2. 启动 PostgreSQL，并确认现有库可连接。不要删除或重建已有数据卷。
3. 创建虚拟环境并安装依赖：
   ```bash
   python3.13 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```
4. 初始化或补齐 schema（已有表不会被删除）：
   ```bash
   .venv/bin/python scripts/init_db.py
   ```
5. 如只需执行增量迁移：
   ```bash
   .venv/bin/python scripts/migrate.py
   ```
6. 启动 API：
   ```bash
   .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
7. 运行自动化测试：
   ```bash
   .venv/bin/pytest -q
   ```
8. 将 `grokbot/` 下的专家定义和 `skills/` 下的 Skill 内容导入/配置到你的 Grok Bot 专家系统。
9. 将 `workflows/` 下工作流提示词配置给 Growth Manager。
10. 每天按 `scheduler/schedule.md` 触发任务。
11. 审核 `workspace/approval/` 中的草稿后，人工发布到 X。

接口说明见 `docs/API.md`。

## 目录说明
- `app/`: FastAPI 应用、数据库连接池和业务读写
- `grokbot/`: 总控和六位专家的角色配置、任务契约
- `skills/`: 8 个可复用技能
- `workflows/`: 4 条标准工作流
- `database/`: PostgreSQL schema、迁移 SQL 和示例查询
- `scheduler/`: 定时任务说明与 cron 示例
- `templates/`: 推文、长推、日报模板
- `scripts/`: 初始化、迁移与报告辅助脚本
- `tests/`: 数据库与 API 自动化测试
- `workspace/`: 本地工作区
- `docs/`: API 文档

## 建议的状态流
DISCOVERED -> RESEARCHED -> DRAFTED -> REVIEW_REQUIRED -> APPROVED -> PUBLISHED -> ANALYZED

失败状态：REJECTED、NEEDS_REVISION、BLOCKED。

内容审批接口使用：
DRAFTED -> REVIEW_REQUIRED -> APPROVED -> PUBLISHED
