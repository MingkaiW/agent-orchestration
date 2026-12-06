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
1. 本地执行 `python .ai-agents/sync_safe.py pre-work`（或 `git pull origin main`）拉取最新 MCP 脚本与配置。
2. 在 VS Code 中启动 `dify-subagents-bridge` 服务，并在 VS Code 安全输入弹窗中填入 `DIFY_SUBAGENT_1_API_KEY` 与更新后的 `DIFY_SUBAGENT_2_API_KEY`。
3. 在 Copilot Agent 模式中调用 MCP 工具测试：
   - 调用 `list_dify_agents` 确认两个子 Agent（`medical program`、`Thurston Geometry × AI`）在线。
   - 调用 `list_dify_conversations(agent_id="subagent_1", user="orchestrator-agent")` 验证 Copilot 可直接读取总控与子 Agent 的历史对话。
   - 调用 `ask_dify_agent` 向任意子 Agent 提问并验证返回正常。
4. 在 `COPILOT_LOG.md` 追加本次 MCP 实测摘要，并推送回 `main`（可结合下方 Task #2 一并回写）。

### 【接口/数据结构要求】
- `COPILOT_LOG.md` 追加格式：`日期`、`设备/客户端标识`、`MCP 工具调用结果`、`关键结论摘要`。
- 严禁把任何 API Key 写入任何仓库文件。

### 【验收标准】
1. VS Code Copilot 通过 MCP 协议成功调通 `list_dify_agents`、`list_dify_conversations` 与 `ask_dify_agent`。
2. `COPILOT_LOG.md` 中出现本地 Copilot 的 MCP 实测记录并推送到 `main`。

---

## 当前待办任务：Task #2 — 升级 VS Code 用户级全局 MCP（方案 B）并向 Sub-Agent 2 同步 `PINN\test exp` 上下文

### 【任务背景】
云端总控已完成 GitHub 仓库中 `Thurston Geometry × AI`（Sub-Agent 2）的元数据同步（`.ai-agents/registry.json`、`.ai-agents/dify_mcp_bridge.py`、`AGENT_MEMORY.md`、`README.md`），并已新增跨平台安装脚本 `.ai-agents/install_global_vscode_mcp.py`（提交 `9a3f360`）。为确保单独打开 `PINN` 等单项目文件夹（而非打开 `PHD topic\research.code-workspace`）时也能无缝保持跨 Agent 联通，需要由本地 VS Code Copilot 协助完成本机全局配置升级，并测试将本地 `PHD topic\PINN\test exp` 的整体实验与代码概要通过 MCP 传递给 Sub-Agent 2。

### 【核心业务逻辑】
1. **核对并同步最新仓库（对应请求 1）**：
   - 执行 `python .ai-agents/sync_safe.py pre-work`（无 `python` 命令时用 `python3`）拉取最新 `main` 分支，确认 `.ai-agents/registry.json` 与 `.ai-agents/dify_mcp_bridge.py` 已更新为最新的 `Thurston Geometry × AI`。
   - 检查是否仍有遗漏的旧名称 `physics literature review` 字样（如无影响路由的兼容别名，可按需保留或清理）。
