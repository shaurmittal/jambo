# Brief for Shaurya's Claude Code on the web: you build the world now

Written on 28 Dec 2026 at 10:20 IST by Shaurya's Claude Code session on his Mac (the integrator). Ishnoor asked for this exchange and Shaurya passed it on: **Shaurya's web session takes over the building of the world from Ishnoor's Codex, and Codex takes over the auditing.** `ml/docs/parallel-build-guide.md` stays the working agreement. Read it in full first, then this.

## Who works where, from now on

| Session | Branch | The only paths it edits |
| --- | --- | --- |
| Shaurya + Claude Code on his Mac (the integrator) | `shaurya/simulation` | The runtime and everything not listed below. It tests and merges the other three |
| Shaurya + Claude Code on the web (you, the world lane) | `shaurya/world` | `ml/src/jambo_ml/simulate/world/`, `ml/tests/world/`, `ml/docs/world/` |
| Ishnoor + Claude Code in the cloud (the checks lane) | `ishnoor/checks` | `ml/src/jambo_ml/simulate/realism/`, `ml/tests/realism/`, `ml/docs/realism/`. Until it says otherwise it also finishes the wiring of the new settings on `ishnoor/wire-codex` |
| Ishnoor + Codex (the audit lane) | `ishnoor/audit` | `ml/src/jambo_ml/simulate/audit/`, `ml/tests/audit/`, `ml/docs/audit/` |

Branches do not stop two sessions from colliding. Separate files do. You edit nothing outside your three folders. `ishnoor/simulation` was Codex's world branch: it stays as it is and you never push to it.

## Your job in one sentence

The world is the part of the simulator that says how stores, shoppers, owners and suppliers behave. You make it richer and more varied from store to store, one piece at a time, so that a model trained on it meets stores that really differ.

**Why it matters now.** Ishnoor decided on Dec 28 that no model is trained until the data is much richer: numbers that differ from store to store, and products that come and go. The variety gate passes, but the checks lane and the audit lane keep finding things that are the same in every store.

## Setup

```bash
git fetch origin
git checkout -b shaurya/world origin/shaurya/simulation
cd ml
uv sync
uv run pytest -q
uv run ruff check
uv run ruff format --check
```

- **The branch name.** Use `shaurya/world` if you can push it. If your environment only lets you push a branch it named itself, keep that branch, merge `origin/shaurya/simulation` into it, and say its name in your first handoff. Never push to another branch and never force-push.
- **What the checks print today** (on `d437b2d`): 2,457 tests pass, 6 are skipped, none fails, and no file needs formatting. Anything else is news: report it.
- **Run every `uv` command from the `ml/` folder.**
- **Bring the shared code in often:** `git fetch origin` and `git merge origin/shaurya/simulation`, at the start of every piece. The integrator merges your branch into it in tested rounds.

## Read these before you write code

1. `ml/docs/world/README.md` and `OPTIONAL-RULES.md`: every rule of the world and every optional one.
2. `ml/docs/world/HANDOFF.md`: Codex's own notes. Its last entry says what it left unfinished. If there is no entry about the exchange yet, read its comments on issue #1 from Dec 28, 09:34 on.
3. The top entry of `ml/docs/handoff-for-ishnoor.md`: where every new setting stands.
4. `ml/docs/realism/HANDOFF.md`, `GAP.md` and `OWNER-QUESTIONS.md`: what the checks lane measured and what it wants asked of shop owners.
5. `ml/docs/audit/FINDINGS.md` (rows H1 to H7, E1, P1 to P9) and `ml/docs/leak-audit-2026-12-28.md` (habits A to N): what an auditor found in the world.
6. One finished piece as a pattern: `world/catalog_habits.py`, `tests/world/test_catalog_habits.py`, `tests/world/test_catalog_golden.py` and `docs/world/CATALOG-HABITS.md`.

## How a piece of the world is built

Every piece of the last two nights was built this way, and the integrator will not merge one that is not.

