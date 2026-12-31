# Simulator reality audit, Agent 2: progress

This file lets another session pick the work up exactly where it stopped. Update it after every stage.

## The assignment

Agent 2 of the founders' simulator reality audit (brief given Dec 30, 2026). The job has a fixed order:

1. Rebuild, from a blank slate, how a small independent US shoe and clothing shop really runs. Use first principles and public sources. **Save it before opening any simulator code, design document or other agent's findings.**
2. Only then read the simulator and write a gap analysis against that picture.

The most important output is the list of things neither the founders nor the engineers thought to ask.

## Rules this work follows

- Nothing in the simulator is changed. No models trained, no settings changed.
- Real datasets (Mendeley and the others) stay test-only. They are not opened for this audit and set no range.
- No other branch or agent's folder is edited. `ml/docs/audit/`, `simulate/audit/` and `simulate/realism/` belong to Ishnoor's sessions.
- Everything this agent writes lives in `ml/docs/reality-audit/agent-2/`, with one exception: a one-paragraph note in `docs/STATUS.md` of this worktree, which the project's rules ask for at the end of a session. Nothing is committed unless Shaurya asks.
- One heavy job at a time on the Mac.
- A claim marked "verified" has a public source beside it. A claim marked "hypothesis" is reasoning and still needs a real retailer to confirm it.

## What was already in this session's head before the blank-slate stage (honest disclosure)

The session starts with the project's `CLAUDE.md` and a few workflow notes loaded automatically. From those it already knew, before any research: that a simulator exists in `ml/src/jambo_ml/simulate/`, that it has a `world/` part, that "core and seasonal styles", "reasons shops struggle", a "reorder rule" and founder-given numbers for rent and staff exist in some form. It knew no formulas, values or file contents. The audit brief itself also lists categories A to P, which shape what any reader thinks to look for.

## Where to start reading

| If you have | Read |
| --- | --- |
| Ten minutes | `03-unknown-unknowns.md`: the twelve findings, and its last section (what a retailer would recognise, dispute, and say we forgot) |
| Half an hour | Add "The nine findings that matter most" at the end of `02-gap-analysis.md` |
| A conversation with a retailer coming up | `04-questions-for-retailers.md` |
| A doubt about any verdict | `05-coverage.md`, which says how far the reading behind it went |

## Stages

| # | Stage | State | Output |
| --- | --- | --- | --- |
| 1 | Public-source research on real shops | done | 51 sources, listed at the end of file 01 |
| 2 | Write and save the independent picture of a real shop | done | `01-independent-reality.md` (170 lines, R-001 to R-286), `01b-fifteen-viewpoints-and-predictions.md` (V-…, U-01 to U-25, predictions P-01 to P-20) |
| 3 | Record the save point (time, and the simulator commit not yet read) | done | see the log below |
| 4 | Read the simulator | done, to the depth stated in `05-coverage.md` | no file of its own: Agent 1 owns the as-built description |
| 5 | Gap analysis, line by line against file 01 | done | `02-gap-analysis.md` (156 rows, and nine main findings F-1 to F-9) |
| 6 | Things nobody asked about; the reverse list; predictions scored | done | `03-unknown-unknowns.md` (N-1 to N-12, S-1 to S-12) |
| 7 | Questions for real retailers | done | `04-questions-for-retailers.md` |
| 8 | Coverage list: what was read, what was not | done | `05-coverage.md` |

The file names differ from the first plan: the planned "simulator as built" file was dropped once it was clear Agent 1 owns that, so the later files moved up one number.

## What is left, for whoever continues

Nothing in Agent 2's assignment is unfinished. These would make it stronger, in order of value:

1. **Put the questions in file 04 to two or three US or Canadian independents.** Every finding is a hypothesis until then. After each conversation, mark the matching findings in file 03 as confirmed, disputed or open.
2. **Follow one shop day by day through a loop in a real run** (the cash squeeze, the record spiral). File 02 says the links exist; this audit ran nothing. Needs a run, so one heavy job at a time on the Mac.
3. **Read `assembly_back_office.py` and the rest of `assembly.py`** for how the rules interact. It is the least-checked area.
4. **Compare file 02 with Agent 1's finished register**, entry by entry. Six key facts were cross-checked and agree (see `05-coverage.md`).
5. **Ask the founders where Shop A is** (finding N-9).

## Log

- **Save point, Dec 30, 2026, 14:41 IST.** Files 01 and 01b were finished and saved with no simulator file opened. Their fingerprints (first 16 characters of SHA-256) at that moment: `b21d7cb99b18f833` for 01, `bc872cff27f114e9` for 01b. The simulator was at commit `b289c9c` on `shaurya/simulation`. Any later edit to 01 or 01b must be noted here, because it would no longer be blank-slate.
- Research method: about 40 web searches and 12 page reads. The plain page reader could not read one consultant's site (Google Sites), so twelve of its public pages were downloaded and the article text pulled out with a small script. Three of those pages had no body text. The browser extension was not connected, so nothing was read through the browser. No dataset was opened.
- Dec 30, 2026: folder made. Worktree `jambo-shaurya-sim` was on `shaurya/simulation` at commit `b289c9c`, clean. No simulator file opened. Only folder names in `ml/docs/` were listed, to find a place to save.
- **Dec 30, 2026, about 14:45 to 15:05 IST: stages 4 to 8.** The simulator was read for the first time, only after the save point above. The fingerprints of files 01 and 01b were checked again at the end and are unchanged (`b21d7cb99b18f833`, `bc872cff27f114e9`), so the picture of a real shop was not bent to fit what the code turned out to hold. The simulator was still at `b289c9c`, and the worktree showed no change except this audit's folder.
- **Corrections made to my own drafts while checking them against the code:** the share of shops whose shoppers react to a markdown (I had it the wrong way round; it is a minority); the count of real-shop lines (170, not 152); the share of family-run shops (1 in 10 with the audited settings); the share of shops with quieter weekends (about 4 in 10 on the audited shops, from Agent 1's count); and seasonal carry-over (it exists, by rule). Each was fixed in the file before it was called done.
- **Two searches failed silently and were redone.** Both were shell quoting errors that returned nothing. No finding rests on either. Details in `05-coverage.md`.
- **Nothing was run, changed or committed.** The search scripts are kept in `ml/data/_tools/reality-audit-agent-2/`, which git ignores.

