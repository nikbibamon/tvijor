# Tvijor product plan — gpt-6-luna (requested, unverified)

Decision metadata

- author_agent: codex
- requested_model: gpt-6-luna (requested profile, unverified)
- served_model: unknown
- served_model_evidence: unavailable; no provider or CLI machine receipt was captured
- decided_at: 2026-12-02
- task_id: TVIJOR-OSS-SEED-20261202
- session_id: 01a238da-8829-7ca1-941a-b55f695500c5


Product proposal and implementation sequence for a free, open-source agent
workspace. This is a planning document. Phase 1 has a small local metadata-listing CLI.
The task queue, persistent terminal runtime, reviews, and transcript index are
not implemented.

## Audience and outcome

Tvijor is for developers who already run coding agents on a Linux workstation
or server and want to coordinate their sessions without surrendering the
native agent interface. It should make work observable and reviewable across
agents, while allowing each user to retain their chosen accounts and model
providers.

The initial release should be useful on one Linux host before adding multi-host
control or a hosted service.

## Product capabilities

### 1. Persistent agent sessions

- Start and reconnect to native terminal sessions for supported coding tools.
- Keep the session process alive through a client or SSH disconnect.
- Record start, stop, exit, working directory, and agent session identifier.
- Show a clear interrupted or unknown state after a machine restart.
- Do not claim that a process survived a reboot when only its transcript was
  recovered.

### 2. Bounded task orchestration

- Submit a task to an explicitly configured provider or agent route.
- Support configured DSHREM routes such as ds41f and glm53f, plus local
  Claude Code and Codex sessions where their subscriptions and login state
  permit.
- Let operators set task count, timeout, allowed worktree, and provider
  spending limits.
- Do not route to a paid API or choose a replacement provider when a route is
  missing, over budget, or unverified.
- Return a task ID and durable states so the caller can retrieve a result
  without submitting the work again.

### 3. Evidence-linked review

- Collect the task prompt, repository and worktree, base and candidate commit
  SHAs, changed paths, test commands, exit codes, logs, and provider receipts.
- Run a reviewer independently from the implementation agent and show each
  reviewer's model identity and evidence.
- Require the reviewer to inspect the candidate SHA and the recorded test
  results. Report when it reviewed a different revision or when any evidence
  is missing.
- Preserve dissenting reviews. A review does not itself merge, deploy, publish,
  spend beyond its declared cap, or grant permissions.
- Keep a terminal verdict separate from a preliminary opinion.

### 4. Searchable conversation history

- Index transcripts that supported agents store locally, beginning with
  Claude Code and Codex.
- Make the storage roots and retention window explicit. Provide a disable and
  erase control for indexed copies.
- Prefer indexing metadata and searching the native transcript over silently
  copying full conversation archives to a remote service.
- Store secrets and private prompts outside public logs. Redact credentials
  before exporting an evidence bundle.
- Label copied, partial, missing, and unsupported transcripts.

### 5. Append-only run ledger

Each run should have a stable ID and a record of:

- request and requester;
- selected provider, route, requested model, served model, and identity evidence;
- workspace, worktree, base SHA, candidate SHA, and changed file list;
- task state transitions and timestamps;
- command, test, and review receipts;
- usage and costs with source and units;
- approval and publication decisions.

A missing price or usage receipt is recorded as unknown. Do not calculate
strategy, provider, or subscription cost from task duration unless a provider
reports it as an actual charge.

## MVP sequence

Complete one phase at a time. Keep every phase runnable and testable.

### Phase 0 — Product and threat model

This document and ARCHITECTURE.md.

Acceptance:
- State the product and implementation status without implying unshipped
  capabilities are available.
- Define process, transcript, provider, and review boundaries.
- Record the Apache-2.0 choice and make publication status visible.

### Phase 1 — Local session inventory

Status: initial CLI implemented in tvijor/session_index.py. It lists Claude
Code JSONL filenames and Codex rollout JSONL filenames, last-modified timestamps,
and Claude project folders. Search filters identifiers and paths. A separate
explicit export command copies one selected transcript from the default local
roots to a new 0600 output file.

Acceptance:
- Fixture tests cover both filename patterns, invalid JSONL bytes, unrelated
  files, symlinks, metadata-only JSON output, filtering, and CLI limits.
- Listing prints metadata only and never copies transcript contents.
- Export requires an explicit agent, session ID, and output path. It reads only
  from known native roots, refuses links, refuses overwrite, restricts the copy
  to a new file outside source roots, and applies 0600 permissions.
- Scans are limited to explicit per-user roots or caller-supplied roots.
- Tests run without access to real user session directories.

### Phase 2 — Persistent terminal sessions

Add a small local daemon and CLI that start, list, attach, detach, and stop
sessions. Keep process state separate from persisted layout state.

Acceptance:
- Disconnecting a client leaves the session reachable.
- Restart recovery marks process state accurately and does not imply a process
  survived reboot.
- Session records use atomic writes, bounded logs, and explicit permissions.
- Integration tests cover queueing, simultaneous clients, and interruption.

### Phase 3 — Task queue and provider adapters

Add bounded tasks, isolated worktrees, provider adapters, and durable status.
Begin with one local agent and one configured DSHREM route. Extend routes to
ds41f and glm53f only after their actual availability, cost handling,
authentication, and error states have been verified.

Acceptance:
- Duplicate submission does not run the same task twice.
- Retries and concurrency preserve one authoritative terminal result.
- Unknown routes and exhausted budgets fail closed.
- Integration tests assert actual receipts, with NOT_RUN recorded when
  provider access is not available.

### Phase 4 — Review and judgment

Add independent evidence-based reviews for a fixed commit SHA.

Acceptance:
- Every review receipt includes reviewed SHA, model identity and evidence
  source, criteria, verdict, and timestamp.
- Missing or mismatched SHA and required evidence block acceptance.
- Multiple reviewers remain separate and dissent is preserved.
- No review can merge, deploy, or publish code.

### Phase 5 — Transcript search and run ledger

Add optional local indexing of native transcripts and connect records to the
task and review ledger.

Acceptance:
- Indexing can be disabled or reset.
- Search results expose source path, agent, session ID, and transcript time.
- Retention, permissions, and export behavior are documented and tested.
- Usage cost is sourced from a receipt or explicitly unknown.

## Open-source release and donations

Before calling the product open-source in public marketing:

1. Make the GitHub repository public.
2. Publish source, build instructions, supported platform and security model.
3. Build and verify a release artifact from a tagged commit.
4. Add an issue and contribution process and a public roadmap.
5. Enable a verified GitHub Sponsors profile or another owner-controlled
   donation destination.
6. State that donations support maintenance and are optional. Do not imply
   donations buy provider credits, model subscriptions, priority review, or
   guaranteed support unless those terms are actually offered.

Do not copy an upstream logo, project name, product copy, or proprietary assets.
If later implementation work incorporates third-party code, preserve its
license and required notices and add a provenance record before publishing.
