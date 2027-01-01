"""Session discovery, search, statistics, and handoff bundle generation."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class SessionInfo:
    agent: str
    session_id: str
    path: str
    size_bytes: int
    approx_tokens: int
    updated_iso: str
    preview: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _default_roots(home: Path) -> list[tuple[str, Path]]:
    return [
        ("antigravity", home / ".gemini" / "antigravity" / "brain"),
        ("claude", home / ".claude" / "projects"),
        ("codex", home / ".codex" / "sessions"),
        ("cursor", home / ".cursor" / "chats"),
        ("gemini-cli", home / ".gemini" / "tmp"),
    ]


def _extract_preview(path: Path) -> str:
    try:
        raw = path.read_text(encoding="utf-8", errors="ignore")[:8192]
    except OSError:
        return ""
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            continue
        if path.suffix == ".jsonl":
            try:
                obj = json.loads(s)
                for key in ("content", "text", "prompt", "message"):
                    val = obj.get(key)
                    if isinstance(val, str) and val.strip():
                        return val.strip().replace("\n", " ")[:120]
            except json.JSONDecodeError:
                pass
        return s.replace("\n", " ")[:120]
    return ""


def discover_sessions(
    roots: list[tuple[str, Path]] | None = None,
    max_per_agent: int = 50,
) -> list[SessionInfo]:
    """Scan local agent session directories and return SessionInfo items sorted by recency."""
    scan_roots = roots if roots is not None else _default_roots(Path.home())
    sessions: list[SessionInfo] = []
    exts = {".jsonl", ".json", ".md"}

    for agent, root in scan_roots:
        if not root.exists():
            continue
        found = 0
        for dirpath, _, files in os.walk(root):
            for fname in files:
                p = Path(dirpath) / fname
                if p.suffix.lower() not in exts:
                    continue
                if fname in {"transcript_full.jsonl", "read.json"}:
                    continue
                try:
                    st = p.stat()
                except OSError:
                    continue
                updated = datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat(timespec="seconds")
                sid = p.parent.name if fname == "transcript.jsonl" else p.stem
                sessions.append(
                    SessionInfo(
                        agent=agent,
                        session_id=sid,
                        path=str(p),
                        size_bytes=st.st_size,
                        approx_tokens=max(1, st.st_size // 4),
                        updated_iso=updated,
                        preview=_extract_preview(p),
                    )
                )
                found += 1
                if found >= max_per_agent:
                    break
            if found >= max_per_agent:
                break

    sessions.sort(key=lambda s: s.updated_iso, reverse=True)
    return sessions


def search_sessions(sessions: list[SessionInfo], query: str) -> list[SessionInfo]:
    """Case-insensitive multi-term search across agent, session_id, path, and preview."""
    terms = [t.lower() for t in query.split() if t.strip()]
    if not terms:
        return list(sessions)
    out = []
    for s in sessions:
        hay = f"{s.agent} {s.session_id} {s.path} {s.preview}".lower()
        if all(t in hay for t in terms):
            out.append(s)
    return out


def build_handoff(session: SessionInfo, max_lines: int = 40) -> str:
    """Create a portable Markdown handoff brief for pasting into another coding agent."""
    p = Path(session.path)
    snippets: list[str] = []
    if p.exists():
        lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()[-max_lines:]
        for line in lines:
            s = line.strip()
            if not s:
                continue
            if p.suffix == ".jsonl":
                try:
                    obj = json.loads(s)
                    role = str(obj.get("source") or obj.get("role") or "msg")
                    content = obj.get("content") or obj.get("text") or obj.get("prompt")
                    if isinstance(content, str) and content.strip():
                        snippets.append(f"- **[{role}]** {content.strip()[:280].replace(chr(10), ' ')}")
                    continue
                except json.JSONDecodeError:
                    pass
            snippets.append(f"- {s[:280]}")

    body = "\n".join(snippets[-20:]) if snippets else "_No transcript excerpt available._"
    return (
        f"# AgentSwitch Handoff Brief\n\n"
        f"- **Source Agent:** `{session.agent}`\n"
        f"- **Session ID:** `{session.session_id}`\n"
        f"- **Last Updated:** `{session.updated_iso}`\n"
        f"- **Estimated Tokens:** ~{session.approx_tokens:,}\n"
        f"- **File:** `{session.path}`\n\n"
        f"## Recent Context\n\n{body}\n\n"
        f"## Next Action\n\nContinue seamlessly from the context above without repeating completed work.\n"
    )
