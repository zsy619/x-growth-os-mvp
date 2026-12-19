# 本地部署（macOS / Linux）

## 1. 解压并进入目录
```bash
unzip x-growth-os-mvp-v0.1.0.zip
cd x-growth-os-mvp
```

## 2. 配置环境变量
```bash
cp .env.example .env
```
编辑 `.env`，将 DATABASE_URL 的密码与本地 PostgreSQL 密码一致。建议使用强密码。不要把真实密码写进源码或提交到仓库。
```env
DATABASE_URL=postgresql://xgrowth:请替换为随机强密码@localhost:5432/xgrowth
TIMEZONE=Europe/Dublin
API_HOST=127.0.0.1
API_PORT=8000
```

如果本机 `5432` 已被现有 PostgreSQL 占用，直接复用该实例中的 `xgrowth` 库即可，不要为了换端口而删除现有数据。

## 3. 启动 PostgreSQL
如果还没有可用的本地 PostgreSQL，再使用本仓库的 Docker 服务：
```bash
docker compose up -d postgres
docker compose ps
```
首次启动时，容器会自动执行 `database/schema.sql`。
如果数据库卷此前已初始化，修改 schema 不会自动重跑。此时不要删库，改为执行增量迁移：
```bash
.venv/bin/python scripts/migrate.py
```

## 4. 安装 Python 依赖并初始化
```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/init_db.py
```
`init_db.py` 会读取 `.env`。如果业务表已存在，它不会重建或覆盖现有表，只会补跑未执行的迁移。

## 5. 验证数据库
```bash
.venv/bin/python -c "from app.config import get_settings; from app.db import init_pool, check_database, close_pool; init_pool(get_settings()); print(check_database()); close_pool()"
```

## 6. 启动 API
```bash
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```
健康检查：
```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/v1/db/health
```
接口文档：`docs/API.md`，也可打开 `http://127.0.0.1:8000/docs`。

## 7. 运行自动化测试
```bash
.venv/bin/pytest -q
```

## 8. 配置 Grok Bot 专家团队
阅读 `grokbot/IMPORT-GUIDE.md`：
- 创建 Growth Manager 总控
- 创建六个专家
- 导入 `skills/` 下 8 个 Skill
- 将 `workflows/` 配置为任务模板

注意：Grok Bot 不同客户端/版本的专家导入 schema 可能不同。本仓库不虚构未确认的 API 或 JSON 格式。将 Markdown 角色定义粘贴到对应专家指令/知识文件即可；如你的客户端支持配置文件导入，再按它实际要求转换外层格式。

## 9. 首次手动验收
依次运行：
1. `scheduler/job-prompts.md` 中的 intelligence
2. content
3. community
4. review

检查输出是否落到指定目录，并确保每个候选内容带来源 URL。

## 10. 配置定时
优先使用 Grok Bot 自带的 Scheduled Tasks。若没有定时功能，可用 `scheduler/schedule.md` 中 cron 作为提醒/本地任务触发器。`scripts/run-job.sh` 是安全占位脚本，不会假装调用不存在的 Grok Bot API；需按你实际客户端可用的触发方式接通。

## 11. 关闭服务
```bash
docker compose down
```
保留数据库数据。如需删除数据卷（危险操作）：
```bash
docker compose down -v
```
