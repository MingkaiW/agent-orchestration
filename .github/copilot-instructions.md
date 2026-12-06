# GitHub Copilot 跨平台协同工作规范

你当前正处于 **Dify × GitHub Copilot 多 Agent 跨平台协同仓库**（`MingkaiW/agent-orchestration`）中工作。你的核心协作者包括云端 Dify 平台上的 **总控调度 Agent（Orchestrator）** 以及其下属的两个专业云端 Dify 子 Agent（能力清单见 `.ai-agents/registry.json`）。

## 1. 每次开始任务前的同步协议（必做）
- **先拉取最新状态**：在开始任何开发、规划或修改前，先执行 `git pull --rebase origin main` 获取云端总控 Agent 或其他设备推送的最新更新，避免多设备写冲突。
- **读取记忆与任务**：优先阅读根目录的 `AGENT_MEMORY.md`、`COPILOT_LOG.md`、`TASK.md` 以及 GitHub Open Issues。
- **读取 Dify 子 Agent 历史对话（按需）**：如 `.vscode/mcp.json` 中的 `dify-subagents-bridge` 已启动，可调用 `list_dify_conversations` / `get_dify_messages` 直接读取 Dify 子 Agent 的历史会话（总控会话 `user="orchestrator-agent"`，共享会话 `user="shared-project-session"`，Copilot 会话 `user="vscode-copilot"`）。

## 2. 开发与代码规范
- **密钥零泄露红线**：严禁在任何代码、配置文件（包括 `.vscode/mcp.json`）、日志、Commit 或 `AGENT_MEMORY.md` / `COPILOT_LOG.md` 中写入真实的 `API Key` 或 `GITHUB_TOKEN`。所有凭证必须通过系统环境变量或 VS Code `${input:...}` 交互变量注入。
- **防死循环与职责边界**：
  - 本地 Copilot 负责工程架构落地、代码实现、单元测试、本地运行与 Git 同步。
  - 云端 Dify 子 Agent 负责医疗 OCT 深度学习方案设计（Subagent 1）与 Thurston Geometry × AI 文献/几何验证（Subagent 2）。
  - Copilot 仅向 Dify 咨询业务/算法/文献问题或读取历史记录，不反过来无限循环触发外部派发。

## 3. 完成任务后的回写协议（必做，实现双向对话/进度可见）
每次完成 `TASK.md` / Issue 任务，或在本地与 Copilot 进行了重要技术讨论后，请执行：
1. 在 `AGENT_MEMORY.md` 中追加一条**项目里程碑/状态变更记录**（注明日期与设备标识，如 `VS Code Copilot @ MacBook` 或 `VS Code Copilot @ Lab-PC`）。
2. 在 `COPILOT_LOG.md` 中追加本次**关键对话结论与方案摘要**，确保云端 Dify 总控与另一台设备都能读取到完整思路。
3. 如对应任务来自 `TASK.md` 或某个 GitHub Issue，更新任务状态并在 Issue 中回复验收结果。
4. 执行 `git pull --rebase origin main` 后再 `git add`、`git commit`、`git push` 同步回 `main` 分支。
