# Tvijor

![Tvijor — local sessions and private exports](landing/assets/readme-hero.png)

Tvijor is a free and open-source workspace in early development for
coordinating coding agents, reviewing their work, and keeping a searchable
record of agent sessions. The first target is a Linux server reached over SSH
or a browser terminal.

The project starts with a local-first workflow. Agents keep their own native
tools and accounts. Tvijor will organize their sessions, tasks, evidence, and
reviews around a shared run record.

## Planned capabilities

- Keep coding sessions available after an SSH disconnect and reconnect to them.
- Route bounded tasks to configured agents and model providers, including
  DSHREM routes such as ds41f and glm53f where an operator has enabled them.
- Run a separately identified reviewer against the same commit and collected
  test evidence, then save its verdict and reasoning with the run.
- Search and revisit transcripts using each agent's native session files.
  Transcript access will be local to the configured account and retention policy.
- Record provider, model identity, task state, evidence links, and actual costs
  when a provider returns a verifiable usage receipt. Unknown cost stays unknown.
- Keep an append-only history for task dispatch, agent progress, review, and
  human approval.

Most items above are product goals. The first runnable utility lists local
Claude Code and Codex session metadata. It reads filenames and filesystem
timestamps only. It does not read or index transcript contents.

## Quick start

From the repository root, run:

    python3 -m tvijor sessions

Use --json for machine-readable metadata, --agent codex or --agent claude-code
to select a source, --contains TEXT to search session IDs, project folders, or
paths, and --root PATH to inspect an alternate source directory. When
--agent all is selected, pass --root once for Claude Code and once for Codex.

Transcript copying is opt-in. Choose a session from the listing and name a new
destination outside the native session folders:

    python3 -m tvijor export SESSION_ID --agent claude-code --output /path/to/private-copy.jsonl

The export reads one transcript from the supported native roots, writes a
0600 file, refuses an existing destination, and enforces a 100 MiB size limit.
Listing sessions never copies transcript contents. The exporter currently
supports the default per-user Claude Code and Codex session roots.

Run fixture-based tests with:

    python3 -m unittest discover -s tests -v

## Project state

This is an early source-only project stage. The session inventory is a local
CLI, not a hosted service or persistent terminal runtime. There is no packaged
binary download or donation destination yet.

The project uses Apache-2.0. See LICENSE.

## Development plan

See docs/PRODUCT_PLAN_gpt-6-luna.md for phase boundaries, acceptance checks, product
limits, and donation setup requirements.
See docs/ARCHITECTURE_gpt-6-luna.md for the initial system boundaries and evidence model.

## Donations

Once the repository is public and the owner enables GitHub Sponsors or another
verified donation channel, this README can link to it. Until then, there is no
donation link to use.
