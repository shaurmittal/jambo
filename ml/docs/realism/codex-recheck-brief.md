# Brief for Ishnoor's Codex: a second, independent count of the reorder rule

Written on 28 December 2026 at about 23:00 IST by the checks lane on Ishnoor's Mac. Ishnoor said yes to this job. It takes the
place of `ml/docs/codex-audit-brief.md`: the leak audit is now with Ishnoor's cloud Claude, on `ishnoor/audit-cloud`.

**Why you:** the lane that built the rule also measured it, once. A second program by somebody else finds mistakes that the first
one cannot see. So write your own code from this page. Do not read or copy a script of ours.

**Do not look at our results first.** They are in `ml/docs/realism/HANDOFF.md` (entry of 28 Dec, 22:56), in
`ml/docs/world/CAREFUL-REFILLS.md` under "One trial", and in issue #1 from 22:44 on. Write down your numbers and push them, then
compare. If you have seen ours already, say so in your report.

## The rule, in Ishnoor's words

"initially the shopkeeper should be sceptical and reorder back in lesser quantities. if it is a fast mover and rhat too for a
sustained period, only then does the owner increase reorder number." A sustained period: "2 weeks. [...] exceptions are always
there".

It is the setting `careful_refills`, off by default.

## Set up

```bash
git fetch origin
git switch -c ishnoor/codex-recheck cad3466
cd ml
uv sync
```

`cad3466` is the commit we measured. Stay on it for jobs 1 and 2. Push only `ishnoor/codex-recheck`, never force, and add files only
in the new folder `ml/docs/recheck/`. Change no code: you report, and the lane that owns the file mends it.

## Job 1: count it again

Make eight runs from inside `ml/`, four without the rule and four with it. The folder `ml/data/` is ignored by git, and the runs stay
there. **Run it in bash,** because zsh does not split `$FLAGS` into words.

```bash
#!/usr/bin/env bash
set -euo pipefail
FLAGS="--store-product-rules --store-traffic-rules --store-operation-rules --store-range --low-traffic-floor --cash-for-range --flexible-launch --partial-refills --sold-is-established --cartons --supplier-bills --price-replay --flat-weekends-27 --collections --catalog-habits --demand-habits --drawn-spells --owner-habits --supplier-habits --store-calendar --season-view --first-buys-by-sales --shop-sizes --many-suppliers --range-drops --style-markdowns --record-habits --fixed-costs --lost-shoppers --supplier-credit --lasting-loss --other-costs --level-shelves --late-patience --shopper-types"
for SEED in 42 7 11 23; do
  uv run python -m jambo_ml.simulate.generate --seed $SEED --stores 32 --days 365 --first-day 2026-01-05 --jobs 4 $FLAGS --out data/recheck/$SEED-without
  uv run python -m jambo_ml.simulate.generate --seed $SEED --stores 32 --days 365 --first-day 2026-01-05 --jobs 4 $FLAGS --careful-refills --out data/recheck/$SEED-with
done
```

Each run writes a folder with `observed/` and `hidden/` tables (parquet). We tried these commands with 2 stores and 90 days.

**For each of the 128 stores, with and without the rule:**

| Number | How it is counted |
| --- | --- |
| Missed first choices | From `hidden/synthetic_hidden_outcomes`: rows where `fulfilled_variant` is empty or not the `first_choice`. Add the `requests` in `synthetic_hidden_stayed_home`. Divide by all rows of outcomes plus the same `requests` |
| Short of money | The evenings on which something was ordered (`day` in `observed/synthetic_observed_purchase_orders`) or put off (`day` in `hidden/synthetic_hidden_deferred_orders`). The share of them with something put off |
| Broken | Missed over 50%, or missed over 30% and short of money on at least 90% of those evenings |
| Closed | Its last `day` in `observed/synthetic_observed_store_days` is before 4 January 2027 |
| Units sold | The sum of `units` in `observed/synthetic_observed_sales`. Returns are not taken off |
| Growth of the stock | `recorded_units` in `observed/synthetic_observed_snapshots`, with anything below 0 as 0, summed over the store. 4 January 2027 (day 365) divided by 30 March 2026 (day 85). Only stores that did not close |

A store with no rows in one of these tables has 0 there, and it still counts as a store.

**Report for the 128 stores, without and with:** the middle store's missed share, the number of stores over 30%, broken and closed, all
units sold, and the middle store's growth. Then how many stores miss more, fewer and as many with the rule. **Give counts, and never
only two middle values.** Then compare with ours, and say of each number whether it agrees. Where one does not, find out which of the
two programs is wrong before you say so.

## Job 2: does the code do what Ishnoor said?

Read `world/careful_refills.py`, and `_what_sells_fast`, `_most_to_refill`, `_settle` and `_expect` in `assembly_back_office.py`. Try to
break it. Places where we are least sure:

- Orders cancelled by the supplier or by the owner (`late_patience`), wholly or in part, and orders in cartons: is `_refilled` still right?
- A shoe that launches during the run and whose first buy was cancelled and ordered again.
- Units that were returned, stolen or found in a count.
- The first weeks of a run, when no owner has seen enough days yet.
- An owner who is careful and a supplier's pack of 6 or 12: how often is far more than one bought back, and does that empty the rule?

Report each finding with the smallest example, the number that measures it, and whose file it is in. "I looked and found nothing" is a
result too: say what you tried.

## Job 3, later: core and seasonal shoes

Rules 3 and 4 are planned in `ml/docs/realism/CORE-AND-SEASONAL-PLAN.md` and not built. When issue #1 says they are ready to be
checked, do jobs 1 and 2 for that setting. Until then do not build them: another session may be doing it.

## Rules

- **No real data.** Do not open, read about or use the VN2 Inventory Planning Challenge or `LemeBase/hackathon-retail-sets`.
- **Do not train a model,** and add nothing to `ml/results/leaderboard.csv`.
- **Do not tune.** Change no range because a result looks bad. The founders decide.
- **Never commit data or credentials.** Nothing goes to `main` or to another session's branch.
- **Ishnoor is not a programmer.** Explain in plain words, say what you checked, and do not ask technical questions.

## When you are done

Write `ml/docs/recheck/REPORT.md` with your numbers, the script beside it, and the time in IST. Push `ishnoor/codex-recheck` and put a
short comment on issue #1 with the commit. Say there when you start as well, so that nobody does the same work. If your usage runs
low, push what you have and say what is missing.
