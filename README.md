# Tvijor

Tvijor is a planned, free and open-source workspace for coordinating coding
agents, reviewing their work, and keeping a searchable record of agent
sessions. The first target is a Linux server reached over SSH or a browser
terminal.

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

These are product goals, not shipped features. This repository currently holds
the initial product brief and technical plan.

## Project state

This repository is private and has no public release yet. The codebase and
feature list are at the planning stage. No runtime, public download, hosted
service, or donation destination is available yet. Contributions and public
distribution should wait until the owner makes the repository public and the
first runnable release is reviewed.

The project plans to use Apache-2.0. See LICENSE.

## Development plan

See docs/PRODUCT_PLAN_gpt-6-luna.md for phase boundaries, acceptance checks, product
limits, and donation setup requirements.
See docs/ARCHITECTURE_gpt-6-luna.md for the initial system boundaries and evidence model.

## Donations

Once the repository is public and the owner enables GitHub Sponsors or another
verified donation channel, this README can link to it. Until then, there is no
donation link to use.
