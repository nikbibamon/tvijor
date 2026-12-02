"""Fixture-based tests for the local session index."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tvijor.session_index import filter_sessions, scan_sessions


ROOT = Path(__file__).resolve().parents[1]


class SessionIndexTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        base = Path(self.temporary.name)
        self.claude_root = base / "claude-projects"
        self.codex_root = base / "codex-sessions"
        self.claude_root.mkdir()
        self.codex_root.mkdir()

    def write_fixture(self, root: Path, relative: str, body: bytes = b"fixture transcript\n") -> Path:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
        os.utime(path, (1_700_000_000, 1_700_000_000))
        return path

    def test_lists_native_filenames_without_reading_transcript_content(self) -> None:
        claude_path = self.write_fixture(
            self.claude_root, "project-alpha/claude-session-123.jsonl", b"not valid JSONL\xff"
        )
        codex_path = self.write_fixture(
            self.codex_root, "2026/12/02/rollout-2026-12-02T10-30-00-session-456.jsonl"
        )

        records = scan_sessions({"claude-code": self.claude_root, "codex": self.codex_root})

        self.assertEqual({record.agent for record in records}, {"claude-code", "codex"})
        by_agent = {record.agent: record for record in records}
        self.assertEqual(by_agent["claude-code"].session_id, "claude-session-123")
        self.assertEqual(by_agent["claude-code"].project, "project-alpha")
        self.assertEqual(by_agent["claude-code"].source_path, str(claude_path))
        self.assertEqual(by_agent["codex"].session_id,
                         "rollout-2026-12-02T10-30-00-session-456")
        self.assertEqual(by_agent["codex"].project, "")
        self.assertEqual(by_agent["codex"].source_path, str(codex_path))
        self.assertTrue(all(record.modified_at.endswith("+00:00") for record in records))

    def test_ignores_unrelated_files_and_symlinks(self) -> None:
        self.write_fixture(self.claude_root, "project/notes.txt")
        self.write_fixture(self.codex_root, "rollout.jsonl")
        valid = self.write_fixture(self.claude_root, "project/valid.jsonl")
        outside = self.write_fixture(self.claude_root.parent, "outside/outside.jsonl")
        (self.claude_root / "linked.jsonl").symlink_to(outside)
        (self.claude_root / "linked-dir").symlink_to(outside.parent, target_is_directory=True)

        records = scan_sessions({"claude-code": self.claude_root, "codex": self.codex_root})

        self.assertEqual([record.source_path for record in records], [str(valid)])

    def test_skips_symlink_roots(self) -> None:
        target = self.claude_root.parent / "outside-root"
        target.mkdir()
        self.write_fixture(target, "project/session.jsonl")
        link = self.claude_root.parent / "linked-root"
        link.symlink_to(target, target_is_directory=True)

        records = scan_sessions({"claude-code": link})

        self.assertEqual(records, [])

    def test_filter_matches_project_session_and_source(self) -> None:
        self.write_fixture(self.claude_root, "project-beta/session-abc.jsonl")
        records = scan_sessions({"claude-code": self.claude_root})

        self.assertEqual(len(filter_sessions(records, "beta")), 1)
        self.assertEqual(len(filter_sessions(records, "ABC")), 1)
        self.assertEqual(len(filter_sessions(records, "elsewhere")), 0)
        self.assertEqual(len(filter_sessions(records, None)), 1)

    def test_cli_json_exposes_metadata_only_and_rejects_bad_limit(self) -> None:
        self.write_fixture(self.claude_root, "project/visible-id.jsonl", b"secret transcript text")
        result = subprocess.run(
            [sys.executable, "-m", "tvijor", "sessions", "--agent", "claude-code",
             "--root", str(self.claude_root), "--json"],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        records = json.loads(result.stdout)
        self.assertEqual(records[0]["session_id"], "visible-id")
        self.assertNotIn("secret transcript text", result.stdout)

        invalid = subprocess.run(
            [sys.executable, "-m", "tvijor", "sessions", "--limit", "0"],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(invalid.returncode, 2)


if __name__ == "__main__":
    unittest.main()
