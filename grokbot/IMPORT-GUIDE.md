# Grok Bot 导入指南

不同 Grok Bot 客户端/版本的专家配置导入格式可能不同。本项目提供平台无关的 Markdown 角色定义，避免伪造不存在的配置 schema。

1. 创建一个总控 Bot：`Growth Manager`，粘贴 `manager.md`。
2. 创建六个专家 Bot，分别粘贴 `experts/*.md` 对应文件。
3. 将 `skills/` 下技能内容添加为专家可调用的知识/指令文件；若客户端支持 Skill 文件夹，则按目录导入。
4. 在总控 Bot 中配置专家协作关系：Manager -> 六位专家。
5. 将 `workflows/` 与 `scheduler/job-prompts.md` 作为任务模板。
6. 先手动运行每条工作流一次，检查输出后再配置定时。
7. 如果你的 Grok Bot 版本有专用 YAML/JSON schema，请保留角色内容不变，只转换外层格式。

验收：Manager 能分配任务、专家按契约输出、结果能落到 workspace、状态可追踪。
