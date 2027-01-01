"""AgentSwitch — Universal AI Coding Agent Session Resumer & Handoff CLI."""

__version__ = "1.0.0"

from .core import SessionInfo, build_handoff, discover_sessions, search_sessions

__all__ = ["SessionInfo", "build_handoff", "discover_sessions", "search_sessions", "__version__"]
