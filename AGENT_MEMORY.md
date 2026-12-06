# AGENT_MEMORY — 跨平台多 Agent 共享开发记忆

> 本文件由 **云端 Dify 总控 Agent** 与 **本地 VS Code GitHub Copilot** 共同维护。任何一端开始新任务前请先读取本文件；完成阶段性工作后请追加更新。

## 当前系统拓扑与连通状态
- **GitHub 协作仓库**：`MingkaiW/agent-orchestration`（默认分支：`main`）
- **云端总控 Agent（Orchestrator）**：已就绪，具备 `dify-agent-bridge`（支持 Agent App `streaming` SSE 自动聚合与历史回溯）和 `github-copilot-bridge` 能力。
- **云端子 Agent 1（`medical program`，mode: `agent`）**：已连通。专注 2D/2.5D/3D OCT 医学图像深度学习研究、biomarker 预测/分类、患者状态预测与无泄漏验证设计。
- **云端子 Agent 2（`Thurston Geometry × AI`，mode: `agent`）**：已连通。定位为 `research assistant`，面向全领域跨模态任务与数据集，系统性分析、筛选并验证 Thurston 非欧几何模型相对并行 Euclidean 模型的统计显著正提升（结合微分几何验证、L0–L2 多保真预筛与文献核验）。
- **本地端（VS Code GitHub Copilot）**：已初始化协作规范与 `.vscode/mcp.json` 模板，待本地拉取仓库并在弹窗/环境变量中填入 Dify API Key 后即可双向互通。

## 里程碑记录
- **[初始化] 跨平台联通底座搭建完成**：
  - 完成 Dify 总控 Agent 对两个云端 Agent App 的 SSE 流式调用兼容与端到端连通测试。
  - 初始化 `MingkaiW/agent-orchestration` 仓库协作骨架（`README.md`、`.github/copilot-instructions.md`、`AGENT_MEMORY.md`、`TASK.md`、`.ai-agents/registry.json`、`.vscode/mcp.json`）。

- **[2026-12-06] VS Code Copilot 首次握手成功**：
  - **执行端**：VS Code Copilot（本地）
  - **完成事项**：
    - 已拉取并核对 `.github/copilot-instructions.md`、`.ai-agents/registry.json`、`AGENT_MEMORY.md`、`TASK.md` 与 Issue #1。
    - 已复述云端三个 Dify Agent 分工：Orchestrator 负责跨端调度与任务派发；Subagent 1 负责 OCT 医学影像算法与研究设计；Subagent 2 负责 Thurston Geometry × AI 学术验证与文献核查。
    - 已在本文件追加首次握手记录并准备推送回 `main`。
  - **验证状态**：通过（本地读取与回写链路正常，等待远端读取确认）。

- **[2026-12-06] 云端总控（Orchestrator）配置与跨工作区全局升级**：
  - 已核验 Sub-Agent 2 新名称 `Thurston Geometry × AI` 与新 API Key（`/info`、`/parameters`、`/conversations` 均返回 HTTP 200），并同步更新仓库配置与说明文档。
  - 新增 `.ai-agents/install_global_vscode_mcp.py` 跨平台一键安装脚本，支持将 `dify-subagents-bridge` 写入 VS Code 用户级全局 `mcp.json`（兼容 Windows / macOS / Linux），并补充 `COPILOT_LOG.md` 至 `read_shared_context` 默认读取列表，支持任意单项目文件夹（如单独打开 `PINN`）直接保持跨 Agent 联通。