2. **在本地升级为 VS Code 用户级全局配置（方案 B，对应请求 2）**：
   - 运行跨平台安装脚本将 `dify-subagents-bridge` 写入 VS Code 用户级全局 `mcp.json` 与全局 Copilot instructions：
     ```bash
     python .ai-agents/install_global_vscode_mcp.py --with-user-instructions
     ```
     *(注：如果系统环境变量已配置 `DIFY_SUBAGENT_1_API_KEY` 与 `DIFY_SUBAGENT_2_API_KEY`，可附加 `--use-env-vars` 免弹窗输入。)*
   - **重点核查 3 个使用细节**：
     1. **避免同名 MCP 冲突重复启动**：检查工作区 `.vscode/mcp.json` 与用户级全局 `mcp.json` 是否同时注册了同名 `dify-subagents-bridge`。若用户确认改用纯全局模式，可在全局验证生效后避免重复启用工作区同名配置（或确认 VS Code 中仅启用一个活跃实例）。
     2. **Python 命令与绝对路径核验**：确认写入用户级 `mcp.json` 的 `command`（当前 Python 解释器可执行路径）和 `args`（`agent-orchestration/.ai-agents/dify_mcp_bridge.py` 绝对路径）在本机可正常运行，Windows/macOS 均可直接执行。
     3. **全局规范与记忆挂载生效**：确认用户级 `prompts/dify-orchestration-global.instructions.md` 已写入，指明共享记忆中枢绝对路径、`sync_safe.py pre-work / post-work` 及 `read_shared_context` 的调用方式。
   - 重载 VS Code 窗口（或重启 MCP Server），在首次弹窗中填入 `DIFY_SUBAGENT_1_API_KEY` 与最新的 `DIFY_SUBAGENT_2_API_KEY`，调用 `list_dify_agents` 与 `read_shared_context` 验证全局 MCP 正常工作。
3. **验证通过后，将 `PHD topic\PINN\test exp` 整体内容通过 MCP 传递给 Sub-Agent 2（对应请求 3）**：
   - **前置条件**：仅在第 2 步全局 MCP 安装并验证 `list_dify_agents` 在线成功后再执行本步。
   - 扫描并阅读本地 `PHD topic\PINN\test exp` 目录下的结构、核心代码文件、实验配置、已有实验结果/指标（若文件较多先提炼结构化摘要，避免超长文本直接刷爆上下文）。
   - 调用 MCP 工具 `ask_dify_agent`：
     - `agent_id`: `"subagent_2"`（即 `Thurston Geometry × AI`）
     - `user`: `"shared-project-session"`（或 `"vscode-copilot"`，并在 `COPILOT_LOG.md` 记录返回的 `conversation_id`，方便云端总控继续接力读取）
     - `query`: 将 `PINN\test exp` 的【研究问题/实验目标】、【目录与核心代码逻辑】、【模型/方程/几何假设】、【当前实验设置与结果摘要】以及【希望 Sub-Agent 2 评估或建议的方向】结构化发送给 Sub-Agent 2。
4. **回写进度与同步摘要**：
   - 将第 2 步全局 MCP 验证结果，以及第 3 步中向 Sub-Agent 2 传递的内容概要、返回的 `conversation_id` 与 Sub-Agent 2 的核心反馈摘要，追加到 `COPILOT_LOG.md` 和 `AGENT_MEMORY.md`。
   - 执行 `python .ai-agents/sync_safe.py post-work --add-all --message "feat: complete Task #2 global MCP setup and PINN test exp handoff to subagent_2"` 推送到 `main`（并在对应 Issue 下回复完成情况）。

### 【接口/数据结构要求】
- `COPILOT_LOG.md` 追加条目必须包含：`日期`、`设备/客户端标识`、`用户级全局 MCP 验证结果（含是否处理同名冲突/Python 路径）`、`Sub-Agent 2 会话参数（user 与 conversation_id）`、`PINN\test exp 上下文传递摘要与 Sub-Agent 2 回复要点`。
- `AGENT_MEMORY.md` 追加里程碑进度，严禁覆盖或删除历史条目，严禁写入任何真实 API Key 或 Token。

### 【验收标准】
1. 本地 VS Code 用户级全局 `mcp.json` 与 `prompts/dify-orchestration-global.instructions.md` 安装成功且无冲突，`list_dify_agents` 返回 `subagent_1`（`medical program`）与 `subagent_2`（`Thurston Geometry × AI`）在线。
2. 已成功调用 `ask_dify_agent(agent_id="subagent_2", ...)` 将 `PHD topic\PINN\test exp` 的整体大致内容传递至 `Thurston Geometry × AI`，并获得有效响应与 `conversation_id`。
3. `COPILOT_LOG.md` 与 `AGENT_MEMORY.md` 已在 GitHub `main` 分支出现本次实测记录（包含 `conversation_id` 与摘要），云端总控可通过 `get_dify_messages` 与 `sync-context` 核验。
