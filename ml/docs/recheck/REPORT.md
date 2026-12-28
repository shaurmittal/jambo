# Independent check of careful refills

## First checkpoint, 28 December 2026, 23:32 IST

**Incomplete.** The two runs for seed 42 are complete. The other six runs and the review of the rule are pending. I have not read the first team's results. All runs use simulator commit `cad3466`. Only the careful refill switch changes within each pair.

| Seed 42, 32 stores | Without | With |
|---|---:|---:|
| Median share of first choices missed | 15.6093% | 19.0556% |
| Stores missing more than 30% | 3 | 6 |
| Stores meeting the brief’s broken-store test | 1 | 1 |
| Closed before day 365 | 1 | 1 |
| Units sold before returns | 411,459 | 404,273 |
| Median closing stock divided by day 85 stock | 1.006997 | 0.988091 |
| Stores with a growth ratio | 31 | 31 |

Missed share rose in 28 stores, fell in 1 and was unchanged in 3. These results cover only one seed. The two readers agreed on every input count for each store. The summary calculations use the same formulas.

Run `bash docs/recheck/generate.sh` from ml at the specified commit with this folder present. Then run `python docs/recheck/recount.py` and `python docs/recheck/verify.py`. The first reader groups the raw tables. The second reads batches row by row and compares the underlying counts. No generated data is included.
