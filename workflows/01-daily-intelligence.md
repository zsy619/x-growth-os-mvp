# Workflow 01 — Daily Intelligence
Trigger: 每日 08:00 Europe/Dublin
1. Manager 创建 task_id。
2. Intelligence Analyst 收集过去 24 小时 AI Agent、AI Coding、开源项目、AI 视频和独立开发动态。
3. 每条必须保留来源 URL 与采集时间。
4. 去重、评分，输出 Top 10。
5. Technical Researcher 对 Top 5 核验。
6. 写入数据库 `sources`、`research_items`。
7. 输出 `workspace/reports/YYYY-MM-DD-intelligence.md`。
Done when: Top 10 有来源；Top 5 完成核验或明确标记阻塞。
