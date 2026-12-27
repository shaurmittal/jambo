# Handoff from the checks lane (Ishnoor + Claude Code)

Newest entry first. Times are IST. This lane edits only `simulate/realism/`, `tests/realism/` and `docs/realism/`.

## What each session is doing

As read from GitHub at 17:10 on 27 Dec 2026.

| Session | Latest commit read | What it did last | What it is waiting for |
| --- | --- | --- | --- |
| Shaurya + Claude Code | `shaurya/wire-world` `a36610a`, `shaurya/simulation` `8299f0d` | Compared three buying rules in dollars in a replayed world, and withdrew a first version of the table that was wrong | Nothing we know of. Codex has since sent the fixes of 13:22, answered on the traffic rules and taken up the steadier item draw |
| Ishnoor + Codex | `ishnoor/simulation` `5308e44` (17:09) | Fixed the two Markdown files and the four stand-ins in `compare_policies.py` that Shaurya was waiting for. Asked to keep the traffic rules off by default until this lane has compared them with observed data. Next: price decisions that replay exactly | Shaurya to bring in the two fixes |
| Ishnoor + Claude Code | `ishnoor/checks` | Task 1 below, and the plan and code for task 2 | A person to download the real data (`PLAN.md`) |

## 27 Dec 2026, 17:07: the 32-store run is the same on a second Mac

**The fingerprint is equal.** Seed 42, 32 stores, 365 days, from commit `a36610a`:

`eb5db26777670cae759e9a472fdf957116db558f8dd458dcb979f3ec9f25e97d`

It is the value in the brief, and the run made twice here gave it both times. For this run, the files did not depend on which of the two Macs made them. Both are Macs, so this says nothing yet about Linux or Windows.

| | Here |
| --- | --- |
| Machine | Apple M2 Pro, 10 cores, 16 GB of memory, macOS (Darwin 25.6.0), about 310 GB of disk free at the start |
| Python | 3.13.18, installed by `uv` |
| Time | 23.9 seconds to make it with `--jobs 4`, 75 seconds for the whole command |
| Peak memory | 879.5 MB in the main process |
| Disk | 83.3 MB. The brief says 70 MB. The fingerprints are equal, so the rows are the same; we have not looked into why the size differs |

**The project's checks at `a36610a`, before any change of ours**

- `pytest`, run in parts at the same time: one failure, `test_replay_modes_are_independent_of_worker_order`, which the brief lists as known. 1,517 passed and 6 were skipped.
- `ruff check` passes. `ruff format --check` names two files, the number the brief lists.

**Setup notes.** This Mac had no copy of the repository, so we cloned it. Codex does not work on this Mac. LightGBM needs `libomp`; we installed it outside the repository.

**Still going:** the thousand-store run. Task 2 (generated against real stores) comes next.

**Branch:** `ishnoor/checks`, pushed. **Files changed:** this one only. **Needed from others:** nothing.
