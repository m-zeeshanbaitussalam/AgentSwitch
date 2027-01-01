"""Command-line interface for AgentSwitch."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import build_handoff, discover_sessions, search_sessions


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agentswitch", description="Discover, search, and hand off AI coding agent sessions.")
    parser.add_argument("--version", action="version", version=f"agentswitch {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    ls_p = sub.add_parser("list", help="List discovered sessions")
    ls_p.add_argument("-q", "--query", default="")
    ls_p.add_argument("-n", "--limit", type=int, default=20)
    ls_p.add_argument("--json", action="store_true")

    ho_p = sub.add_parser("handoff", help="Generate a Markdown handoff brief for a session ID")
    ho_p.add_argument("session_id")
    ho_p.add_argument("-o", "--output", help="Write brief to a file")

    sub.add_parser("stats", help="Show session counts and estimated tokens by agent")

    args = parser.parse_args(argv)
    sessions = discover_sessions()

    if args.cmd == "list":
        filtered = search_sessions(sessions, args.query)[: args.limit]
        if args.json:
            sys.stdout.write(json.dumps([s.to_dict() for s in filtered], indent=2) + "\n")
            return 0
        if not filtered:
            print("No matching sessions found.")
            return 0
        for s in filtered:
            print(f"[{s.agent:11s}] {s.updated_iso} | ~{s.approx_tokens:7d} tok | {s.session_id} | {s.preview[:60]}")
        return 0

    if args.cmd == "stats":
        buckets: dict[str, dict[str, int]] = {}
        for s in sessions:
            b = buckets.setdefault(s.agent, {"count": 0, "tokens": 0})
            b["count"] += 1
            b["tokens"] += s.approx_tokens
        print(json.dumps(buckets, indent=2))
        return 0

    if args.cmd == "handoff":
        matches = [s for s in sessions if args.session_id.lower() in s.session_id.lower()]
        if not matches:
            sys.stderr.write(f"Session not found: {args.session_id}\n")
            return 1
        brief = build_handoff(matches[0])
        if args.output:
            Path(args.output).write_text(brief, encoding="utf-8")
        else:
            sys.stdout.write(brief + "\n")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
