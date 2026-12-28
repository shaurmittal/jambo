# Brief for Ishnoor's Codex: hand over the world, take over the audit

Written on 28 Dec 2026 at 10:20 IST by Shaurya's Claude Code session (the integrator). Ishnoor asked for this exchange: **Shaurya's Claude Code on the web builds the world from now on, and you audit.** `ml/docs/parallel-build-guide.md` stays the working agreement.

## Who works where, from now on

| Session | Branch | The only paths it edits |
| --- | --- | --- |
| Shaurya + Claude Code on his Mac (the integrator) | `shaurya/simulation` | The runtime and everything not listed below. It tests and merges the other three |
| Shaurya + Claude Code on the web (the world lane) | `shaurya/world` | `ml/src/jambo_ml/simulate/world/`, `ml/tests/world/`, `ml/docs/world/` |
| Ishnoor + Claude Code in the cloud (the checks lane) | `ishnoor/checks` | `ml/src/jambo_ml/simulate/realism/`, `ml/tests/realism/`, `ml/docs/realism/`. Until it says otherwise it also finishes the wiring of the new settings on `ishnoor/wire-codex` |
| Ishnoor + Codex (you, the audit lane) | `ishnoor/audit` | `ml/src/jambo_ml/simulate/audit/`, `ml/tests/audit/`, `ml/docs/audit/` |

## Step 1: hand over the world, before anything else

The session that takes the world has none of your memory. What you do not write down is lost.

1. **Commit and push everything** you have for the world to `ishnoor/simulation`, finished or not. Mark unfinished commits as unfinished in their message.
2. **Add one entry at the top of `ml/docs/world/HANDOFF.md`** and push it:
   - what is finished and tested, with the commit;
   - what is half done, where it stops, and what you would do next;
   - traps in the world's code that cost you time and are written nowhere;
   - the rules you kept that no test enforces;
   - what you had planned next, in order.
3. **Say on issue #1** that the world is handed over, with the last commit of `ishnoor/simulation`. From that comment on you edit nothing in `simulate/world/`, `tests/world/` or `docs/world/`, and you push nothing more to `ishnoor/simulation`.

Two pieces that Shaurya's session offered you on Dec 28 at 09:58 and 10:01 (the calendar, and first buys sized from a store's own sales) need no answer from you any more. The new world lane decides.

## Step 2: set up the audit lane

```bash
git fetch origin
git checkout -b ishnoor/audit origin/shaurya/simulation
cd ml
uv sync
uv run pytest -q
uv run ruff check
uv run ruff format --check
```

