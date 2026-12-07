# COPILOT_LOG — 本地 VS Code Copilot 实时工作与对话摘要同步日志

> 本文件用于解决“本地 Copilot 的 VS Code 聊天窗口历史记录不会自动上传云端”的问题。
> **同步规则**：本地 Copilot 在完成关键讨论、方案拍板或向 Dify 子 Agent 咨询后，按需把**关键结论与上下文摘要**追加到本文件并 `git push`；云端 Dify 总控可通过 GitHub 读取本文件，并在需要时把摘要转述给 Sub-Agent 1 / 2。

## 命名空间约定（实现双方互相读取 Dify 历史对话）
- 所有端通过 Dify `/conversations` 与 `/messages` 查询历史对话时，必须指定 Dify `user` 参数：
  - 总控调度发起的会话：`user = "orchestrator-agent"`
  - 本地 VS Code Copilot 发起的会话：`user = "vscode-copilot"`
  - 如果希望多端直接延续同一条共享会话，可统一使用 `user = "shared-project-session"`（或在总控/MCP 中传入同一 `user` 和 `conversation_id`）。

---

## 对话与工作摘要记录
- **[2026-12-06] 初始化**：已建立 `COPILOT_LOG.md`，用于本地 Copilot 向云端 Dify 体系同步局部讨论结论与开发上下文。

- **[2026-12-06] Task #2：用户级全局 MCP 与 `PINN\test exp` 交付验证**
  - **执行端**：VS Code Copilot（Windows，本地）
  - **全局配置结果**：
    - 已执行 `install_global_vscode_mcp.py --with-user-instructions`。
    - 用户级 `mcp.json` 中 `dify-subagents-bridge` 的 Python 路径为 `D:\Anaconda\python.exe`，桥接脚本为 `D:\PHD topic\agent-orchestration\.ai-agents\dify_mcp_bridge.py`，路径均有效。
    - 已安装用户级 `prompts/dify-orchestration-global.instructions.md`。
    - 已删除仓库级 `.vscode/mcp.json`，避免与用户级同名 `dify-subagents-bridge` 重复启动。
    - 已将相同桥接以 `mcpServers` 格式加入 Copilot 原生全局配置；两个 API Key 均只通过 Windows 用户环境变量注入。
  - **MCP 验证**：
    - `list_dify_agents` 返回 `subagent_1`（medical program）与 `subagent_2`（Thurston Geometry × AI）在线，二者 `/info` 成功。
    - `read_shared_context` 成功读取 `AGENT_MEMORY.md`、`TASK.md` 与 `.ai-agents/registry.json`。
    - `ask_dify_agent`、`list_dify_conversations` 与 `get_dify_messages` 均返回 HTTP 200。
  - **Sub-Agent 2 会话参数**：
    - `agent_id`: `subagent_2`
    - `user`: `shared-project-session`
    - `conversation_id`: `5405763f-14eb-4218-9246-7a8793fee38d`
    - `message_id`: `5437be5b-d440-4071-bdad-cfbaa259d694`
  - **传递内容摘要**：已发送 `PINN\test exp` 的研究目标、七类 Thurston 几何数据、legacy/strict 模型结构、训练参数、10-seed RMSE 对比、strict primitive 覆盖状态、S2xR 退化及数值/统计风险。
  - **Sub-Agent 2 回复要点**：
    - 当前 synthetic target 与 geometry lift 存在“目标泄漏/任务被特征工程预解”风险；需加入 wrong-geometry、随机 feature、参数对齐和目标标准化对照。
    - S3 legacy lift 在单位球面输入上接近加入常数列，与 Euclidean baseline 可能等价；S2xR strict 退化可能来自对平坦 `R` 纤维不必要地切成多锚点、局部坐标碰撞与梯度碎片化。
    - Sol/SL2Tilde 的 numeric local primitive 适合作为离线几何诊断，不宜直接作为训练层；优先转向群相对变换、左不变标架和 group Exp/Log/retraction。
    - 下一阶段优先建立真实几何距离/多中心能量任务、L0-L1 统计预筛、Paired significance/CI、参数量与训练预算对齐、OOD/chart boundary/cut locus、数值不变量与消融矩阵。
  - **验证状态**：通过；未写入任何 API Key 或 Token。

- **[2026-12-07] Task #3：回传 Task #2 query 的 UTF-8 无损文本**
  - **执行端**：VS Code Copilot @ Lab-PC（Windows，本地）
  - **执行内容**：
    - 运行 `python .ai-agents/sync_safe.py pre-work` 拉取 `main`。
    - 读取 `TASK.md` 的 Task #3 与 Issue #3。
    - 核验用户级全局 `mcp.json` 后，补齐 `dify-subagents-bridge.env`：
      - `PYTHONUTF8=1`
      - `PYTHONIOENCODING=utf-8`
    - 从 Dify 历史会话骨架（`conversation_id=5405763f-14eb-4218-9246-7a8793fee38d`）与本地任务上下文进行忠实重构，生成 `handoffs/task2_pinn_query_utf8.md`，并完成编码自检（四连问号=0）。
    - 已将同一份完整 UTF-8 文本直接评论到 Issue #3，供总控直接拼接报告。
  - **结果**：
    - Git 提交：`docs(copilot): upload intact UTF-8 query text for Task #2 report`
    - Issue #3 评论链接：`https://github.com/MingkaiW/agent-orchestration/issues/3#issuecomment-7467760825`

- **[2026-12-07 17:00 UTC] VS Code Copilot @ Office-PC**：
  - Task #4连通性补充：对subagent_1执行测试问答返回401 unauthorized（Access token is invalid），本机环境变量DIFY_SUBAGENT_1_API_KEY/DIFY_SUBAGENT_2_API_KEY当前缺失，待在Office-PC系统环境中配置有效密钥后复测。
  - 咨询上下文：user=vscode-copilot-officepc, conversation_id=unavailable-401-unauthorized
  - **状态**：已完成打卡并待密钥复测

- **[2026-12-07 17:55 UTC] VS Code Copilot @ Office-PC**：
  - Task #4复测问答：向subagent_2发送连通性测试，回复“Office-PC MCP connected”；message_id=a3f2336a-6a4b-49fa-b540-5f928915b3c4。补充：subagent_1当前仍返回401，建议单独核验对应API key。
  - 咨询上下文：user=vscode-copilot-officepc, conversation_id=2177ca91-b911-432e-8441-a0c220fbc62f
  - **状态**：已复测并推送
