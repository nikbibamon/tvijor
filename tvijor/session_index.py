"""List local Claude Code and Codex session files without reading transcripts."""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


DEFAULT_LIMIT = 100
MAX_LIMIT = 1_000


@dataclass(frozen=True)
class SessionRecord:
    agent: str
    session_id: str
    project: str
    source_path: str
    modified_at: str


def default_roots() -> dict[str, Path]:
    """Return only the known per-user native session directories."""
    home = Path.home()
    return {
        "claude-code": home / ".claude" / "projects",
        "codex": home / ".codex" / "sessions",
    }


def _session_agent(name: str) -> str | None:
    if name.startswith("rollout-") and name.endswith(".jsonl"):
        return "codex"
    if name.endswith(".jsonl") and len(name) > len(".jsonl"):
        return "claude-code"
    return None


def _walk_files(root: Path) -> Iterable[Path]:
    """Walk one explicitly configured session root without following symlinks."""
    if root.is_symlink() or not root.is_dir():
        return

    stack = [root]
    while stack:
        directory = stack.pop()
        try:
            entries = sorted(os.scandir(directory), key=lambda entry: entry.name)
        except OSError:
            continue

        for entry in entries:
            try:
                if entry.is_dir(follow_symlinks=False):
                    stack.append(Path(entry.path))
                elif entry.is_file(follow_symlinks=False):
                    yield Path(entry.path)
            except OSError:
                continue


def scan_sessions(roots: dict[str, Path] | None = None) -> list[SessionRecord]:
    """Collect session metadata from known filename patterns and filesystem times."""
    configured_roots = default_roots() if roots is None else roots
    sessions: list[SessionRecord] = []

    for configured_agent, root in configured_roots.items():
        for path in _walk_files(Path(root).expanduser()):
            detected_agent = _session_agent(path.name)
            if detected_agent is None or detected_agent != configured_agent:
                continue
            try:
                modified_at = datetime.fromtimestamp(
                    path.stat(follow_symlinks=False).st_mtime, timezone.utc
                ).isoformat(timespec="seconds")
            except OSError:
                continue
            project = path.parent.name if detected_agent == "claude-code" else ""
            sessions.append(
                SessionRecord(
                    agent=detected_agent,
                    session_id=path.name.removesuffix(".jsonl"),
                    project=project,
                    source_path=str(path),
                    modified_at=modified_at,
                )
            )

    return sorted(sessions, key=lambda session: (session.modified_at, session.source_path), reverse=True)


def filter_sessions(sessions: Iterable[SessionRecord], query: str | None) -> list[SessionRecord]:
    if not query:
        return list(sessions)
    folded = query.casefold()
    return [
        session
        for session in sessions
        if folded in session.session_id.casefold()
        or folded in session.project.casefold()
        or folded in session.source_path.casefold()
    ]


def _render_text(sessions: list[SessionRecord]) -> str:
    if not sessions:
        return "No local coding-agent sessions found."

    rows = ["AGENT        MODIFIED (UTC)         PROJECT          SESSION ID"]
    for session in sessions:
        rows.append(
            f"{session.agent:<12} {session.modified_at:<22} "
            f"{session.project[:16]:<16} {session.session_id}"
        )
        rows.append(f"  {session.source_path}")
    return "\n".join(rows)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tvijor", description="Inspect local coding-agent sessions.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    sessions = subparsers.add_parser(
        "sessions", help="list Claude Code and Codex session metadata"
    )
    sessions.add_argument("--agent", choices=("all", "claude-code", "codex"), default="all")
    sessions.add_argument("--root", action="append", type=Path, default=None,
                          help="override a native session root, repeat once per selected agent")
    sessions.add_argument("--contains", help="filter by session ID, project folder, or path")
    sessions.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    sessions.add_argument("--json", action="store_true", help="print JSON metadata")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.limit < 1 or args.limit > MAX_LIMIT:
        print(f"limit must be between 1 and {MAX_LIMIT}", file=sys.stderr)
        return 2

    roots = default_roots()
    if args.root:
        selected_agents = ["claude-code", "codex"] if args.agent == "all" else [args.agent]
        if len(args.root) != len(selected_agents):
            print(f"--root must be supplied {len(selected_agents)} time(s) for this selection", file=sys.stderr)
            return 2
        roots = dict(zip(selected_agents, args.root))
    elif args.agent != "all":
        roots = {args.agent: roots[args.agent]}

    records = filter_sessions(scan_sessions(roots), args.contains)[: args.limit]
    if args.json:
        print(json.dumps([asdict(record) for record in records], ensure_ascii=False, indent=2))
    else:
        print(_render_text(records))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
