# GitHub Copilot 跨平台协同工作规范

你当前正处于 **Dify × GitHub Copilot 多 Agent 跨平台协同仓库**（`MingkaiW/agent-orchestration`）中工作。你的核心协作者包括云端 Dify 平台上的 **总控调度 Agent（Orchestrator）** 以及其下属的两个专业云端 Dify 子 Agent（能力清单见 `.ai-agents/registry.json`）。

## 1. 多设备自动防冲突同步协议（每次开工前默认自动执行，必做）
当用户在不同电脑的 VS Code 上使用同一 GitHub Copilot 账号工作时，本地聊天窗口历史与未推送改动可能与云端或其他设备不一致。**每次收到任何开发、规划或同步指令时，必须默认自动先执行以下步骤，无需等待用户再次提醒：**
1. **自动安全拉取与防冲突配置**：运行仓库自带的防冲突同步脚本（或在终端执行等效 Git 命令）：
   ```bash
   python3 .ai-agents/sync_safe.py pre-work
   ```
   （等效于启用 `pull.rebase=true`、`rebase.autoStash=true`、`rerere.enabled=true`，并执行 `git pull --rebase --autostash origin main`，即使本地有未提交改动也能安全暂存并合并远端最新状态。）
2. **比对最新记忆与对话摘要**：优先读取 `AGENT_MEMORY.md`、`COPILOT_LOG.md`、`TASK.md` 与 GitHub Open Issues，以远端最新版本 + 本机未合并增量为基准继续工作；若发现某设备有遗漏结论，先补充整理而非直接覆盖他人记录。
3. **自动读取 Dify 共享/他端对话（按需）**：如 `.vscode/mcp.json` 中的 `dify-subagents-bridge` 已启动，可调用 `list_dify_conversations` / `get_dify_messages` 直接读取 Dify 子 Agent 的历史会话（总控会话 `user="orchestrator-agent"`，共享会话 `user="shared-project-session"`，Copilot 会话 `user="vscode-copilot"`），弥补本地聊天历史跨机不可见的差异。

## 2. 开发与代码规范
- **密钥零泄露红线**：严禁在任何代码、配置文件（包括 `.vscode/mcp.json`）、日志、Commit 或 `AGENT_MEMORY.md` / `COPILOT_LOG.md` 中写入真实的 `API Key` 或 `GITHUB_TOKEN`。所有凭证必须通过系统环境变量或 VS Code `${input:...}` 交互变量注入。
- **防死循环与职责边界**：
  - 本地 Copilot 负责工程架构落地、代码实现、单元测试、本地运行与 Git 同步。
  - 云端 Dify 子 Agent 负责医疗 OCT 深度学习方案设计（Subagent 1）与 Thurston Geometry × AI 文献/几何验证（Subagent 2）。
  - Copilot 仅向 Dify 咨询业务/算法/文献问题或读取历史记录，不反过来无限循环触发外部派发。
- **追加合并（Append-Only）保护**：仓库已配置 `.gitattributes`（对 `AGENT_MEMORY.md` 与 `COPILOT_LOG.md` 启用 `merge=union`）。向这两个文件写入时**严禁整段重写或删除他人历史条目**，只能按时间戳 + 设备标识追加新段落。若仍遇极少数冲突，**必须保留双方新增条目**。

## 3. 完成任务或切换设备前的自动回写协议（必做）
每次完成 `TASK.md` / Issue 任务，或在当前设备结束一次重要技术讨论后，默认自动执行以下防冲突回写流程：
1. 在记录中明确标注**当前设备与客户端标识**（如 `VS Code Copilot @ MacBook` 或 `VS Code Copilot @ Lab-PC`）。
2. 将里程碑进展追加至 `AGENT_MEMORY.md`，将关键对话结论与方案摘要追加至 `COPILOT_LOG.md`。
3. 优先使用安全同步脚本完成先拉后推（自带一次失败重试）：
   ```bash
   python3 .ai-agents/sync_safe.py post-work --add-all --message "sync: update progress and copilot log"
   ```
   （或手动执行 `git add ... && git commit ... && git pull --rebase origin main && git push origin main`）。
4. 如对应任务来自 `TASK.md` 或某个 GitHub Issue，同步更新任务状态并在 Issue 中回复验收结果。
