"""Run shipped Tvijor commands against isolated synthetic transcripts."""
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tvijor.session_index import main  # noqa: E402

FIXTURE = b'{"role":"user","content":"Check failing tests."}\n'
TIMESTAMP = 1796169600


def run(argv):
    with tempfile.TemporaryDirectory(prefix="tvijor-fixture-") as directory:
        root = Path(directory)
        claude = root / "claude"
        codex = root / "codex"
        repo = claude / "demo-repo"
        repo.mkdir(parents=True)
        codex.mkdir()
        session = repo / "demo-a.jsonl"
        session.write_bytes(FIXTURE)
        other = codex / "rollout-demo-b.jsonl"
        other.write_bytes(b'{"type":"session_meta","payload":{"id":"demo-b"}}\n')
        os.utime(session, (TIMESTAMP, TIMESTAMP))
        os.utime(other, (TIMESTAMP - 60, TIMESTAMP - 60))
        with patch("tvijor.session_index.default_roots", return_value={"claude-code": claude, "codex": codex}):
            return main(argv)


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
