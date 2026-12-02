"""Fixture-based tests for the local session index."""

from __future__ import annotations

import json
import os
import subprocess
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tvijor.session_index import SessionRecord, export_transcript, filter_sessions, scan_sessions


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
        self.native_roots = {"claude-code": self.claude_root, "codex": self.codex_root}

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

    def test_export_is_explicit_writes_private_copy_and_leaves_source_unchanged(self) -> None:
        transcript = b'{"role":"user","text":"private transcript"}\n'
        source = self.write_fixture(self.claude_root, "project/session-export.jsonl", transcript)
        output_dir = Path(self.temporary.name) / "exports"
        output_dir.mkdir()
        destination = output_dir / "conversation.jsonl"

        with patch("tvijor.session_index.default_roots", return_value=self.native_roots):
            exported, byte_count = export_transcript(
                "session-export", "claude-code", destination
            )

        self.assertEqual(exported, destination)
        self.assertEqual(byte_count, len(transcript))
        self.assertEqual(destination.read_bytes(), transcript)
        self.assertEqual(stat.S_IMODE(destination.stat().st_mode), 0o600)
        self.assertEqual(source.read_bytes(), transcript)

    def test_export_refuses_overwrite_and_keeps_existing_file(self) -> None:
        self.write_fixture(self.codex_root, "2026/12/02/rollout-session-export.jsonl", b"source")
        output_dir = Path(self.temporary.name) / "exports"
        output_dir.mkdir()
        destination = output_dir / "existing.jsonl"
        destination.write_bytes(b"keep this file")

        with patch("tvijor.session_index.default_roots", return_value=self.native_roots):
            with self.assertRaises(FileExistsError):
                export_transcript("rollout-session-export", "codex", destination)

        self.assertEqual(destination.read_bytes(), b"keep this file")
        self.assertEqual(list(output_dir.iterdir()), [destination])

    def test_export_refuses_symlink_destination_without_touching_target(self) -> None:
        self.write_fixture(self.claude_root, "project/session-destination-link.jsonl", b"source")
        output_dir = Path(self.temporary.name) / "exports"
        output_dir.mkdir()
        target = output_dir / "target.jsonl"
        target.write_bytes(b"keep target")
        destination = output_dir / "linked.jsonl"
        destination.symlink_to(target)

        with patch("tvijor.session_index.default_roots", return_value=self.native_roots):
            with self.assertRaises(FileExistsError):
                export_transcript("session-destination-link", "claude-code", destination)

        self.assertTrue(destination.is_symlink())
        self.assertEqual(target.read_bytes(), b"keep target")
        self.assertEqual(sorted(path.name for path in output_dir.iterdir()),
                         ["linked.jsonl", "target.jsonl"])

    def test_export_refuses_destination_inside_source_root(self) -> None:
        self.write_fixture(self.claude_root, "project/session-inside.jsonl", b"private")
        destination = self.claude_root / "project" / "copy.jsonl"

        with patch("tvijor.session_index.default_roots", return_value=self.native_roots):
            with self.assertRaisesRegex(ValueError, "outside the native session root"):
                export_transcript("session-inside", "claude-code", destination)

        self.assertFalse(destination.exists())

    def test_export_reads_only_supported_native_roots(self) -> None:
        elsewhere = Path(self.temporary.name) / "other-agent-root"
        self.write_fixture(elsewhere, "project/session-outside.jsonl", b"outside root")
        output_dir = Path(self.temporary.name) / "exports"
        output_dir.mkdir()

        with patch("tvijor.session_index.default_roots", return_value=self.native_roots):
            with self.assertRaisesRegex(ValueError, "not found"):
                export_transcript("session-outside", "claude-code", output_dir / "copy.jsonl")

        self.assertEqual(list(output_dir.iterdir()), [])

    def test_export_enforces_size_limit_before_creating_output(self) -> None:
        self.write_fixture(self.claude_root, "project/session-large.jsonl", b"too large")
        output_dir = Path(self.temporary.name) / "exports"
        output_dir.mkdir()

        with patch("tvijor.session_index.default_roots", return_value=self.native_roots):
            with patch("tvijor.session_index.MAX_EXPORT_BYTES", 4):
                with self.assertRaisesRegex(ValueError, "export limit"):
                    export_transcript("session-large", "claude-code", output_dir / "copy.jsonl")

        self.assertEqual(list(output_dir.iterdir()), [])

    def test_export_rejects_symlink_source_and_unknown_session(self) -> None:
        source = self.write_fixture(self.claude_root, "project/session-link.jsonl", b"secret")
        outside = self.claude_root.parent / "outside.jsonl"
        outside.write_bytes(b"outside data")
        source.unlink()
        source.symlink_to(outside)
        output_dir = Path(self.temporary.name) / "exports"
        output_dir.mkdir()

        with patch("tvijor.session_index.default_roots", return_value=self.native_roots):
            with self.assertRaisesRegex(ValueError, "not found"):
                export_transcript("session-link", "claude-code", output_dir / "copy.jsonl")
            with self.assertRaisesRegex(ValueError, "not found"):
                export_transcript("missing-session", "codex", output_dir / "missing.jsonl")

        self.assertEqual(list(output_dir.iterdir()), [])

    def test_export_rechecks_source_path_without_following_replaced_symlink(self) -> None:
        source = self.write_fixture(self.claude_root, "project/session-race.jsonl", b"safe")
        session = scan_sessions({"claude-code": self.claude_root})[0]
        outside = self.claude_root.parent / "outside-race.jsonl"
        outside.write_bytes(b"must not be copied")
        source.unlink()
        source.symlink_to(outside)
        output_dir = Path(self.temporary.name) / "exports"
        output_dir.mkdir()
        receipt = SessionRecord(
            agent=session.agent, session_id=session.session_id, project=session.project,
            source_path=str(source), modified_at=session.modified_at,
        )

        with patch("tvijor.session_index.default_roots", return_value=self.native_roots):
            with patch("tvijor.session_index.scan_sessions", return_value=[receipt]):
                with self.assertRaises(OSError):
                    export_transcript("session-race", "claude-code", output_dir / "copy.jsonl")

        self.assertEqual(list(output_dir.iterdir()), [])

    def test_export_cli_requires_explicit_agent_and_output_and_keeps_transcript_out_of_stdout(self) -> None:
        home = Path(self.temporary.name) / "home"
        native_root = home / ".claude" / "projects"
        source = self.write_fixture(native_root, "project/cli-session.jsonl", b"private CLI transcript")
        output_dir = Path(self.temporary.name) / "cli-exports"
        output_dir.mkdir()
        destination = output_dir / "selected.jsonl"
        environment = {**os.environ, "HOME": str(home), "PYTHONDONTWRITEBYTECODE": "1"}

        result = subprocess.run(
            [sys.executable, "-m", "tvijor", "export", "cli-session", "--agent",
             "claude-code", "--output", str(destination)],
            cwd=ROOT, capture_output=True, text=True, env=environment, check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Exported", result.stdout)
        self.assertNotIn("private CLI transcript", result.stdout)
        self.assertEqual(destination.read_bytes(), b"private CLI transcript")
        self.assertEqual(stat.S_IMODE(destination.stat().st_mode), 0o600)


if __name__ == "__main__":
    unittest.main()
