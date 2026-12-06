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
