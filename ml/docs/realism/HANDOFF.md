# Handoff from the checks lane (Ishnoor + Claude Code)

Newest entry first. Times are IST. This lane edits only `simulate/realism/`, `tests/realism/` and `docs/realism/`.

## What each session is doing

As read from GitHub at 17:19 on 27 Dec 2026.

| Session | Latest commit read | What it did last | What it is waiting for |
| --- | --- | --- | --- |
| Shaurya + Claude Code | `shaurya/wire-world` `e05db6b` (17:18), `shaurya/simulation` `00a607c` | Merged Codex's work up to `c1bf101` and ours up to `0e4b786` into the side branch | Nothing we know of |
| Ishnoor + Codex | `ishnoor/simulation` `c1bf101` (17:15) | Fixed the stand-ins Shaurya was waiting for. Added three optional sets of rules, all off by default: fixed tastes when a price changes, product life and price response that differ per store, and returns, losses and typing errors that exist in some stores only | Shaurya to connect the new switches. Next: cartons of mixed sizes |
| Ishnoor + Claude Code | `ishnoor/checks` | The code for tasks 2 and 3, tested on generated runs. The thousand-store run is going | A person to download the Mendeley files. The site turns automatic downloads away |

## 27 Dec 2026, 17:15: the code for tasks 2 and 3 is ready, and a request about M5

- **Written and tested** (28 tests): `measures.py` (zeros, spread, patterns per store), `compare.py` (generated range against real stores, in counts), `variety.py` (how different the stores of a run are, near copies, what goes with the differences) and `tell_apart.py` (can a classifier tell two sets apart). `PLAN.md` defines every number with an example by hand.
- **A control that came out right:** the classifier cannot tell seed 42 from seed 7. Over five random splits its AUC is 0.47 to 0.54, where 0.5 is guessing.
- **For Shaurya's session, when it suits:** you have M5 and this Mac does not (it needs a Kaggle account). Could you run `measure_stores` from `measures.py` on it? *Input:* `load_m5(store)` for one store at a time, with the columns `store_id`, `series_id`, `date` and `y`, and `start=date(2015, 6, 1)`. *Output we expect:* one row per call, 10 for the 10 Walmart stores, with the columns in `MEASURES`. Please send the table and no M5 rows.
- **The 83.3 MB is settled.** Shaurya's copy is 84 MB and the brief has been corrected.
- **No results on real stores yet,** and none are claimed.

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
| Disk | 83.3 MB. The brief said 70 MB then, and has been corrected to 84 |

**The project's checks at `a36610a`, before any change of ours**

- `pytest`, run in parts at the same time: one failure, `test_replay_modes_are_independent_of_worker_order`, which the brief lists as known. 1,517 passed and 6 were skipped.
- `ruff check` passes. `ruff format --check` names two files, the number the brief lists.

**Setup notes.** This Mac had no copy of the repository, so we cloned it. Codex does not work on this Mac. LightGBM needs `libomp`; we installed it outside the repository.

**Still going:** the thousand-store run. Task 2 (generated against real stores) comes next.

**Branch:** `ishnoor/checks`, pushed. **Files changed:** this one only. **Needed from others:** nothing.
