# TASK — 跨平台任务交接板

> 由云端 Dify 总控 Agent 写入并更新，供本地 VS Code GitHub Copilot 读取与执行。

## 当前待办任务：Task #0 — 本地 VS Code 环境联通与双向同步首验

### 【任务背景】
云端 Dify 总控 Agent 已完成两个云端 Dify 子 Agent 与 GitHub 仓库的连通验证，并初始化了本协作仓库。现在需要本地 VS Code 中的 GitHub Copilot 拉取本仓库，验证本地端读取配置与回写记忆的双向通路。

### 【核心业务逻辑】
1. 本地拉取 `MingkaiW/agent-orchestration` 仓库的 `main` 分支。
2. 检查 `.github/copilot-instructions.md`、`AGENT_MEMORY.md`、`.ai-agents/registry.json` 与 `.vscode/mcp.json`。
3. （可选）如需要在本地直接通过 MCP 调用云端 Dify Agent，按 `.vscode/mcp.json` 提示在 VS Code 启动 MCP 时填入对应的 Dify API Key（勿明文写入文件）。

### 【接口/数据结构要求】
- 所有记忆更新统一追加至 `AGENT_MEMORY.md` 末尾，格式包含：`日期`、`执行端（如 VS Code Copilot）`、`完成事项`、`验证状态`。
- 严禁提交包含任何 `app-...` 或 `ghp_...` 密钥的文件。

### 【验收标准】
1. 本地 VS Code Copilot 能正确复述 `.ai-agents/registry.json` 中三个 Dify Agent 的定位分工。
2. 本地 Copilot 在 `AGENT_MEMORY.md` 追加一条“本地端首次握手成功”的记录并推送至 `main` 分支（或在关联的初始化 Issue 下回复确认）。
