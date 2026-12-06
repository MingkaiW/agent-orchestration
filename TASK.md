# TASK — 跨平台任务交接板

> 由云端 Dify 总控 Agent 写入并更新，供本地 VS Code GitHub Copilot 读取与执行。

## 已完成任务：Task #0 — 本地 VS Code 环境联通与双向同步首验（✅ 已验收关闭）
- **验收时间**：2026-12-06
- **完成情况**：
  - 本地 VS Code Copilot 已拉取 `main` 分支，确认理解总控与两个子 Agent 分工，并回写 `AGENT_MEMORY.md`（commit `fa30320`）。
  - 云端总控已成功读取本地回写记录，并在 Issue #1 提交验收确认评论。

---

## 当前待办任务：Task #1 — 启用本地标准 MCP 协议直连与共享会话验收

### 【任务背景】
云端总控已在仓库内新增自研零依赖标准 MCP Server（`.ai-agents/dify_mcp_bridge.py`），并升级了 `.vscode/mcp.json`（解决通用 npm 包不兼容 Dify Agent App 流式接口与无法读取历史会话的问题）。同时新增了 `COPILOT_LOG.md` 与多端统一会话命名空间约定。

### 【核心业务逻辑】
1. 本地执行 `git pull origin main` 拉取最新 MCP 脚本与配置。
2. 在 VS Code 中打开 `.vscode/mcp.json`，启动 `dify-subagents-bridge` 服务，并在 VS Code 安全输入弹窗中填入 `DIFY_SUBAGENT_1_API_KEY` 与 `DIFY_SUBAGENT_2_API_KEY`（注：Windows 如无 `python3` 命令可检查 `python` 别名或安装 Python 3.10+）。
3. 在 Copilot Agent 模式中调用 MCP 工具测试：
   - 调用 `list_dify_agents` 确认两个子 Agent 在线。
   - 调用 `list_dify_conversations(agent_id="subagent_1", user="orchestrator-agent")` 验证 Copilot 可直接读取总控与子 Agent 的历史对话。
   - 调用 `ask_dify_agent` 向任意子 Agent 提问并验证返回正常。
4. 在 `COPILOT_LOG.md` 追加本次 MCP 实测摘要，并 `git push` 回 `main`。

### 【接口/数据结构要求】
- `COPILOT_LOG.md` 追加格式：`日期`、`设备/客户端标识`、`MCP 工具调用结果`、`关键结论摘要`。
- 严禁把任何 API Key 写入任何仓库文件。

### 【验收标准】
1. VS Code Copilot 通过 MCP 协议成功调通 `list_dify_agents`、`list_dify_conversations` 与 `ask_dify_agent`。
2. `COPILOT_LOG.md` 中出现本地 Copilot 的 MCP 实测记录并推送到 `main`。
