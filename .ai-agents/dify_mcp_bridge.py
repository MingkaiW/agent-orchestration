#!/usr/bin/env python3
"""
Local stdio MCP Server bridging VS Code GitHub Copilot (or any MCP Client)
with Cloud Dify Sub-Agents (Agent App streaming SSE + conversation history + GitHub sync).

Zero third-party dependencies (Python 3.10+ stdlib only).
Implements MCP JSON-RPC 2.0 over stdio (Content-Length framing AND newline-delimited JSON fallback).
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


PROTOCOL_VERSIONS = ["2025-03-26", "2024-11-05", "2024-10-07"]
SERVER_INFO = {
    "name": "dify-orchestration-mcp-bridge",
    "version": "1.0.0",
}

DEFAULT_BASE_URL = os.environ.get("DIFY_BASE_URL", "https://api.dify.ai/v1").rstrip("/")


def get_agent_configs() -> dict[str, dict[str, Any]]:
    return {
        "subagent_1": {
            "alias": "medical_program",
            "display_name": "medical program",
            "api_key_env": "DIFY_SUBAGENT_1_API_KEY",
            "role": "OCT医学影像算法与研究设计助手（2D/2.5D/3D OCT biomarker预测/分类、患者状态预测、度量学习与无泄漏验证规划）",
        },
        "subagent_2": {
            "alias": "thurston_geometry_ai",
            "display_name": "Thurston Geometry × AI",
            "api_key_env": "DIFY_SUBAGENT_2_API_KEY",
            "role": "Thurston Geometry × AI 学术科研助手（research assistant：面向全领域跨模态任务与数据集，系统性分析、筛选并验证七种非欧 Thurston 几何模型相对并行 Euclidean 模型的统计显著正提升，结合严格微分几何验证、L0–L2 多保真预筛与文献核验）",
        },
    }


def _dify_headers(api_key: str, accept: str = "application/json") -> dict[str, str]:
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": accept,
    }


def dify_request_json(
    path: str,
    api_key: str,
    method: str = "GET",
    payload: dict | None = None,
    timeout: int = 120,
) -> tuple[int, dict]:
    url = f"{DEFAULT_BASE_URL}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=_dify_headers(api_key), method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(body) if body.strip() else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        try:
            detail = json.loads(err_body)
        except Exception:
            detail = {"raw": err_body}
        return e.code, {"error": True, "status": e.code, "detail": detail}
    except Exception as e:
        return 0, {"error": True, "detail": str(e)}


def dify_request_sse(path: str, api_key: str, payload: dict, timeout: int = 180) -> tuple[int, dict]:
    url = f"{DEFAULT_BASE_URL}{path}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers=_dify_headers(api_key, accept="text/event-stream"),
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            chunks: list[str] = []
            final_msg: str | None = None
            conversation_id: str | None = None
            message_id: str | None = None
            thoughts: list[dict] = []
            metadata: dict | None = None
            error_ev: dict | None = None

            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line or not line.startswith("data:"):
                    continue
                data_str = line[5:].strip()
                if not data_str or data_str == "[DONE]":
                    continue
                try:
                    ev = json.loads(data_str)
                except json.JSONDecodeError:
                    continue

                ev_name = ev.get("event")
                conversation_id = ev.get("conversation_id") or conversation_id
                message_id = ev.get("message_id") or message_id

                if ev_name in ("agent_message", "message"):
                    ans = ev.get("answer")
                    if isinstance(ans, str):
                        if ev_name == "message":
                            final_msg = ans
                        else:
                            chunks.append(ans)
                elif ev_name == "agent_thought":
                    t = ev.get("thought") or ""
                    tool = ev.get("tool") or ""
                    obs = ev.get("observation") or ""
                    if t or tool or obs:
                        thoughts.append({
                            "thought": t,
                            "tool": tool,
                            "tool_input": ev.get("tool_input"),
                            "observation": obs[:500] if isinstance(obs, str) else obs,
                        })
                elif ev_name == "message_end":
                    metadata = ev.get("metadata")
                elif ev_name == "error":
                    error_ev = ev

            answer = final_msg if final_msg is not None else "".join(chunks)
            out: dict[str, Any] = {
                "conversation_id": conversation_id,
                "message_id": message_id,
                "answer": answer,
            }
            if thoughts:
                out["agent_thoughts"] = thoughts
            if metadata is not None:
                out["metadata"] = metadata
            if error_ev:
                out["error"] = True
                out["detail"] = error_ev
                return 500, out
            return resp.status, out
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        try:
            detail = json.loads(err_body)
        except Exception:
            detail = {"raw": err_body}
        return e.code, {"error": True, "status": e.code, "detail": detail}
    except Exception as e:
        return 0, {"error": True, "detail": str(e)}


def resolve_agent(agent_id: str) -> tuple[dict[str, Any] | None, str | None, str | None]:
    cfgs = get_agent_configs()
    normalized = agent_id.strip().lower()
    alias_map = {
        "subagent_1": "subagent_1",
        "1": "subagent_1",
        "medical": "subagent_1",
        "medical_program": "subagent_1",
        "medical program": "subagent_1",
        "subagent_2": "subagent_2",
        "2": "subagent_2",
        "thurston": "subagent_2",
        "thurston_geometry_ai": "subagent_2",
        "physics": "subagent_2",
        "physics literature review": "subagent_2",
    }
    key = alias_map.get(normalized)
    if not key or key not in cfgs:
        return None, None, f"Unknown agent '{agent_id}'. Valid values: subagent_1 (medical_program), subagent_2 (thurston_geometry_ai)."
    cfg = cfgs[key]
    api_key = os.environ.get(cfg["api_key_env"], "").strip()
    if not api_key:
        return cfg, None, f"Missing API key env var '{cfg['api_key_env']}'. Set it via VS Code MCP input prompt or system environment."
    return cfg, api_key, None


def tool_list_dify_agents(_args: dict[str, Any]) -> dict[str, Any]:
    cfgs = get_agent_configs()
    items = []
    for k, v in cfgs.items():
        has_key = bool(os.environ.get(v["api_key_env"], "").strip())
        item = {
            "agent_id": k,
            "alias": v["alias"],
            "display_name": v["display_name"],
            "role": v["role"],
            "api_key_configured": has_key,
        }
        if has_key:
            st, info = dify_request_json("/info", os.environ[v["api_key_env"]].strip(), method="GET", timeout=15)
            if 200 <= st < 300:
                item["live_dify_info"] = info
        items.append(item)
    return {"base_url": DEFAULT_BASE_URL, "agents": items}


def tool_ask_dify_agent(args: dict[str, Any]) -> dict[str, Any]:
    agent_id = str(args.get("agent_id", "")).strip()
    query = str(args.get("query", "")).strip()
    user = str(args.get("user", "vscode-copilot") or "vscode-copilot").strip()
    conversation_id = str(args.get("conversation_id", "")).strip()
    inputs = args.get("inputs") if isinstance(args.get("inputs"), dict) else {}

    if not query:
        return {"error": True, "message": "'query' is required."}

    cfg, api_key, err = resolve_agent(agent_id)
    if err or not api_key or not cfg:
        return {"error": True, "message": err}

    payload: dict[str, Any] = {
        "inputs": inputs,
        "query": query,
        "response_mode": "streaming",
        "user": user,
    }
    if conversation_id:
        payload["conversation_id"] = conversation_id

    st, res = dify_request_sse("/chat-messages", api_key, payload=payload)
    if st == 400 and isinstance(res.get("detail"), dict) and "blocking" in json.dumps(res["detail"]).lower():
        payload["response_mode"] = "blocking"
        st, res = dify_request_json("/chat-messages", api_key, method="POST", payload=payload)

    return {
        "status": st,
        "agent_id": agent_id,
        "agent_name": cfg["display_name"],
        "user": user,
        "result": res,
    }


def tool_list_dify_conversations(args: dict[str, Any]) -> dict[str, Any]:
    agent_id = str(args.get("agent_id", "")).strip()
    user = str(args.get("user", "orchestrator-agent") or "orchestrator-agent").strip()
    limit = int(args.get("limit", 20) or 20)
    cfg, api_key, err = resolve_agent(agent_id)
    if err or not api_key or not cfg:
        return {"error": True, "message": err}
    qs = urllib.parse.urlencode({"user": user, "limit": min(max(limit, 1), 100)})
    st, res = dify_request_json(f"/conversations?{qs}", api_key, method="GET")
    return {"status": st, "agent_name": cfg["display_name"], "user": user, "result": res}


def tool_get_dify_messages(args: dict[str, Any]) -> dict[str, Any]:
    agent_id = str(args.get("agent_id", "")).strip()
    conversation_id = str(args.get("conversation_id", "")).strip()
    user = str(args.get("user", "orchestrator-agent") or "orchestrator-agent").strip()
    limit = int(args.get("limit", 50) or 50)
    if not conversation_id:
        return {"error": True, "message": "'conversation_id' is required."}
    cfg, api_key, err = resolve_agent(agent_id)
    if err or not api_key or not cfg:
        return {"error": True, "message": err}
    qs = urllib.parse.urlencode({
        "user": user,
        "conversation_id": conversation_id,
        "limit": min(max(limit, 1), 100),
    })
    st, res = dify_request_json(f"/messages?{qs}", api_key, method="GET")
    return {"status": st, "agent_name": cfg["display_name"], "user": user, "result": res}


def tool_read_shared_context(args: dict[str, Any]) -> dict[str, Any]:
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    rel_paths = args.get("paths") or [
        "AGENT_MEMORY.md",
        "COPILOT_LOG.md",
        "TASK.md",
        ".ai-agents/registry.json",
        ".github/copilot-instructions.md",
    ]
    out: dict[str, Any] = {"repo_root": repo_root, "files": {}}
    for rel in rel_paths:
        safe_rel = os.path.normpath(str(rel)).lstrip("/\\")
        full = os.path.abspath(os.path.join(repo_root, safe_rel))
        if not full.startswith(repo_root):
            out["files"][safe_rel] = {"error": "Path escapes repo root"}
            continue
        if os.path.isfile(full):
            with open(full, "r", encoding="utf-8", errors="replace") as f:
                out["files"][safe_rel] = {"exists": True, "content": f.read()}
        else:
            out["files"][safe_rel] = {"exists": False}
    return out


TOOLS = [
    {
        "name": "list_dify_agents",
        "description": "List available Cloud Dify Sub-Agents (subagent_1: medical program; subagent_2: Thurston Geometry × AI), their capabilities, and live Dify /info metadata.",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "ask_dify_agent",
        "description": "Send a query directly to a Cloud Dify Sub-Agent (supports Dify Agent App streaming SSE automatically). Use subagent_1 for OCT medical imaging / biomarker DL tasks, or subagent_2 for Thurston Geometry × AI research verification.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "agent_id": {
                    "type": "string",
                    "description": "Target agent: 'subagent_1' (medical_program) or 'subagent_2' (thurston_geometry_ai)",
                },
                "query": {
                    "type": "string",
                    "description": "Prompt or question for the Dify sub-agent",
                },
                "conversation_id": {
                    "type": "string",
                    "description": "Optional Dify conversation_id to continue an existing conversation",
                },
                "user": {
                    "type": "string",
                    "description": "Dify user namespace (default: 'vscode-copilot'; use 'orchestrator-agent' to inspect/continue orchestrator sessions)",
                },
                "inputs": {
                    "type": "object",
                    "description": "Optional Dify inputs dictionary",
                },
            },
            "required": ["agent_id", "query"],
        },
    },
    {
        "name": "list_dify_conversations",
        "description": "List conversation history sessions on a Cloud Dify Sub-Agent for a given user namespace (e.g. 'orchestrator-agent', 'vscode-copilot', or any shared user id).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "agent_id": {"type": "string"},
                "user": {"type": "string", "default": "orchestrator-agent"},
                "limit": {"type": "integer", "default": 20},
            },
            "required": ["agent_id"],
        },
    },
    {
        "name": "get_dify_messages",
        "description": "Read historical messages of a specific Dify conversation_id so Copilot can inspect prior Dify Sub-Agent discussions and conclusions.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "agent_id": {"type": "string"},
                "conversation_id": {"type": "string"},
                "user": {"type": "string", "default": "orchestrator-agent"},
                "limit": {"type": "integer", "default": 50},
            },
            "required": ["agent_id", "conversation_id"],
        },
    },
    {
        "name": "read_shared_context",
        "description": "Read local cross-platform shared files (AGENT_MEMORY.md, TASK.md, .ai-agents/registry.json, .github/copilot-instructions.md).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "paths": {
                    "type": "array",
                    "items": {"type": "string"},
                }
            },
        },
    },
]

TOOL_HANDLERS = {
    "list_dify_agents": tool_list_dify_agents,
    "ask_dify_agent": tool_ask_dify_agent,
    "list_dify_conversations": tool_list_dify_conversations,
    "get_dify_messages": tool_get_dify_messages,
    "read_shared_context": tool_read_shared_context,
}


def read_mcp_message() -> tuple[dict | None, str]:
    """
    Supports both Content-Length framed messages (LSP-style) and newline-delimited JSON (MCP 2024-11-05+ stdio).
    Returns (message_dict, framing_mode).
    """
    stdin = sys.stdin.buffer
    while True:
        line = stdin.readline()
        if not line:
            return None, "ndjson"
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(b"{"):
            return json.loads(stripped.decode("utf-8")), "ndjson"
        if line.lower().startswith(b"content-length:"):
            length = int(line.split(b":", 1)[1].strip())
            while True:
                hdr = stdin.readline()
                if not hdr or hdr in (b"\r\n", b"\n"):
                    break
            body = stdin.read(length)
            return json.loads(body.decode("utf-8")), "lsp"


def write_mcp_message(msg: dict, framing: str) -> None:
    raw = json.dumps(msg, ensure_ascii=False).encode("utf-8")
    stdout = sys.stdout.buffer
    if framing == "lsp":
        header = f"Content-Length: {len(raw)}\r\n\r\n".encode("ascii")
        stdout.write(header + raw)
    else:
        stdout.write(raw + b"\n")
    stdout.flush()


def handle_request(req: dict) -> dict | None:
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "initialize":
        client_ver = params.get("protocolVersion")
        ver = client_ver if client_ver in PROTOCOL_VERSIONS else "2024-11-05"
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": ver,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "resources": {"subscribe": False, "listChanged": False},
                },
                "serverInfo": SERVER_INFO,
            },
        }

    if method.startswith("notifications/"):
        return None

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        name = params.get("name", "")
        args = params.get("arguments") or {}
        handler = TOOL_HANDLERS.get(name)
        if not handler:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {name}"},
            }
        try:
            data = handler(args)
            is_err = bool(isinstance(data, dict) and data.get("error"))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=2)}],
                    "isError": is_err,
                },
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": True, "message": str(e)}, ensure_ascii=False)}],
                    "isError": True,
                },
            }

    if method == "resources/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "resources": [
                    {
                        "uri": "dify://agents/registry",
                        "name": "Dify Sub-Agents Registry",
                        "mimeType": "application/json",
                        "description": "Capability metadata for all Dify Sub-Agents",
                    }
                ]
            },
        }

    if method == "resources/read":
        uri = params.get("uri", "")
        if uri == "dify://agents/registry":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "contents": [
                        {
                            "uri": uri,
                            "mimeType": "application/json",
                            "text": json.dumps(get_agent_configs(), ensure_ascii=False, indent=2),
                        }
                    ]
                },
            }
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": f"Unknown resource: {uri}"}}

    if req_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    while True:
        try:
            req, framing = read_mcp_message()
            if req is None:
                break
            resp = handle_request(req)
            if resp is not None:
                write_mcp_message(resp, framing)
        except Exception as e:
            sys.stderr.write(f"[dify_mcp_bridge] error: {e}\n")
            sys.stderr.flush()


if __name__ == "__main__":
    main()