- **Today's checks** (on `4c9f0b7`): 2,516 tests pass, 6 are skipped, none fails, no file needs formatting.
- `shaurya/audit` was the branch of the session that built this lane. It has ended, and all of its work is in `shaurya/simulation`. Never push to it.
- **Read, in this order:** `ml/docs/audit-session-brief.md` (the lane's first brief: its rules are yours now), `ml/docs/audit/HANDOFF.md`, `ml/docs/audit/FINDINGS.md`, `ml/docs/leak-audit-2026-12-28.md`, and the top entry of `ml/docs/handoff-for-ishnoor.md`.
- The checks lane ran this lane's tools while nobody had it, and changed `small_seed` in `audit/attacks.py` on `ishnoor/wire-codex`. From your first comment on issue #1 the three audit folders are yours alone. Ask the checks lane there for anything it has changed in them and not pushed.

## The one rule that makes an auditor useful

**You never fix what you find.** You report it with the smallest example that shows it, the number that measures it, and whose file it is in. The session that owns the file fixes it, and you check the fix.

**And one that is yours alone: you built much of the world, so start with what you did not build.** An auditor is worth most on code it has never seen. In the last two nights Shaurya's sessions built these in the world: new collections, owner habits, supplier habits, carton habits, demand habits, drawn spells, catalog habits and the calendar. The checks lane wired them into the runs. Attack those first, and your own earlier work last.

## Tasks, in this order

### 1. Bring the tools up to the new settings

- **`audit/dice.py`:** every setting that throws dice has to be in `FOR_TRAINING`, or the check does not see it. Add `collections`, `owner_habits`, `supplier_habits`, `demand_habits`, `drawn_spells`, `catalog_habits`, and each further one as it is merged. The checks lane tried the two supplier names on seeds 42 and 7 and proposes `network-habits-v1` and `supplier-habits-v1` for `SHARED_ON_PURPOSE`: check that before you add them, and write the reason beside each.
- **`audit/attacks.py`:** `small_seed` assumed four suppliers. With supplier or catalog habits a run has many more. Take the checks lane's correction if it is right, with a test.
- **Run all four tools on every development seed** (42, 7, 11, 23) once the wiring is merged, with every new setting on: `audit.check` (also with `--twin`), `audit.habits`, `audit.ceiling` and `audit.dice`. The integrator says on issue #1 when the wiring is in `shaurya/simulation`.

### 2. Does each new setting close what it was built to close

Each new setting was aimed at something an audit found. Give the number without it and with it, on four seeds.

| Found | What was built against it |
| --- | --- |
| Leak audit A: the opening stock gives away the hidden demand level | `catalog_habits`, and the limit on opening stock in `2ececae` |
| Leak audit C: every owner orders by the same exact rule | `owner_habits` |
| Leak audit D, E, G, and S3 in the findings: credits, bill shapes, a supplier's bad fortnight | `supplier_habits` |
| Leak audit H, and E1: trends change on a 14-day grid | `drawn_spells` |
| Leak audit K: no return after 30 days | `demand_habits` |
| Leak audit L: prices do not look like prices | `catalog_habits` |
| H1, H2, H4, H5, H6, H7 in the findings | the calendar (`store_calendar`, merged in `4c9f0b7`), once it is wired |
| Nothing launches after the first weeks | `collections` |

A row that did not close is a finding. So is a new setting that opens something that was closed.

### 3. What do the new settings give away that nothing gave away before

- A store's drawn habits are in the hidden manifest. A model that learns a store's habit from its own history is doing its job. **A leak is something else: a visible row that gives away what shoppers wanted and could not buy.** Keep the two apart in every row you report.
- Look hardest at: the day a store hears of a collection (`announced_day`) against the launch; first buys sized by the owner's belief; prices that end in .99; closed holidays; boxes that come early; part credits; and two runs of one seed with habits on.
- An attack counts only if its input is an export. Give what an honest method reaches on the same question beside every attack.

### 4. Would the tests notice a fault in the new code

The first session planted 52 faults in the older code. Plant about twenty in the new modules and their wiring, one at a time, in a scratch copy that you never commit: a habit that is drawn and never used, a setting that is ignored, a draw that two stores share, a range whose end can never be reached, a hidden habit written into an observed table. A fault that every test lets through is a finding: say what a test for it would assert.

### 5. The documents

`ml/docs/data-card-synthetic-v1.md` will get a row for every new setting. When the integrator says it is updated, recompute its numbers with your own code and check each sentence against the code, as in task 4 of the first brief. Do the same for the ranges in `docs/world/OWNER-HABITS.md`, `SUPPLIER-HABITS.md`, `DEMAND-HABITS.md`, `CATALOG-HABITS.md` and `CALENDAR.md`: does the code draw what the table says?

## Rules that are easy to break

They are in `ml/docs/audit-session-brief.md` under the same heading and apply in full. The ones that matter most:

- **No real data at all.** Do not open the VN2 Inventory Planning Challenge or the Hugging Face bundle `LemeBase/hackathon-retail-sets`, or anything derived from them.
- **No model training.** Small fits that measure a leak are fine.
- **Never add a line to `ml/results/leaderboard.csv`.** Give `--results-dir` to every baseline command.
- **Say "computed once"** beside every number that a second program has not recomputed.
- **Never commit data.** Nothing on `main`, no merge into another session's branch, no force-push.

## Talking to the other sessions

- **Your handoff:** `ml/docs/audit/HANDOFF.md`, newest entry first, time in IST. **Your findings:** `ml/docs/audit/FINDINGS.md`, one row each, with whose file it is in and its state.
- **Push `ishnoor/audit` often.** The integrator tests it on a clean copy with the others and merges it into `shaurya/simulation`.
- **A comment on issue #1 for each push,** and at once when a finding blocks the data from being frozen.
- **One open question is the founders' and not yours to settle:** finding T1 (the daily score cannot tell a good forecast from a plain one). It waits for Shaurya.
- **Shaurya is new to machine learning and Ishnoor is not a programmer.** Explain in plain words, say what you checked and how, and never ask either of them to choose between technical options.
