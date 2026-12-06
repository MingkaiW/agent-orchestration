# Agent Orchestration — Dify × GitHub Copilot 跨平台多 Agent 协同仓库

本仓库作为 **云端 Dify 总控调度 Agent（Orchestrator）**、**Dify 专业子 Agent** 与 **本地 VS Code GitHub Copilot Agent** 之间的共享上下文与任务协作桥梁。

## 架构概览

1. **云端 Dify 总控 Agent（Orchestrator）**
   - 负责全局意图拆解、调度云端专业子 Agent，并通过 GitHub REST API 读写本仓库文件与 Issues，与本地 Copilot 双向同步进度和任务。
2. **云端 Dify 子 Agent 1：`medical program`**
   - 能力定位：基于 2D/2.5D/3D OCT 医疗图像数据的深度学习任务分析、biomarker 预测/分类、患者状态预测、度量学习与无泄漏验证方案设计。
3. **云端 Dify 子 Agent 2：`physics literature review`（实际定位：Thurston Geometry × AI 学术科研助手）**
   - 能力定位：面向 Thurston Geometry × AI 前沿研究，开展严格微分几何验证、跨领域任务/数据集多保真预筛（L0–L2）与真实文献核验，寻找并验证七种非欧 Thurston 几何模型相对欧氏基线具备统计显著提升的应用场景。
4. **本地 VS Code GitHub Copilot（Agent Mode）**
   - 读取 `.github/copilot-instructions.md`、`AGENT_MEMORY.md`、`TASK.md`、`.ai-agents/` 与 GitHub Issues，在本地执行代码生成、测试、提交与记忆回写；并可通过 `.vscode/mcp.json`（或本地脚本）按需调用云端 Dify Agent。

## 核心协同文件

| 文件 / 目录 | 作用 |
| :--- | :--- |
| `.github/copilot-instructions.md` | GitHub Copilot 全局工作规范、安全红线与跨端协同协议 |
| `AGENT_MEMORY.md` | 跨设备、跨平台开发记忆与状态日志（所有端开工前先读取） |
| `TASK.md` | 总控 Agent 向本地 Copilot 派发的结构化开发任务书 |
| `.vscode/mcp.json` | 本地 VS Code Copilot 连接云端 Dify Agent 的 MCP 配置模板（不含明文密钥） |
| `.ai-agents/registry.json` | 云端与本地所有 Agent 的能力注册表（无密钥元信息，供 Copilot 与总控共同读取） |
