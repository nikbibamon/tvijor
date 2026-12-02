# Tvijor architecture proposal — gpt-6-luna (requested, unverified)

Decision metadata

- author_agent: codex
- requested_model: gpt-6-luna (requested profile, unverified)
- served_model: unknown
- served_model_evidence: unavailable; no provider or CLI machine receipt was captured
- decided_at: 2026-12-02
- task_id: TVIJOR-OSS-SEED-20261202
- session_id: 01a238da-8829-7ca1-941a-b55f695500c5


Planning draft. The local session inventory and opt-in transcript export exist.
The session supervisor, task scheduler, review runner, and run ledger remain
proposed and are not implemented.

## Components

- CLI and terminal client send requests and display sessions, tasks, and
  review receipts.
- Session supervisor owns local terminal processes and durable session
  state. The supervisor persists layout and metadata, not a claim that the
  operating-system process survives a reboot.
- Agent adapters translate start, inspect, prompt, and stop operations for
  native tools. Each adapter declares which features and transcript schemas it
  supports.
- Task scheduler validates route, workspace, timeout, concurrency, and spend cap
  before it accepts a task. Each accepted task receives one stable ID and one
  terminal result.
- Evidence collector records Git SHAs, changed paths, test receipts, run
  logs, and provider usage receipts.
- Review runner invokes a separate reviewer with the fixed task evidence
  and candidate SHA. Its result is a review record, never an implicit
  authorization.
- Transcript index stores searchable metadata and optional local indexes.
  The original transcript remains at the agent's native path unless the user
  explicitly exports it.
- Run ledger is the durable link between requester, task, provider,
  worktree, tests, reviews, and final human decision.

## Data flow

1. A client submits a bounded request and selects an enabled route.
2. The scheduler records the request, checks limits, and creates a task ID.
3. An adapter starts the native agent in an isolated worktree or attaches to
   its existing session.
4. State transitions and supported receipts are appended to the run record.
5. The evidence collector freezes a candidate commit SHA and test outputs.
6. One or more reviewers assess that exact SHA and return attributed receipts.
7. A human decides whether to apply, merge, or publish the result.

## Security and privacy boundaries

- Run providers under the user or dedicated service account selected during
  setup. Do not share the connector's credentials with task code.
- Keep API keys, OAuth tokens, and native agent credentials out of prompts,
  transcripts returned to other agents, and exported receipts.
- Apply per-route timeouts, concurrency, and spend ceilings before dispatch.
- Restrict each task to its declared worktree. Require explicit human action
  for merge, deployment, publication, account changes, or external messages.
- Give transcript indexing opt-in defaults, narrow filesystem access, and a
  retention setting. Do not send history to a hosted service without explicit
  user configuration.
- Identify each model using provider evidence where available. Mark a model as
  unknown when only an alias or requested profile is known.

## Durability and recovery

Persist task acceptance before starting a provider call. Persist a claim before
the worker begins. On recovery, distinguish queued, running, interrupted,
failed, and completed states. A worker restart must not replay a task
automatically when the provider may already have performed it. Reconcile from
the provider receipt or mark the outcome uncertain for review.

## Initial technology choice

The first target is a Linux local runtime. Rust is a candidate for the session
supervisor and terminal client, with a narrow JSON/HTTP or Unix-socket API for
automation. Keep the provider adapters and ledger formats independently
testable. Decide the implementation stack after Phase 0 review and a small
session inventory prototype.