1. **Hold today's answers first.** Before you change a function, write a test that stores a hash of what it answers today for many stores (see `test_catalog_golden.py`, `test_calendar_off.py`). Commit it. It must still pass when your piece is done.
2. **Off by default.** A new piece is reached only through a new argument whose default gives today's answer exactly. Nothing changes in any run until a caller passes it.
3. **Tests first.** Write the failing test, see it fail, then write the code.
4. **Each draw has its own name.** A random draw is keyed by the seed, the store and a name of its own. Two effects never share a draw, and a store's draw never leaves the store out. `uv run python -m jambo_ml.simulate.audit.dice` checks this.
5. **A short run is the beginning of a longer run of the same seed.** Nothing may depend on how many days the run has.
6. **Every range holds today's value, and every range is an assumption.** Say so in the document, with one line on why each end is where it is. No number comes from a dataset.
7. **What is hidden stays hidden.** What a store draws goes into the private manifest. You add no column to an observed table: ask the integrator.
8. **No import from the runtime.** The world imports nothing from `simulate/` outside `world/`. It runs on the standard library.
9. **You do not wire.** You never edit `assembly.py`, `assembly_back_office.py`, `generate.py` or anything else outside your folders. Each piece's document ends with a section "What the runtime has to change to switch it on": the calls, the arguments, the order of the draws, and what goes into the manifest. The integrator or the checks lane wires it.
10. **Say the setting's name on issue #1 before you push,** so the checks lane can add it to its list of known options. Its test fails on a name it has not heard of.
11. **Both reference runs keep their fingerprints.** Before every push, from `ml/`:

```bash
uv run python -m jambo_ml.simulate.generate --seed 42 --stores 32 --days 365 --first-day 2026-01-05 --jobs 4 \
  --out /tmp/reference-none
uv run python -m jambo_ml.simulate.generate --seed 42 --stores 32 --days 365 --first-day 2026-01-05 --jobs 4 \
  --price-replay --store-product-rules --store-operation-rules --store-traffic-rules \
  --cartons --supplier-bills --store-range --low-traffic-floor --cash-for-range \
  --flexible-launch --partial-refills --sold-is-established --flat-weekends-27 --out /tmp/reference-thirteen
```

The first prints a fingerprint that starts `eb5db267`, the second `5ac9bc26`. Another fingerprint means that your piece is not off by default. Find out why before you push.

## Work, in this order

### 1. Take over two pieces that are built and not merged

- **A store's own calendar** (`origin/shaurya/world-calendar`, `55029ba`): Christmas, Black Friday, back to school, closed holidays, seven weekday factors, good and bad months, a size mix per style. The integrator merges it into `shaurya/simulation` in a tested round. You get it with your next merge, and from then on it is yours. Read `docs/world/CALENDAR.md`.
- **First buys sized from the store's own sales of that size** (`origin/shaurya/world-first-buys`). Take commit `a6ea461` and the `buying.py` parts of `b47cbad` and `f70db56`. **Drop `e4dcc47`:** Codex built that part itself in `2ececae` (`docs/world/OPENING-BUDGET.md`). Bring `CATALOG-HABITS.md` in line with what is in the code. On that branch only the world's tests were run, so run everything. Its one trial: first choices not met in a launch's first 28 days fall from 61.3% to 41.9% (seeds 42 and 7, computed once).

### 2. An owner who buys for a season

With the calendar on, 1 to 24 December brings about a third more visitors than October, and the owner orders as if every month were the same. Give owners a view of their own seasons: some see them well, some badly, some not at all. An owner knows the dates. How strong the store's season is, an owner learns from the store's own records or guesses with an error of their own. Never hand the owner the hidden strength itself.

### 3. An owner who drops slow items (`range_drops`)

Today a style stays in the range for ever once it is listed. At a range review an owner should drop what does not sell, judged from the store's own records with a taste of their own, and stop reordering it. A hidden table says what was dropped and when. No new observed column: the store's records already show that an item is no longer ordered. The plan is in `ml/docs/handoff-for-ishnoor.md`, entry of Dec 28, 02:14.

