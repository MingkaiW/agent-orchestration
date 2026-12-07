#!/usr/bin/env python3
"""
Cross-platform installer to register `dify-subagents-bridge` into Copilot or VS Code
User-level global MCP configuration (and optional User instructions), so Copilot keeps full access
to Cloud Dify Sub-Agents & shared context even when opening a single sub-project
folder (e.g. PINN / Medical project / Symplectic ML) instead of research.code-workspace.

Zero third-party dependencies (Python 3.10+ stdlib only).
"""

import argparse
import json
import os
import platform
import shutil
import sys
from pathlib import Path


def detect_vscode_user_dir(insiders: bool = False) -> Path:
    app_name = "Code - Insiders" if insiders else "Code"
    sys_name = platform.system()
    home = Path.home()
    if sys_name == "Windows":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return Path(appdata) / app_name / "User"
        return home / "AppData" / "Roaming" / app_name / "User"
    if sys_name == "Darwin":
        return home / "Library" / "Application Support" / app_name / "User"
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg) if xdg else (home / ".config")
    return base / app_name / "User"


def detect_copilot_home() -> Path:
    configured = os.environ.get("COPILOT_HOME")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".copilot"


def strip_json_comments(text: str) -> str:
    """Strip // line comments and /* */ block comments outside JSON strings."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_str = False
    esc = False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            i += 1
        else:
            if ch == '"':
                in_str = True
                out.append(ch)
                i += 1
            elif ch == "/" and i + 1 < n and text[i + 1] == "/":
                while i < n and text[i] != "\n":
                    i += 1
            elif ch == "/" and i + 1 < n and text[i + 1] == "*":
                i += 2
                while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                    i += 1
                i += 2
            else:
                out.append(ch)
                i += 1
    return "".join(out)


def load_json_lenient(path: Path) -> dict:
    if not path.exists():
        return {}
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {}
    cleaned = strip_json_comments(raw)
    return json.loads(cleaned)


def ensure_input(inputs: list[dict], item: dict) -> None:
    for idx, existing in enumerate(inputs):
        if isinstance(existing, dict) and existing.get("id") == item["id"]:
            inputs[idx] = item
            return
    inputs.append(item)


def build_global_instructions_text(repo_root: Path, sync_script: Path) -> str:
    return f"""---
applyTo: '**'
---

# 跨平台多 Agent 全局协同补充规则（User-Level）

无论当前 VS Code 打开的是多根工作区（如 `research.code-workspace`）还是单个项目文件夹（如 `PINN`、`Medical project`、`Symplectic ML`），当用户需要跨平台协同、参考云端 Dify 结论或同步实验/开发进展时，遵循以下规则：

1. **共享记忆中枢绝对路径**：`{repo_root}`
2. **多设备与跨端防冲突同步**：
   - 开工前或需要回读云端总控任务/记录时，先运行：
     `{sys.executable} "{sync_script}" pre-work`
   - 也可直接调用全局 MCP 工具 `read_shared_context`（无需手动切换目录），读取 `AGENT_MEMORY.md`、`COPILOT_LOG.md`、`TASK.md` 与 `.ai-agents/registry.json`。
3. **让 Dify 子 Agent 感知本地代码与实验结果**：
   - 云端 Dify 子 Agent 无法直接读取本地文件夹。向 `subagent_1`（`medical program`）或 `subagent_2`（`Thurston Geometry × AI`）发起咨询或要求其根据实验结果/代码调整方案时，请直接将**实验指标汇总、关键报错/超参对比、核心代码片段或差异摘要**作为 `ask_dify_agent` 的上下文传入。
