#!/usr/bin/env python3
"""
Cross-device anti-conflict Git sync helper for MingkaiW/agent-orchestration.
Automatically performs:
1. Ensure local git rerere & rebase.autoStash & pull.rebase are enabled.
2. git pull --rebase --autostash origin main (preserving local uncommitted edits).
3. Safe append to AGENT_MEMORY.md / COPILOT_LOG.md with device-tag + pull-rebase-push retry.
"""

import argparse
import datetime
import os
import platform
import socket
import subprocess
import sys


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def run_git(args: list[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", REPO_ROOT, *args],
        text=True,
        capture_output=True,
        check=check,
    )


def ensure_git_config() -> None:
    configs = [
        ("pull.rebase", "true"),
        ("rebase.autoStash", "true"),
        ("rerere.enabled", "true"),
    ]
    for k, v in configs:
        run_git(["config", "--local", k, v], check=False)


def sync_pull() -> dict:
    ensure_git_config()
    res = run_git(["pull", "--rebase", "--autostash", "origin", "main"], check=False)
    if res.returncode != 0:
        # Abort broken rebase if any, report cleanly
        run_git(["rebase", "--abort"], check=False)
        return {
            "ok": False,
            "step": "pull --rebase --autostash",
            "stdout": res.stdout,
            "stderr": res.stderr,
        }
    return {"ok": True, "stdout": res.stdout.strip()}


def append_entry(target_rel: str, device: str, summary: str, status: str = "") -> str:
    full_path = os.path.join(REPO_ROOT, target_rel)
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    block = f"\n- **[{ts}] {device}**：\n"
    for line in summary.strip().splitlines():
        block += f"  - {line.strip()}\n"
    if status.strip():
        block += f"  - **状态**：{status.strip()}\n"
    with open(full_path, "a", encoding="utf-8") as f:
        f.write(block)
    return block


def build_log_summary(log_text: str, user: str, conversation_id: str) -> str:
    lines = [log_text.strip()]
    lines.append(f"咨询上下文：user={user.strip()}, conversation_id={conversation_id.strip()}")
    return "\n".join(lines)


def cmd_pre_work(args) -> int:
    out = sync_pull()
    print(out)
    return 0 if out["ok"] else 1


def cmd_post_work(args) -> int:
    ensure_git_config()
    device = args.device or f"VS Code Copilot @ {socket.gethostname()} ({platform.system()})"

    # 1. Pull latest before editing shared append-only logs
    pre = sync_pull()
    if not pre["ok"]:
        print({"error": "pre-pull failed", "detail": pre})
        return 1

    # 2. Append log entry
    if args.memory:
        append_entry("AGENT_MEMORY.md", device, args.memory, args.status or "已完成")
    if args.log:
        if not args.user.strip() or not args.conversation_id.strip():
            print(
                {
                    "error": "missing required context for --log",
                    "detail": "please provide both --user and --conversation-id when using --log",
                }
            )
            return 1
        append_entry(
            "COPILOT_LOG.md",
            device,
            build_log_summary(args.log, args.user, args.conversation_id),
            args.status or "已同步",
        )

    # 3. Stage changes
    if args.add_all:
        run_git(["add", "-A"], check=True)
    else:
        for p in ("AGENT_MEMORY.md", "COPILOT_LOG.md"):
            if os.path.exists(os.path.join(REPO_ROOT, p)):
                run_git(["add", p], check=False)

    # Check if anything staged
    diff_res = run_git(["diff", "--cached", "--quiet"], check=False)
    if diff_res.returncode != 0:
        msg = args.message or f"sync({device}): update shared memory/log"
        run_git(["commit", "-m", msg], check=True)

    # 4. Pull-rebase again then push (handles concurrent cloud/other-device commits)
    for attempt in range(2):
        post_pull = sync_pull()
        if not post_pull["ok"]:
            print({"error": "post-commit pull --rebase failed", "detail": post_pull})
            return 1
        push_res = run_git(["push", "origin", "main"], check=False)
        if push_res.returncode == 0:
            print({"ok": True, "device": device, "attempt": attempt + 1, "stdout": push_res.stdout.strip()})
            return 0
    print({"error": "push failed after retry", "stderr": push_res.stderr})
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Anti-conflict sync helper for multi-device VS Code Copilot")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("pre-work", help="Configure local git anti-conflict settings and pull --rebase --autostash")

    p_post = sub.add_parser("post-work", help="Safely append memory/log with device tag, rebase, and push")
    p_post.add_argument("--device", default="", help="Device label, e.g. 'VS Code Copilot @ MacBook'")
    p_post.add_argument("--memory", default="", help="Entry to append to AGENT_MEMORY.md")
    p_post.add_argument("--log", default="", help="Entry to append to COPILOT_LOG.md")
    p_post.add_argument("--user", default="", help="Dify conversation user, required when using --log")
    p_post.add_argument(
        "--conversation-id",
        default="",
        help="Dify conversation_id, required when using --log",
    )
    p_post.add_argument("--status", default="", help="Verification/sync status")
    p_post.add_argument("--message", default="", help="Commit message")
    p_post.add_argument("--add-all", action="store_true", help="Stage all working tree changes before commit")

    args = parser.parse_args()
    if args.cmd == "pre-work":
        return cmd_pre_work(args)
    return cmd_post_work(args)


if __name__ == "__main__":
    sys.exit(main())
