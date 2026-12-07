# Agent Orchestration — Dify × GitHub Copilot 跨平台多 Agent 协同仓库

本仓库作为 **云端 Dify 总控调度 Agent（Orchestrator）**、**Dify 专业子 Agent** 与 **本地 VS Code GitHub Copilot Agent** 之间的共享上下文与任务协作桥梁，已实现 **编排层 + Git 共享记忆层 + 标准 MCP 协议层** 三位一体联通。

## 架构概览

1. **云端 Dify 总控 Agent（Orchestrator）**
   - 调度云端专业子 Agent（支持 `streaming` SSE 与对话历史回溯），并通过 GitHub REST API 读写本仓库文件与 Issues，与本地 Copilot 双向同步进度、对话摘要与任务。
2. **云端 Dify 子 Agent 1：`medical program`**
   - 能力定位：基于 2D/2.5D/3D OCT 医疗图像数据的深度学习任务分析、biomarker 预测/分类、患者状态预测、度量学习与无泄漏验证方案设计。
3. **云端 Dify 子 Agent 2：`Thurston Geometry × AI`**
   - 能力定位：面向 Thurston Geometry × AI 前沿研究，开展严格微分几何验证、跨领域任务/数据集多保真预筛（L0–L2）与真实文献核验。
4. **本地 VS Code GitHub Copilot（Agent Mode + 标准 MCP）**
   - 通过 `.vscode/mcp.json` 启动仓库自带的零依赖标准 MCP Server（`.ai-agents/dify_mcp_bridge.py`），直接实时调用两个 Dify 子 Agent、列出并读取它们的历史对话，并将本地 Copilot 的工作进展与关键讨论摘要通过 `AGENT_MEMORY.md` / `COPILOT_LOG.md` 同步回 GitHub。

## 核心协同文件

| 文件 / 目录 | 作用 |
| :--- | :--- |
| `.github/copilot-instructions.md` | GitHub Copilot 全局工作规范、多设备同步规则与安全红线 |
| `AGENT_MEMORY.md` | 跨设备、跨平台开发记忆与里程碑日志 |
| `COPILOT_LOG.md` | 本地 Copilot 关键对话结论与技术摘要同步日志（补齐本地对话对云端的可见性） |
| `TASK.md` | 总控 Agent 向本地 Copilot 派发的结构化开发任务书 |
| `.ai-agents/dify_mcp_bridge.py` | 零依赖标准 stdio MCP Server，供 Copilot 直连两个 Dify 子 Agent 与历史对话 |
| `.ai-agents/registry.json` | 云端与本地所有 Agent 的能力注册表（无密钥元信息） |
| `.vscode/mcp.json` | VS Code MCP 配置（调用 `.ai-agents/dify_mcp_bridge.py`，通过 `${input:...}` 安全注入密钥） |
| `.ai-agents/sync_safe.py` | 多设备自动防冲突 Git 同步助手（自动配置 `pull.rebase` / `autoStash` / `rerere`，安全追加记忆与重试推送） |
| `.ai-agents/start_work.sh` | 开工一键脚本：执行 `pre-work` 并输出 `AGENT_MEMORY.md` / `COPILOT_LOG.md` / `TASK.md` 最新片段 |
| `.ai-agents/end_work.sh` | 收工一键脚本：固定设备名回写，并强制 `--log` 携带 `--user` 与 `--conversation-id` |
| `.ai-agents/install_global_vscode_mcp.py` | 一键将 MCP Server 写入 VS Code 用户级全局配置（支持单独打开任意子项目如 `PINN` 时仍保持联通） |
| `.gitattributes` | 为 `AGENT_MEMORY.md` 与 `COPILOT_LOG.md` 启用 `merge=union` 自动保留多端追加记录 |

## 开工/收工最小操作（Office-PC）

```bash
# 开工或切换设备后
bash .ai-agents/start_work.sh

# 收工或切换设备前
bash .ai-agents/end_work.sh \
  --memory "本机代码/实验里程碑..." \
  --log "向 subagent_x 咨询摘要" \
  --user "shared-project-session" \
  --conversation-id "<conversation_id>"
```

仓库内也提供了 VS Code 任务（见 `.vscode/tasks.json`）：
- `Copilot: pre-work sync + read memory`
- `Copilot: post-work writeback (Office-PC)`
