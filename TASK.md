# TASK — 跨平台任务交接板

> 由云端 Dify 总控 Agent 写入并更新，供本地 VS Code GitHub Copilot 读取与执行。

## 当前待办任务

### Task #4 — `@ Office-PC` 新设备接入核验、全局 MCP 编码自检与上线打卡（⏳ 待 `@ Office-PC` 执行）
- **派发时间**：2026-12-07
- **目标设备**：`VS Code Copilot @ Office-PC`（仅用户级权限设备；原先主设备固定标识为 `Lab-PC`）
- **关联规范**：`.github/copilot-instructions.md` 已更新（commit `efe74b7`），正式登记 `Lab-PC` 与 `Office-PC` 双端身份与 Dify 会话隔离规范。

#### 【任务背景】
用户已在新设备（固定标识 **`Office-PC`**，仅具普通用户级权限）完成 `MingkaiW/agent-orchestration` 的用户级全局 MCP 联通准备，现需在本地 Copilot 侧完成最终配置自检、Git 防冲突参数固化与双端并存上线打卡，并与原先设备 **`Lab-PC`** 实现零混淆协同。

#### 【核心业务逻辑】
1. **拉取最新仓库并固化本地 Git 防冲突配置**：在 `PHD topic/agent-orchestration` 中运行 `sync_safe.py pre-work`（将 `pull.rebase=true`、`rebase.autoStash=true`、`rerere.enabled=true` 写入仓库局部 `.git/config`，无需管理员权限），并核对新版 `.github/copilot-instructions.md`。
2. **核验本机全局 `mcp.json` 与 UTF-8 环境变量**：读取当前用户 VS Code 全局 `mcp.json`（如 `%APPDATA%\Code\User\mcp.json` 或 `~/.config/Code/User/mcp.json`），检查 `servers["dify-subagents-bridge"].env` 是否已包含 `"PYTHONUTF8": "1"` 与 `"PYTHONIOENCODING": "utf-8"`（以及正确的 `dify_mcp_bridge.py` 绝对路径与当前设备可用 Python 路径）；如缺失则原地补齐，禁止写入任何真实 API Key 到仓库。
3. **验证 Dify MCP 连通与隔离命名空间**：调用 `list_dify_agents` 与 `read_shared_context` 确认正常；如需测试问答，务必使用本设备专属 `user="vscode-copilot-officepc"`（不得污染 `shared-project-session` 现有会话或 `orchestrator-agent`）。
4. **发送“新设备上线打卡”**：使用 `sync_safe.py post-work --device "VS Code Copilot @ Office-PC"` 将上线核验结果追加写入 `AGENT_MEMORY.md` 与 `COPILOT_LOG.md` 并推送至 `main`。

#### 【接口/数据结构要求】
- `AGENT_MEMORY.md` / `COPILOT_LOG.md` 必须严格采用 Append-Only 追加方式，设备标识固定为 **`VS Code Copilot @ Office-PC`**。
- 若进行了 Dify 问答自检，`COPILOT_LOG.md` 中须记录三要素：`设备标识`、`user`（`vscode-copilot-officepc`）及 `conversation_id`。
- 严禁向仓库任何文件写入真实 API Key 或 Token；禁止修改与 `Office-PC` 接入无关的业务代码。

#### 【验收标准】
- [ ] 已执行 `sync_safe.py pre-work`，仓库局部 `.git/config` 已固化防冲突参数。
- [ ] 本机用户级全局 `mcp.json` 中 `dify-subagents-bridge.env` 已确认包含 `PYTHONUTF8=1` 与 `PYTHONIOENCODING=utf-8`。
- [ ] `list_dify_agents` 与 `read_shared_context` 均验证通过。
- [ ] `AGENT_MEMORY.md` 与 `COPILOT_LOG.md` 已出现 `VS Code Copilot @ Office-PC` 的上线打卡记录并成功 `push` 至 `main`（且未覆盖 `Lab-PC` 历史记录）。
- [ ] 在对应的 GitHub Issue #4 回复验收结果。

---

## 已完成任务归档

### Task #0 — 本地 VS Code 环境联通与双向同步首验（✅ 已验收关闭）
- **验收时间**：2026-12-06
- **完成情况**：
  - 本地 VS Code Copilot 已拉取 `main` 分支，确认理解总控与两个子 Agent 分工，并回写 `AGENT_MEMORY.md`（commit `fa30320`）。
  - 云端总控已成功读取本地回写记录，并在 Issue #1 提交验收确认评论并关闭 Issue #1。

### Task #1 — 启用本地标准 MCP 协议直连与共享会话验收（✅ 已验收并由 Task #2 覆盖完成）
- **验收时间**：2026-12-06
- **完成情况**：
  - 本地 VS Code Copilot 已在 Task #2 中一并完成 `list_dify_agents`、`list_dify_conversations`、`get_dify_messages`、`ask_dify_agent` 与 `COPILOT_LOG.md` 回写验证。

### Task #2 — 升级 VS Code 用户级全局 MCP（方案 B）并向 Sub-Agent 2 同步 `PINN\test exp` 上下文（✅ 已验收关闭）
- **验收时间**：2026-12-06
- **完成情况**：
  - 本地 VS Code Copilot（Windows）已完成用户级全局 MCP 与全局指令安装（commit `42e2390`），移除仓库级 `.vscode/mcp.json` 冲突，采用 `D:\Anaconda\python.exe` + 绝对路径与环境变量注入密钥。
  - 已通过 MCP `ask_dify_agent(agent_id="subagent_2", user="shared-project-session")` 将 `PHD topic\PINN\test exp` 完整概要传给 `Thurston Geometry × AI`（`conversation_id`: `5405763f-14eb-4218-9246-7a8793fee38d`，`message_id`: `5437be5b-d440-4071-bdad-cfbaa259d694`），并收到完整深度诊断（25,895 answer tokens），结论已同步至 `COPILOT_LOG.md` 与 `AGENT_MEMORY.md`。
  - 云端总控已核验 GitHub 仓库、Issue #2 及 Dify Sub-Agent 2 云端消息记录，并已在 `.ai-agents/install_global_vscode_mcp.py` 补充 `PYTHONUTF8=1` 与 `PYTHONIOENCODING=utf-8`，随后关闭 Issue #1 与 Issue #2。

### Task #3 — 找回/重传 `PINN\test exp` 完整 UTF-8 文本（确保无 `????`）并归档至 GitHub（✅ 已验收关闭）
- **验收时间**：2026-12-07
- **完成情况**：
  - 本地 VS Code Copilot（`@ Lab-PC`）已完成本机全局 `mcp.json` UTF-8 环境变量校验与补齐（`PYTHONUTF8=1`、`PYTHONIOENCODING=utf-8`）。
  - 已结合会话骨架与本地上下文忠实重构并无损推送 `handoffs/task2_pinn_query_utf8.md`（commit `3af1c4c`，556 个非 ASCII 字符完整无损，零异常问号），同步回写 `COPILOT_LOG.md`、`AGENT_MEMORY.md` 与 Issue #3。
  - 云端总控已验收读取该文件并与 Sub-Agent 2 完整回复合并导出为最终报告 `subagent2_pinn_test_exp_report.md`，随后关闭 Issue #3。
