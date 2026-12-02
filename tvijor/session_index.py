"""List local Claude Code and Codex session files without reading transcripts."""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


DEFAULT_LIMIT = 100
MAX_LIMIT = 1_000
MAX_EXPORT_BYTES = 100 * 1024 * 1024
SUPPORTED_AGENTS = ("claude-code", "codex")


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


def _open_directory_without_symlinks(path: Path) -> int:
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    current = os.open(path.anchor, flags)
    try:
        for part in path.parts[1:]:
            next_directory = os.open(part, flags, dir_fd=current)
            os.close(current)
            current = next_directory
        return current
    except Exception:
        os.close(current)
        raise


def _open_session_file(root: Path, source: Path) -> int:
    absolute_root = Path(os.path.abspath(root))
    absolute_source = Path(os.path.abspath(source))
    try:
        relative = absolute_source.relative_to(absolute_root)
    except ValueError:
        raise ValueError("session is outside its supported native root") from None
    if not relative.parts:
        raise ValueError("session path is invalid")

    directory = _open_directory_without_symlinks(absolute_root)
    try:
        for part in relative.parts[:-1]:
            next_directory = os.open(
                part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory
            )
            os.close(directory)
            directory = next_directory
        descriptor = os.open(
            relative.parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
            dir_fd=directory,
        )
    finally:
        os.close(directory)

    if not stat.S_ISREG(os.fstat(descriptor).st_mode):
        os.close(descriptor)
        raise ValueError("session source is not a regular file")
    return descriptor


def export_transcript(session_id: str, agent: str, output: Path) -> tuple[Path, int]:
    """Copy a selected native transcript to a new private file after explicit request."""
    if agent not in SUPPORTED_AGENTS:
        raise ValueError("unsupported agent")
    roots = default_roots()
    matches = [
        session
        for session in scan_sessions({agent: roots[agent]})
        if session.session_id == session_id
    ]
    if not matches:
        raise ValueError("session was not found in the supported local roots")
    if len(matches) > 1:
        raise ValueError("session ID is ambiguous under the supported local root")

    source = Path(matches[0].source_path)
    root = roots[agent]
    resolved_root = root.resolve(strict=True)
    destination_path = Path(output).expanduser()
    if not destination_path.name or destination_path.name in (".", ".."):
        raise ValueError("output must name a separate file")
    parent = destination_path.parent.resolve(strict=True)
    if not parent.is_dir():
        raise ValueError("output parent must be an existing directory")
    destination = parent / destination_path.name
    if destination.is_relative_to(resolved_root):
        raise ValueError("output must be outside the native session root")

    source_fd = _open_session_file(root, source)
    try:
        source_stat = os.fstat(source_fd)
        if not stat.S_ISREG(source_stat.st_mode):
            raise ValueError("session source is not a regular file")
        if source_stat.st_size > MAX_EXPORT_BYTES:
            raise ValueError(f"session exceeds the {MAX_EXPORT_BYTES}-byte export limit")

        temporary_fd, temporary_name = tempfile.mkstemp(
            prefix=f".{destination.name}.tvijor-", dir=parent
        )
        temporary = Path(temporary_name)
        copied = 0
        try:
            with os.fdopen(source_fd, "rb", closefd=False) as source_file:
                with os.fdopen(temporary_fd, "wb") as destination_file:
                    os.fchmod(destination_file.fileno(), 0o600)
                    while copied < source_stat.st_size:
                        chunk = source_file.read(
                            min(1024 * 1024, source_stat.st_size - copied)
                        )
                        if not chunk:
                            raise ValueError("session changed while it was being exported")
                        copied += len(chunk)
                        destination_file.write(chunk)
                    final_stat = os.fstat(source_fd)
                    if (final_stat.st_size, final_stat.st_mtime_ns, final_stat.st_ctime_ns) != (
                        source_stat.st_size, source_stat.st_mtime_ns, source_stat.st_ctime_ns
                    ):
                        raise ValueError("session changed while it was being exported")
                    destination_file.flush()
                    os.fsync(destination_file.fileno())
            os.link(temporary, destination, follow_symlinks=False)
        finally:
            temporary.unlink(missing_ok=True)
        return destination, copied
    finally:
        os.close(source_fd)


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
    export = subparsers.add_parser(
        "export", help="explicitly copy one local transcript to a new file"
    )
    export.add_argument("session_id")
    export.add_argument("--agent", required=True, choices=SUPPORTED_AGENTS)
    export.add_argument("--output", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "export":
        try:
            destination, copied = export_transcript(args.session_id, args.agent, args.output)
        except (OSError, ValueError) as exc:
            print(f"Export rejected: {exc}", file=sys.stderr)
            return 1
        print(f"Exported {copied} bytes to {destination}")
        return 0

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
