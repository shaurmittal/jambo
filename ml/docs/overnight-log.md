# Overnight build log, 27 Dec 2026

Shaurya's instruction (about 02:45 IST): keep building the simulator all night, decide things without asking, record every decision for review in the morning, push to GitHub often so Ishnoor's Codex session can keep up, and start generating data. Claude (Fable 5.2) orchestrates, and Opus subagents build.

**Rules for the night.** Work only in this folder (`../jambo-shaurya-sim`, branch `shaurya/simulation`). Never touch the main folder, never push to `main`, never force-push, never edit `simulate/world/`, `tests/world/` or `docs/world/`. Generated data goes under `ml/data/synthetic_v1/` and is never committed. No model training before the data has been looked at.

## Where things stand

| Step | What | Status |
| --- | --- | --- |
| S1 | One store, two sizes, checkout, observed and hidden outputs | Done, pushed (`b7b5018`) |
| Merge | Ishnoor's `world/` modules merged in at `d557f81` | Done (`4c2399b`) |
| Docs | Plan, roadmap and rules aligned: simulated data only for training, the two older simulators retired | In progress |
| S2 | Arrivals and requests from Ishnoor's generators, one week end to end, replay | In progress |
| S4a | Parquet export of both layers with schema checks | In progress |
| S3 | Buying, deliveries, returns, stock errors and recounts, 2 stores for 90 days, stock reconciles | Not started |
| S4b | Batches to disk one at a time, memory and time measurements, benchmark adapters | Not started |
| Data | 2 stores x 7 days, then 2 x 90, then 32 x 365, with the data card and distributions | Not started |
| PR | A draft pull request for the founders to review | Not started |

## Decisions made without asking (for review)

| # | Decision | Why | Easy to undo? |
| --- | --- | --- | --- |
| 1 | Ishnoor's branch is merged into `shaurya/simulation` and merged again whenever it moves. The separate trial-merge folder and its local branch were deleted. | The runtime now has to call his generators, and tests cannot run against code that is not in the folder. His files are never edited here. The guide's `integration/sim-v1` branch can still be made later for the pull request. | Yes |
| 2 | The handoff for Ishnoor is a file on this branch (`ml/docs/handoff-for-ishnoor.md`) and a GitHub issue that points to it. | His session reads GitHub, not Shaurya's chat. | Yes |
| 3 | Lint and format are checked on our own folders only until Ishnoor formats his files. | His 24 files fail the project's format check and they are his to change. | Yes |

## Recommendations for the morning

(Added as they come up.)

## What Ishnoor pushed

| When (IST) | His commit | What we did |
| --- | --- | --- |
| 02:50 | `d557f81` | Merged. 389 tests pass together. |
