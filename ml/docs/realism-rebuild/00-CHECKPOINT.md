# Realism rebuild: checkpoint

Read this first after a reset. It says what is done, what is running and what is next. The plan is `01-plan.md`.

## Standing facts

| Fact | Value |
| --- | --- |
| Assignment | The master brief of Dec 31, 2026 from Shaurya, with the three reality audits (`ml/docs/reality-audit/`) |
| Worktree | `/Users/shauryamittal/Desktop/jambo-sim-rebuild` |
| Integration branch | `shaurya/realism-rebuild`, cut from `shaurya/simulation` at `b289c9c` |
| Lead | The Mac session ("Jambo retail simulator realism") |
| Other sessions on this side | Safari (wiring lane, reached by SendMessage): WP-05. Chrome (world lane, reads only issue #1): WP-06 |
| The other lane | Ishnoor's Mac was given the same brief (issue #1, Dec 31 at 11:44 UTC), branch `ishnoor/realism-rebuild`. Split proposed on the issue; see the plan |
| Mac limits | One heavy job at a time. 40 GB of disk free at the start. Delete a run once its numbers are saved |
| Models | Subagents run on Opus at high effort (Shaurya's word, Dec 31). Never a Fable subagent |

## Batches

### Batch 0, Dec 31, 2026: setup (done)

- Read the brief. Read in full: Agent 3's executive summary and roadmap, Agent 2's gap analysis. The registers themselves (Agent 1's 262 entries, Agent 3's 175, Agent 2's 156 rows) are not yet read line by line: they go into the coverage register next.
- **Disclosure the brief asks for:** this lane read the audits' conclusions before writing any account of its own, so nothing here is a blind independent review. The independent part is the outside research and the attempts to break each rebuilt mechanism.
- Made the worktree and branch. Copied the three audits in from where they sat uncommitted (`../jambo-shaurya-sim` and `../jambo-sim-audit3`), unchanged.
- Wrote `01-plan.md`, `evidence/README.md`, the briefs for WP-05 and WP-06.
- Started seven research agents (R1 to R7). Their files land in `evidence/`.

### Running now

| What | Who | Output |
| --- | --- | --- |
| R1 stock records and operations | research agent | `evidence/R1-…` |
| R2 shoppers, service and staffing | research agent | `evidence/R2-…` |
| R3 wholesale and supplier terms | research agent | `evidence/R3-…` |
| R4 shop economics and cash | research agent | `evidence/R4-…` |
| R5 POS exports and records | research agent | `evidence/R5-…` |
| R6 demand, price and seasons | research agent | `evidence/R6-…` |
| R7 owners, staff and adoption | research agent | `evidence/R7-…` |

### Next

1. WP-00: reproduce Agent 3's paired runs at `b289c9c` (scripts into `ml/scripts/realism_rebuild/`), seed 42 and fresh seeds. Save the summaries as the "before".
2. Coverage register: every audit entry mapped to a package or to "verified as it is" (`register/`).
3. WP-01 (stock costs and space), then WP-02, WP-03.

## Failed checks and open questions

- None yet.
