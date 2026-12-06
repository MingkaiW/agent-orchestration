# GitHub Copilot 跨平台协同工作规范

你当前正处于 **Dify × GitHub Copilot 多 Agent 跨平台协同仓库**（`MingkaiW/agent-orchestration`）中工作。你的核心协作者包括云端 Dify 平台上的 **总控调度 Agent（Orchestrator）** 以及其下属的两个专业云端 Dify 子 Agent（能力清单见 `.ai-agents/registry.json`）。

## 1. 每次开始任务前的同步协议（必做）
- **先拉取最新状态**：在开始任何开发、规划或修改前，先执行 `git pull` 获取云端总控 Agent 或其他设备推送的最新更新。
- **读取记忆与任务**：优先阅读根目录的 `AGENT_MEMORY.md`（了解各端最新进展与已验证结论）、`TASK.md`（查看总控 Agent 派发的当前结构化任务）以及 GitHub Open Issues。
- **了解云端子 Agent**：如需参考云端专业能力或业务逻辑，阅读 `.ai-agents/registry.json` 与 `.ai-agents/` 目录下的 DSL/文档（如有）。

## 2. 开发与代码规范
- **密钥零泄露红线**：严禁在任何代码、配置文件（包括 `.vscode/mcp.json`）、日志、Commit 或 `AGENT_MEMORY.md` 中写入真实的 `API Key` 或 `GITHUB_TOKEN`。所有凭证必须通过系统环境变量或 VS Code `${input:...}` 交互变量注入。
- **防死循环与职责边界**：
  - 本地 Copilot 负责工程架构落地、代码实现、单元测试、本地运行与 Git 同步。
  - 云端 Dify 子 Agent 负责医疗 OCT 深度学习方案设计（Subagent 1）与 Thurston Geometry × AI 文献/几何验证（Subagent 2）。
  - Copilot 仅向 Dify 咨询业务/算法/文献问题，不反过来无限循环触发外部派发。

## 3. 完成任务后的回写协议（必做）
每次完成 `TASK.md` 或 Issue 中的开发任务后，请完成以下动作再提交：
1. 在 `AGENT_MEMORY.md` 中追加一条带日期、设备/角色标识、改动摘要与验证结果的记录。
2. 如对应任务来自 `TASK.md` 或某个 GitHub Issue，更新任务状态并在 Issue 中回复验收结果。
3. 执行 `git add`、`git commit` 与 `git push` 将更新同步回 `main` 分支，使云端 Dify 总控 Agent 可立即感知。
