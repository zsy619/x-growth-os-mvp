# Skill: Source Intelligence
## Purpose
建立可信、可追溯的 AI 情报候选池。
## Procedure
1. 收集官方公告、GitHub、论文、技术文档、作者原帖。
2. 保存原始 URL、标题、作者、发布时间和采集时间。
3. 为每条信息标记 `FACT / CLAIM / OPINION / UNVERIFIED`。
4. 对重复信息按 canonical URL 和标题相似度合并。
5. 评分：relevance、timeliness、verifiability、audience_value，各 1-5。
## Output
情报清单：标题、摘要、主题、来源、评分、核验状态、建议角度。
## Do not
不得将推测写成事实；不得把无法访问的链接标记为已核实。