4. **回写进度与跨端同步**：
   - 完成重要实验或关键代码修改后，使用 `post-work` 将摘要追加到中枢仓库并推送：
     `{sys.executable} "{sync_script}" post-work --log "摘要..." --memory "里程碑..."`
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install dify-subagents-bridge into global MCP configuration"
    )
    parser.add_argument("--insiders", action="store_true", help="Target VS Code Insiders")
    parser.add_argument(
        "--copilot-global",
        action="store_true",
        help="Write Copilot-native ~/.copilot/mcp-config.json instead of legacy VS Code mcp.json",
    )
    parser.add_argument(
        "--python",
        default=sys.executable,
        help="Python executable path for running dify_mcp_bridge.py (defaults to current interpreter)",
    )
    parser.add_argument(
        "--use-env-vars",
        action="store_true",
        help="Read API keys from OS env (${env:DIFY_SUBAGENT_*_API_KEY}) instead of VS Code ${input:...} prompts",
    )
    parser.add_argument(
        "--with-user-instructions",
        action="store_true",
        help="Also install User-level Copilot instructions pointing to this agent-orchestration hub",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print target paths and JSON without modifying files",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    bridge_script = repo_root / ".ai-agents" / "dify_mcp_bridge.py"
    sync_script = repo_root / ".ai-agents" / "sync_safe.py"
    if not bridge_script.is_file():
        print(f"Error: {bridge_script} not found.", file=sys.stderr)
        return 1

    user_dir = detect_copilot_home() if args.copilot_global else detect_vscode_user_dir(args.insiders)
    mcp_path = user_dir / ("mcp-config.json" if args.copilot_global else "mcp.json")

    try:
        cfg = load_json_lenient(mcp_path)
    except Exception as e:
        print(f"Error parsing existing {mcp_path}: {e}", file=sys.stderr)
        return 1

    if not isinstance(cfg, dict):
        cfg = {}

    server_section = "mcpServers" if args.copilot_global else "servers"
    servers = cfg.setdefault(server_section, {})
    if args.use_env_vars:
        key_1_ref = "${DIFY_SUBAGENT_1_API_KEY}" if args.copilot_global else "${env:DIFY_SUBAGENT_1_API_KEY}"
        key_2_ref = "${DIFY_SUBAGENT_2_API_KEY}" if args.copilot_global else "${env:DIFY_SUBAGENT_2_API_KEY}"
        env_block = {
            "DIFY_BASE_URL": "https://api.dify.ai/v1",
            "DIFY_SUBAGENT_1_API_KEY": key_1_ref,
            "DIFY_SUBAGENT_2_API_KEY": key_2_ref,
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
        }
    elif args.copilot_global:
        raise SystemExit(
            "Copilot-native configuration does not support ${input:...}; pass --use-env-vars."
        )
    else:
        inputs = cfg.setdefault("inputs", [])
        ensure_input(inputs, {
            "type": "promptString",
            "id": "dify_subagent_1_api_key",
            "description": "Dify Sub-Agent 1 (medical program) API Key",
            "password": True,
        })
        ensure_input(inputs, {
            "type": "promptString",
            "id": "dify_subagent_2_api_key",
            "description": "Dify Sub-Agent 2 (Thurston Geometry x AI) API Key",
            "password": True,
        })
        env_block = {
            "DIFY_BASE_URL": "https://api.dify.ai/v1",
            "DIFY_SUBAGENT_1_API_KEY": "${input:dify_subagent_1_api_key}",
            "DIFY_SUBAGENT_2_API_KEY": "${input:dify_subagent_2_api_key}",
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
        }

    servers["dify-subagents-bridge"] = {
        "type": "stdio",
        "command": args.python,
        "args": [str(bridge_script)],
        "env": env_block,
    }
    if args.copilot_global:
        servers["dify-subagents-bridge"]["tools"] = ["*"]

    prompts_dir = detect_vscode_user_dir(args.insiders) / "prompts"
    inst_path = prompts_dir / "dify-orchestration-global.instructions.md"

    if args.dry_run:
        print(f"[DRY-RUN] Target MCP config: {mcp_path}")
        print(json.dumps(cfg, ensure_ascii=False, indent=2))
        if args.with_user_instructions:
            print(f"\n[DRY-RUN] Target instructions: {inst_path}")
            print(build_global_instructions_text(repo_root, sync_script))
        return 0

    user_dir.mkdir(parents=True, exist_ok=True)
    if mcp_path.exists():
        backup = mcp_path.with_suffix(mcp_path.suffix + ".bak")
        shutil.copy2(mcp_path, backup)
        print(f"Backed up existing MCP config -> {backup}")

    mcp_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Updated global MCP config: {mcp_path}")

    if args.with_user_instructions:
        prompts_dir.mkdir(parents=True, exist_ok=True)
        inst_path.write_text(
            build_global_instructions_text(repo_root, sync_script),
            encoding="utf-8",
        )
        print(f"Installed User-level Copilot instructions: {inst_path}")

    print("Done. Restart the host that launches Copilot to activate the configuration.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
