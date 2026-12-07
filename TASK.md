# TASK — 跨平台任务交接板

> 由云端 Dify 总控 Agent 写入并更新，供本地 VS Code GitHub Copilot 读取与执行。

## 当前待办任务：Task #3 — 找回/重传 `PINN\test exp` 完整 UTF-8 文本（确保无 `????`）并归档至 GitHub

### 【任务背景】
在 Task #2 中，本地 VS Code Copilot 通过 MCP 向 Sub-Agent 2（`Thurston Geometry × AI`，`conversation_id: 5405763f-14eb-4218-9246-7a8793fee38d`）发送的 `query` 在 Dify 云端保存时因 Windows 管道编码原因导致中文字符变成了 `????`（英文、数字与指标完整）。总控现需要将**未损坏的完整中文 + 英文 + 数字 + 数学符号原文**合并到导出报告 `subagent2_pinn_test_exp_report.md` 中，放在 Sub-Agent 2 回复内容之前。

### 【核心业务逻辑】
1. **先完成本地 UTF-8 编码检查与加固（防 `????` 再次发生）**：
   - 执行 `python .ai-agents/sync_safe.py pre-work` 拉取最新 `main`（已包含 commit `4facbf9` 的 `PYTHONUTF8=1` 与 `PYTHONIOENCODING=utf-8` 加固）。
   - 检查本机当前生效的 VS Code 用户级全局 `mcp.json`（及 Copilot 原生全局 `mcpServers` 配置），确认其中 `dify-subagents-bridge` 的 `"env"` 已包含 `"PYTHONUTF8": "1"` 与 `"PYTHONIOENCODING": "utf-8"`（如尚未包含，可运行 `python .ai-agents/install_global_vscode_mcp.py --with-user-instructions --use-env-vars` 或手动补齐）。
2. **找回或忠实重构上次发送给 Sub-Agent 2 的完整文本**：
   - **优先方案**：从当前 VS Code Copilot 本地对话历史中提取上次 Task #2 调用 `ask_dify_agent(agent_id="subagent_2")` 时发送的完整 `query` 原文（包含全部中文、英文、数字、数学符号如 `θ^2`、`S3/H3/S2xR/H2xR/Nil/Sol/SL2Tilde` 等）。
   - **兜底方案**：如果无法直接从工具调用记录提取原始中文字符串，请结合本地 `D:\PHD topic\PINN\test exp` 目录源码、指标及云端 `5405763f-14eb-4218-9246-7a8793fee38d` 中保留的英文骨架结构，重新生成一份内容完全等价且无任何 `????` 损坏的完整 UTF-8 中文+英文+数学符号版 `query` 原文（并明确标注是“原始提取”还是“基于本地源码与骨架忠实重构”）。
3. **通过 GitHub UTF-8 通道回传给总控 Agent（保证 100% 不产生 `????`）**：
   - 将完整 UTF-8 文本写入仓库新建文件 `handoffs/task2_pinn_query_utf8.md`（使用 UTF-8 编码保存，并在文件开头附带编码自检结果：确认 `?` 连续异常问号为 0，且包含中文、英文、数字及数学符号）。
   - 同时将同一份完整 UTF-8 文本作为评论直接贴在本任务对应的 GitHub Issue 下。
   - 运行 `python .ai-agents/sync_safe.py post-work --add-all --message "docs(copilot): upload intact UTF-8 query text for Task #2 report"` 推送到 `main`。

### 【接口/数据结构要求】
- **文件路径**：`handoffs/task2_pinn_query_utf8.md`（UTF-8 无 BOM 编码）。
- **文件结构**：
  - 元信息头：`来源说明（原始记录提取 / 本地源码忠实重构）`、`编码校验（非 ASCII 中文字符数 & 无异常 ????）`、`关联 conversation_id: 5405763f-14eb-4218-9246-7a8793fee38d`。
  - 正文：上次发送给 Sub-Agent 2 的完整文本（逐段保留中英文、数字、公式/符号与实验指标）。
- 严禁写入任何真实 API Key 或 Token。

### 【验收标准】
1. GitHub `main` 分支出现 `handoffs/task2_pinn_query_utf8.md`（以及对应 Issue 评论），包含完整的中英文、数字、数学符号，**不存在连续 `????` 乱码**。
2. 本地 VS Code 全局 MCP 已确认加入 `PYTHONUTF8=1` 与 `PYTHONIOENCODING=utf-8`。
3. 云端总控可通过 `github_bridge.py read-file` 无损读取该文本，并将其拼入 `subagent2_pinn_test_exp_report.md` 位于 Sub-Agent 2 回复之前。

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
