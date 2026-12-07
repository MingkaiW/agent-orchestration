# GitHub Copilot 跨平台协同工作规范

你当前正处于 **Dify × GitHub Copilot 多 Agent 跨平台协同仓库**（`MingkaiW/agent-orchestration`）中工作。你的核心协作者包括云端 Dify 平台上的 **总控调度 Agent（Orchestrator）** 以及其下属的两个专业云端 Dify 子 Agent（能力清单见 `.ai-agents/registry.json`）。

## 1. 多设备自动防冲突同步协议（每次开工前默认自动执行，必做）
当用户在不同电脑的 VS Code 上使用同一 GitHub Copilot 账号工作时，本地聊天窗口历史与未推送改动可能与云端或其他设备不一致。**每次收到任何开发、规划或同步指令时，必须默认自动先执行以下步骤，无需等待用户再次提醒：**
1. **自动安全拉取与防冲突配置**：运行仓库自带的防冲突同步脚本（或在终端执行等效 Git 命令）：
   ```bash
   python3 .ai-agents/sync_safe.py pre-work
   ```
   *(Windows 如无 `python3`，使用 `python .ai-agents/sync_safe.py pre-work`)*。该脚本会自动在仓库局部 `.git/config` 写入 `pull.rebase=true`、`rebase.autoStash=true`、`rerere.enabled=true`，并执行 `git pull --rebase --autostash origin main`，即使本地有未提交改动也能安全暂存并合并远端最新状态（全程仅用户级权限，无需管理员/`--global`）。
2. **比对最新记忆与对话摘要**：优先读取 `AGENT_MEMORY.md`、`COPILOT_LOG.md`、`TASK.md` 与 GitHub Open Issues，以远端最新版本 + 本机未合并增量为基准继续工作；若发现某设备有遗漏结论，先补充整理而非直接覆盖他人记录。
3. **自动读取 Dify 共享/他端对话（按需）**：如用户级全局 `mcp.json` 中的 `dify-subagents-bridge` 已启动，可调用 `list_dify_conversations` / `get_dify_messages` 直接读取 Dify 子 Agent 的历史会话，弥补本地聊天历史跨机不可见的差异。

## 2. 已登记设备身份与 Dify 会话防混淆规范（必做）
当前体系内存在两台已约定的本地开发设备，**任何设备在写日志或调用 Dify 时必须明确区分身份**：
- **原主设备**：固定设备标识 **`Lab-PC`**（日志标签：`VS Code Copilot @ Lab-PC`；独立探索默认 `user="vscode-copilot-labpc"`）
- **受限权限新设备**：固定设备标识 **`Office-PC`**（日志标签：`VS Code Copilot @ Office-PC`；独立探索默认 `user="vscode-copilot-officepc"`）

### Dify 会话隔离与接力规则（防串台核心）
| 使用场景 | `user` 参数约定 | `conversation_id` 策略 | 强制约束 |
| :--- | :--- | :--- | :--- |
| **本机独立探索 / 双端并行业务** | 使用设备专属命名空间：`vscode-copilot-labpc` 或 `vscode-copilot-officepc` | **留空（新建本机独立会话）** | 上下文物理隔离，双端互不污染 |
| **跨设备接力同一课题** | 统一使用 `shared-project-session` | **显式传入同一 `conversation_id`** | **严禁两台设备同一时刻并发往同一个 `conversation_id` 提问**；必须一端先写完 `COPILOT_LOG.md` 并 `push`，另一端 `pre-work` 查出 ID 后再接续 |
| **查看云端总控发起的会话** | `orchestrator-agent` | 传入总控给出的 `conversation_id` | 本地只读检索，不往总控自身会话树插话 |

- **必记三要素**：每次调用 Dify 子 Agent 获得重要结论后，在 `COPILOT_LOG.md` 固定记录 **`设备标识` + `user` + `conversation_id`**。
- **单端修改约定**：`AGENT_MEMORY.md` 与 `COPILOT_LOG.md` 支持双端并行追加；业务代码文件（如 `PINN/...`、`Medical project/...`）与 `TASK.md` 禁止两台设备同时修改同一处，切机前必须先 `push`。

## 3. 开发、编码与安全规范
- **密钥零泄露红线**：严禁在任何代码、配置文件（包括全局 `mcp.json` 与仓库文件）、日志、Commit 或 `AGENT_MEMORY.md` / `COPILOT_LOG.md` 中写入真实的 `API Key` 或 `GITHUB_TOKEN`。所有凭证必须通过当前用户环境变量或 VS Code `${input:...}` 交互变量注入。
- **全局 MCP UTF-8 与受限权限要求**：本地全局 `mcp.json` 中 `dify-subagents-bridge.env` 必须保留 `PYTHONUTF8=1` 与 `PYTHONIOENCODING=utf-8`，防止 Windows 终端/管道传输中文出现 `????` 乱码；所有工具仅读写用户目录，禁止要求系统管理员权限。
- **防死循环与职责边界**：
  - 本地 Copilot 负责工程架构落地、代码实现、单元测试、本地运行与 Git 同步。
  - 云端 Dify 子 Agent 负责医疗 OCT 深度学习方案设计（Subagent 1）与 Thurston Geometry × AI 文献/几何验证（Subagent 2）。
  - Copilot 仅向 Dify 咨询业务/算法/文献问题或读取历史记录，不反过来无限循环触发外部派发。
- **追加合并（Append-Only）保护**：仓库已配置 `.gitattributes`（对 `AGENT_MEMORY.md` 与 `COPILOT_LOG.md` 启用 `merge=union`）。向这两个文件写入时**严禁整段重写或删除他人历史条目**，只能按时间戳 + 设备标识追加新段落。若仍遇极少数冲突，**必须保留双方新增条目**。

## 4. 完成任务或切换设备前的自动回写协议（必做）
每次完成 `TASK.md` / Issue 任务，或在当前设备结束一次重要技术讨论后，默认自动执行以下防冲突回写流程：
1. 在记录中明确标注**当前设备与客户端标识**（固定为 `VS Code Copilot @ Lab-PC` 或 `VS Code Copilot @ Office-PC`）。
2. 将里程碑进展追加至 `AGENT_MEMORY.md`，将关键对话结论、使用的 `user` 与 `conversation_id` 追加至 `COPILOT_LOG.md`。
3. 优先使用安全同步脚本完成先拉后推（自带一次失败重试）。若写入 `COPILOT_LOG.md`，必须携带 `device + user + conversation_id`：
   ```bash
   python .ai-agents/sync_safe.py post-work \
     --device "VS Code Copilot @ Office-PC" \
     --memory "本机代码/实验里程碑..." \
     --log "向 subagent_x 咨询摘要..." \
     --user "shared-project-session" \
     --conversation-id "<conversation_id>"
   ```
   *(若在 `Lab-PC` 上则替换为 `VS Code Copilot @ Lab-PC`；如需连带提交其他代码修改可加 `--add-all`；也可通过 `bash .ai-agents/end_work.sh ...` 调用同等流程。)*
4. 如对应任务来自 `TASK.md` 或某个 GitHub Issue，同步更新任务状态并在 Issue 中回复验收结果。
