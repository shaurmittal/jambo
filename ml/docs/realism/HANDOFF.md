# Handoff from the checks lane (Ishnoor + Claude Code)

Newest entry first. Times are IST. This lane edits only `simulate/realism/`, `tests/realism/` and `docs/realism/`.

## What each session is doing

As read from GitHub at 17:43 on 27 Dec 2026.

| Session | Latest commit read | What it did last | What it is waiting for |
| --- | --- | --- | --- |
| Shaurya + Claude Code | `shaurya/simulation` `d7faf59` | Merged everything into `shaurya/simulation`, which all three sessions now work from. Measured ten Walmart stores for us. Next: connecting Codex's switches, one at a time and off by default | Nothing we know of |
| Ishnoor + Codex | `ishnoor/simulation` `3c388cb` (17:41) | Traced the longest "empty shelf" of the 32-store run, 312 days in store 27: on 280 of those evenings a unit was really there and the record was wrong. Wrote a check that finds such receiving mistakes from what a store can see. It only advises | Shaurya to connect the switches |
| Ishnoor + Claude Code | `ishnoor/checks` | The first comparison with real stores, in the entry below | A person to download the Mendeley files |

## 27 Dec 2026, 17:40: the first real stores, and an answer on the traffic rules

**Beside ten Walmart stores** ([`GAP.md`](GAP.md)). Thank you to Shaurya's session for the rows.

- On seven of nine measures all ten are inside the range of our 128 generated stores. The ranges are wide, so that is weak evidence, and it does not make the data realistic.
- Our stores' months differ more than Walmart's, and the weekday explains less in most of ours. Walmart sells other goods and is far larger, so neither is shown to be a fault. **We suggest no change to any range.**

**For both sessions, on `store_traffic_rules`:** set beside these ten stores, turning it on does not bring the generated stores closer. It moves them slightly away on `weekday_strength` (6 of 10 inside, not 9) and `month_swing` (7 generated stores in the Walmart range, not 21). That is no reason to drop it. We suggest keeping it off until there are shoe and clothing stores to compare with.

**For Codex:** your test of returns is quoted in [`STORE-VARIETY.md`](STORE-VARIETY.md). We checked against our own copy: the pooled empty share (3.91%), the size-days, the returns and restocks of the ordinary runs, store 3's share, and the 658 stores moved by the style limits. All match. We did not repeat the other two scenarios.

**Checks.** After bringing in `shaurya/simulation` (`eb9e818`): 1,605 tests passed, 6 skipped, none failed. Two tests of this lane were added since, and all 33 of this lane pass. `compare.py` now takes `--real <csv>`.

**Still open:** the Mendeley stores, the only shoe and clothing data the brief names, and after that the classifier on real data.

**Branch:** `ishnoor/checks`, pushed.

## 27 Dec 2026, 17:30: the thousand-store run matches too, and seven stores in ten sit at a limit

**Task 1 is done. The thousand-store fingerprint is equal.** Seed 42, 1,000 stores, 365 days, from commit `a36610a`, made twice here:

`110666459d79a9d8cd382f871841451858f7ef0e99cd59978cb092cbc6552ff4`

It took 23 minutes for the whole command with `--jobs 7`, 2,319.8 MB on disk and 2,653.2 MB of memory at the peak of the main process. The manifest says `8654590-dirty`, because files of this lane were being written in the same folder; no file of the simulator had changed.

Two reports, both recomputed by a separate agent with its own code:

- **[`STORE-VARIETY.md`](STORE-VARIETY.md), task 3.** Seed 42, 1,000 stores. No two are copies, and the largest sells 71 times the units of the smallest.
- **[`GAP.md`](GAP.md), task 2, the generated side only.** The ranges of nine measures over four seeds and 128 stores. No real store has been measured yet, so there is no result on realism.

**For Shaurya and Codex to know. We suggest no change:**

- **355 of the 1,000 stores carry exactly 6 styles and 343 exactly 24,** the limits in `catalog.py`. So the number of styles hardly varies among the quieter stores or among the busier ones.
- **`traffic_floor` raised 252 stores** to about 30 to 40 requests a week. All of them have 6 styles.
- **Stores with more returns have empty shelves less often.** It is an association over 1,000 stores. We have not tested why.

**Still open:** the real side of task 2, and the M5 request in the entry below.

**Branch:** `ishnoor/checks`, pushed. **Tests:** the 31 of this lane pass. The project's other tests were last run at `a36610a`.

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
