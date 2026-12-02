# Landing page structure and copy

## 1. Header and hero

**Navigation** — Workflow · Privacy · Source

**Memory and review for coding agents.**

Find local Claude Code and Codex sessions on your Linux server. Export one transcript when you need it.

Works with herdr on the same host, or directly over SSH. Tvijor reads the agents’ own session files.

**Run from source** · Shipped

```sh
git clone https://github.com/nikbibamon/tvijor.git
cd tvijor
python3 -m tvijor sessions
```

**Copy** · **Copied** · **Select and copy the command**

**Package install** · Planned · `pipx install tvijor`

**Local terminal** · Output from synthetic fixtures. Paths abbreviated.

The terminal shows the actual session-list and export format from the shipped CLI. The example drops absolute source directories for readability.

## 2. Current workflow

**Find the right session.** Another SSH pane, a finished change, a transcript you need to keep. Start with the files already on your server.

- **List local sessions · Shipped.** See session IDs and modification times. Filter by ID, project folder or file path.
- **Export one transcript · Shipped.** Select an agent and a session ID. Tvijor writes a new private JSONL file at the path you choose.

## 3. Roadmap

**On the roadmap.** The records below are examples of the intended format.

| Capability | Status | Description | Example fields |
| --- | --- | --- | --- |
| Transcript search | Planned | Find text across supported local transcripts and open the matching session. | `query · session_id · matching_text` |
| Commit review | Planned | Ask an independent reviewer to check a pinned commit against its diff, test receipts and acceptance criteria. | `commit_sha · evidence · verdict` |
| Run ledger | Planned | Tie a run to its agent, model, evidence and actual cost when a provider receipt is available. | `run_id · model · receipt · actual_cost: unknown` |

If a speed or savings result is added after a repeatable measurement, use `[measure]` until verified. The prototype presents no performance or savings figures.

## 4. Comparison

**Three ways to work.** The terminal-manager column describes terminal operations, using herdr as the reference. Manual grep assumes local log files and the grep command.

| Task | Tvijor | Terminal manager only | Manual grep |
| --- | --- | --- | --- |
| Keep agent terminals running | Use a separate terminal manager. | Keep, detach and reattach to agent terminals. | Searches files you supply. |
| Find a saved session | List Claude Code and Codex session files with IDs and timestamps. | Find an agent by its terminal, tab or status. | Search a file or directory you supply. |
| Copy one transcript | Export by agent and session ID to a new private file. | Use the agent’s own files or export controls. | Use a separate file-copy command. |
| Search transcript text | Planned in Tvijor. | Use the shell or your agent’s tooling from a terminal. | Match patterns in files, with optional line numbers. |
| Review and account for a run | Planned: pinned commit, evidence, verdict and actual cost where recorded. | Run a reviewer or collect receipts with external tools. | Retrieve evidence already written to the logs. |

Sources for the comparison: [Tvijor session CLI](https://github.com/nikbibamon/tvijor/blob/main/tvijor/session_index.py), [herdr terminal workflow](https://herdr.dev/), [GNU grep manual](https://www.gnu.org/software/grep/manual/grep.html).

## 5. Privacy FAQ

**What stays on my server?** All session data handled by the shipped CLI stays on the machine where you run it. The CLI makes no network requests. Your coding agents have their own provider and privacy settings.

**Which files does it read?** Listing uses filenames and modification times. Export reads the one Claude Code or Codex transcript you select from its native per-user session directory.

**How do I delete an export?** Delete the JSONL file at the output path you chose. Your original stays in the agent’s session directory and follows that agent’s retention settings. Tvijor creates no transcript index.

## 6. Footer

**Tvijor** · **Apache-2.0** · **Source**

Preview assets use the shipped local workflow only. Brand and product names for compatibility appear in plain text.
