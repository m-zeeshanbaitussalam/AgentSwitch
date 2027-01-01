# AgentSwitch

**Universal AI coding agent session discovery, fuzzy search, token stats, and cross-agent handoff CLI.**

Built 100% clean-room under the MIT License by **[m-zeeshanbaitussalam](https://github.com/m-zeeshanbaitussalam)**.

---

## Features

- **Zero runtime dependencies** — pure Python 3.10+ stdlib (Windows, Linux, macOS).
- **Multi-Agent Auto-Discovery** — scans local session stores for Antigravity, Claude Code, Codex, Cursor, and Gemini CLI.
- **Multi-Term Search** — filter sessions by agent name, ID, path, or message preview.
- **Token & Activity Stats** — quick per-agent counts and approximate token usage (`agentswitch stats`).
- **One-Command Handoff Brief** — exports a clean Markdown context brief (`agentswitch handoff <id>`) so you can seamlessly switch agents when limits hit.

## Quick Start

```bash
pip install -e .
agentswitch list
agentswitch list -q "stm32"
agentswitch stats
agentswitch handoff <session-id> -o handoff.md
```

## Run Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — © 2027 Muhammad Zeeshan (`m-zeeshanbaitussalam`).