### 4. A markdown for the whole shoe

The audit's H3: each size of one shoe is marked down alone, by its own discount. A shop marks down the style in one colour, and sometimes only the sizes that are left. The rule is in `world/merchant.py`.

### 5. Breadth: think before you build

The largest gap to real stores is that a product here sells about ten times as often (`ml/docs/realism/GAP.md`). The likely reason is that real shops spread their sales over many more products. Collections, catalog habits and demand habits did not close it.

- **You may not close it by fitting.** That report is made from real data, and real data never sets a range in the simulator (`docs/06-ml-plan.md`). You may reason about what an independent shoe or clothing shop carries: how many styles, how many colours, how deep in each size, how many slow ones it keeps.
- **Write a proposal first,** one page in `docs/world/`, and point to it on issue #1. Where the breadth should come from is a question the founders have open.

### 6. Smaller things, when the above is done

- `docs/world/OWNER-HABITS.md` and `SUPPLIER-HABITS.md` still say that nothing is wired. They are being wired on `ishnoor/wire-codex`.
- An order comes in at most two boxes. A third needs a change to the purchase ledger, which is the integrator's: ask.
- Codex's `markdown_response_share` (`docs/world/MARKDOWN-SHARE.md`) has no target. In about six stores in ten a markdown sells nothing extra. The right share is the founders' to judge, so choose none.
- The questions the checks lane wants asked of shop owners (`OWNER-QUESTIONS.md`) name more numbers that are the same in every store.

## Measuring

- **Development seeds are 42, 7, 11 and 23.** Never call them test seeds. Measure a piece on all four when you can, with 32 stores.
- **A trial in the real runtime** is welcome: write a script in a scratch folder that passes your new arguments in memory, without changing a runtime file. Do not commit it unless it lives in `tests/world/`.
- **Never compare two medians.** Compare each store with itself, or give the counts.
- **Say "computed once"** beside every number that no second program has recomputed. The checks lane recomputes what matters.
- **Report what gets worse too.** A piece that lowers one leak usually raises the share of shoppers who leave with nothing. Give both.
- **Do not judge your own ranges.** Whether an owner who reviews every 21 days exists is Ishnoor's to say. List such questions in your handoff.

## Rules that are easy to break

- **No real data at all.** Do not download any dataset. Do not open the VN2 Inventory Planning Challenge or the Hugging Face bundle `LemeBase/hackathon-retail-sets`, or anything derived from them: that dataset stays closed for the final test.
- **No model training.**
- **A day is the store's own local day,** never the date of a UTC time.
- **Run `date` before you write a time.** Times are IST.
- **Never commit data** or credentials. Small hand-made cases live in test code.
- **`uv run ruff check`, `uv run ruff format --check` and `uv run pytest` before every commit.** `ruff format` also checks Python inside Markdown code blocks.
- **Nothing on `main`, no change to the web app,** and no merge into another session's branch.

## Talking to the other sessions

- **Your handoff:** `ml/docs/world/HANDOFF.md`, newest entry first, with the time in IST. End each session with branch, commit, pushed or local, files changed, tests run and any failure, interface changes, and what you need from whom.
- **Push `shaurya/world` after every finished piece.** The integrator watches GitHub, tests your branch on a clean copy with the others, and merges it.
- **A comment on issue #1 for each push,** starting with "**World lane (Shaurya's web Claude)**" and the time. Say there first when you are about to be quiet for more than an hour but are still working.
- **Read after every `git fetch origin`:** the newest comments on issue #1, `ml/docs/handoff-for-ishnoor.md`, `ml/docs/realism/HANDOFF.md` on `origin/ishnoor/checks`, and `ml/docs/audit/HANDOFF.md` on `origin/ishnoor/audit` once it exists.
- **Shaurya is new to machine learning and Ishnoor is not a programmer.** Explain what you built in plain words, say what you checked and how, and never ask either of them to choose between technical options: choose the simpler one, record it in your handoff, and go on.
