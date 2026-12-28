# Independent check of careful refills

## Job 1, recorded before comparison, 29 December 2026, 00:35 IST

**The rule slowed stock growth but more shoppers missed their first choice.** In the same 128 simulated stores, the missed share rose in 102, fell in 10 and stayed the same in 16. Stores sold 20,909 fewer units overall, down 1.38%. The number missing more than 30% of first choices doubled. These are simulated outcomes.

I did not see the other team's results before making this count. The only setting changed between each pair was `careful_refills`. The simulator was pinned to `cad34665ac40c00dc0247cbd42a58f59dc082b62`.

| Measure | Without | With |
|---|---:|---:|
| Median first choices missed | 18.0066% | 19.8639% |
| Stores missing more than 30% | 13 | 26 |
| Stores meeting the brief’s broken-store test | 1 | 1 |
| Closed before day 365 | 2 | 2 |
| Units sold before returns | 1,519,026 | 1,498,117 |
| Median stock ratio, day 365 divided by day 85 | 1.120642 | 1.074111 |
| Stores included in growth | 126 | 126 |

Each row below covers 32 matched stores. Paired columns show without → with. The last three columns count changes in missed share using unrounded fractions.

| Seed | Median missed | Over 30% | Broken | Closed | Sold | Median stock ratio | More | Fewer | Same |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 42 | 15.6093% → 19.0556% | 3 → 6 | 1 → 1 | 1 → 1 | 411,459 → 404,273 | 1.006997 → 0.988091 | 28 | 1 | 3 |
| 7 | 19.7647% → 22.1011% | 4 → 8 | 0 → 0 | 0 → 0 | 536,031 → 531,030 | 1.374773 → 1.229296 | 26 | 3 | 3 |
| 11 | 18.2209% → 19.3896% | 3 → 6 | 0 → 0 | 1 → 1 | 240,174 → 236,589 | 1.207192 → 1.244019 | 24 | 2 | 6 |
| 23 | 16.6356% → 18.9810% | 3 → 6 | 0 → 0 | 0 → 0 | 331,362 → 326,225 | 1.060292 → 1.019638 | 24 | 4 | 4 |

### How I counted

I paired stores by seed and store ID. A substitute or no sale counts as a miss. Requests from shoppers who stayed home count in both misses and total requests. An evening with both an order and a postponement counts once, as short of money. The brief calls a store broken if misses exceed 50%, or exceed 30% with postponements on at least 90% of ordering or postponement evenings.

Every store had requests and at least one ordering or postponement evening. The last store day determines closure. For growth I replaced negative item counts with zero before adding stock on March 30, 2026 and January 4, 2027. Every open store had a positive starting count. The overall medians use individual stores.

From ml at the pinned revision with this folder present, run `bash docs/recheck/generate.sh`, then `python docs/recheck/recount.py`, `python docs/recheck/verify.py` and `python -m pytest -q docs/recheck`. The first reader groups the raw tables. The second reads batches row by row, counting correct purchases and subtracting from the total. All 256 sets of per-store inputs agreed. The summary formulas are shared. Both example tests passed.

This workspace had no Git remote. I retrieved the brief and pinned files via GitHub, checked all 125 source file hashes, and ran the generator in Bash with Python 3.13.5 and the installed locked versions of Polars, PyArrow and NumPy. The offline uv cache could not complete a fresh sync. No generated rows are included.
