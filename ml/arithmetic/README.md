# Plain arithmetic for the five engines

Step 0 of the [readiness plan](../docs/rebuild/readiness/READINESS.md), 1 January 2027. **Nothing in here learns from data.** Each rule can be worked out by hand, and the tests do just that. It changes no file of the simulator or the web app.

**What it is for:** these rules are what a trained model has to beat. Where it cannot, we do not need the model.

| File | What it answers | Matrix |
| --- | --- | --- |
| `deadstock.py` | Which shoes are slow, how many pairs are likely to be left, which size runs are broken | 3.1, 3.6 |
| `buying.py` | The usual demand, the split over sizes, how many to order, filling up to a brand's minimum, closeouts | 4.1's plain rule, 4.3, 4.6, 4.8, 4.9 |
| `stock.py` | Deliveries typed wrong, how much vanishes, what to count next | 1.5, 1.6, 1.7 |
| `suppliers.py` | How long an overdue box still takes, wrong bills, a score for each brand | 2.2, 2.6, 2.7 |
| `cash.py` | Bills that are coming, overdue bills that could be paid tonight, bills to ask a credit for, weeks left in the bank, what is free for stock | 5.2, 5.4, 5.5, 5.8 |
| `answers.py` | **Only for scoring:** what was really so, for the five questions that are ready, and why a shoe is dead or a bill late | 1.1, 3.2, 3.4, 4.1, 4.5, 3.5, 5.5 |
| `shop.py` | What one shop knew on one evening. A sale that was typed in later is not there yet | |
| `benches.py` | The same for wrong records, money, late boxes and short boxes | 1.1, 2.1, 2.4, 5.1, 5.3 |
| `rate.py` | **Only for scoring:** how wanted each shoe really was, day by day, made again from the seed. Why a shoe is dead is read from it | 3.5 |
| `ceiling.py` | How much room there is above the plain rule, by a forecaster who knows it all | 4.1, 4.5 |
| `enough.py` | How many shops a test needs | |
| `coin.py` | What a first markdown does, from runs with the setting `markdown_coin` (a patch in `docs/rebuild/readiness/trial/`) | 3.8 |
| `reasons.py` | How often each reason comes up, and whether a shop can tell | 3.5, 5.5 |
| `check.py` | Runs all of it on made-up shops and scores it | |
| `bench.py` | The test bench for the first experiment. Plain rules only, and what they reach is in [BENCH.md](BENCH.md) | |

"What would happen if" (5.10) is the simulator itself and has no file here.

## Does it say what the audit said?

On the same 60 shops (`b55f44eb`, seeds 3301, 3407, 3511). The calculators see only what had reached the shop by that evening. The audit's scripts went by the day of a sale, so small differences are expected.

| | Audit | Calculators |
| --- | ---: | ---: |
| 1.5 Typing mistakes found, of 100 | 99 | 99 |
| 1.5 Of 100 questions to the owner, right | 84 | 89 |
| 1.6 Ranking shops by what vanished | 0.87 | 0.86 |
| 1.7 Wrong dollars caught by 20 counts (best possible 29 to 31) | 10 | 13 |
| 2.2 A week overdue: middle further wait, days | 8 | 8 |
| 2.6 Wrong bills found, of 100 | 99.8 | 99.8 |
| 3.1 Slow or not, in a shop | 0.90 | 0.91 |
| 3.1 A list of 20, of 100 of the best list's dollars | 91 | 91 |
| 3.2 Pairs left, agreement in a shop | 0.78 | 0.78 |
| 3.2 Dollars that the rule says, of 100 that are left | 74 | 74 |
| 3.4 Asleep or dead, in a shop | 0.81 | 0.78 |
| 4.1 Misses for each pair wanted, 4 and 13 weeks | 0.72, 0.66 | 0.74, 0.67 |
| 4.3 Pairs at a wrong size, of 100 | 4 | 3 |
| 5.2 Payments of a month whose bill was there, of 100 | 51 | 49 |
| 5.3 Bank in 30 days by adding up, miss | 29% | 26% |
| 5.3 Bank in 30 days "as today", miss | 26% | 25% |
| 5.4 Running low, not there yet | 0.91 | 0.90 |

**Four mistakes of mine that the checks found,** all mended and with a test now: the rest of a bill that the shop had paid in part, because the brand had billed too much, counted as a late bill, a line that was missing from a box completely did not make the box a short one, a delivery typed in as *nothing* was not asked about, which lost a quarter of all typing mistakes, and pairs sold to a bulk buyer counted as vanished.

**Seven faults that the checks lane (Mac) found by reading** on 2 January, each mended with its case as a test:

| | It said | Now |
| --- | --- | --- |
| A brand's overdue 1,500 with 2,000 in the bank and 1,800 wages tomorrow | Can be paid | No: rent, wages and the like of two weeks come off first |
| Weeks in the bank of a shop five weeks old | 5.2 | 2, and nothing at all in the first four weeks |
| A shoe one week old, 4 sold, 20 left | 61 weeks of stock | 5 weeks, "too new", at the end of the list |
| What that shoe will sell in 13 weeks | 4 | 52, by its own days on sale. The bench had it right already |
| The dearest size, counted today | Count it again | Not until it moves |
| One pair in 20 weeks, sold in boxes of 12 | 12 | 12, that is 240 weeks of stock, too much |
| 4,800 short | 0 free | 0 free, and 4,800 short |

And pairs that a brand took back no longer count as vanished, where the shop knows of the deal.

**What the counting list is worth over a month.** Measured on 55 shops of `b55f44eb`: 20 sizes counted each week, five weeks in a row, starting a year in. The old list named the same sizes again (95 of 100 on the later lists) and found 16 of 100 wrong dollars. The new one found 40, and 22 of 100 on its later lists were repeats, because they had moved. "Found" is against the wrong dollars of the first evening, and new mistakes of those weeks count too. The counts are only noted: nobody corrects the record in the made-up shop, so this is not what a shop would save.

## What was not checked

- **Nothing here has met a real store's file.** The bill check needs a bill line for each size. Many real bills have one total.
- **How many to order, the brand's minimum and closeouts** have tests worked out by hand, and no run in which a shop follows them. What they earn is unknown.
- **The brand score and broken runs** were tested by hand and not scored here.
- **The numbers in the rules** (half a pair, ten boxes of pull, two days of grace, 13 weeks) are plain choices and were not tuned.

## How to run it

From `ml/`:

```bash
uv run python -m pytest arithmetic/tests
```

```bash
PYTHONPATH=src uv run python -m arithmetic.check ready-3301 ready-3407 ready-3511
```

The second needs the shops, which are in no repository. READINESS.md says how to make them.
