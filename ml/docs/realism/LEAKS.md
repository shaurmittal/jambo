# Leaks: what a store's records give away

## With everything that is wired, 28 Dec 2026, 15:39 IST

The four `evy` runs, code `b54205b`. Payments and the bad fortnight were counted twice, second choices once. No margin was moved.

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Payments, points over an honest guess (margin 1) | **1.51** | **1.11** | **1.35** | **2.09** |
| A supplier's bad fortnight, points (margin 5) | 3.5 | 2.8 | 3.1 | 2.5 |
| Second choices, AUC over an honest guess (margin 0.01) | **0.011** | -0.002 | **0.012** | -0.003 |

- **Payments are over their margin on every seed, and we know why.** The attack did not get better (99.6% right before and after). The honest guess got worse: it goes by the other boxes of the order, and fails when two boxes of one order were both typed in wrong. That happens 270 times in these runs and 136 times without `record_habits`, because a careless store is careless again and again. In all 270 the payment gives the true count, and the honest guess does not.
- **Is it a leak?** A real supplier's bill also says what really came, so a real store has this knowledge too. We think that the honest guess should be allowed to read the bill. That is for the audit lane and the founders.
- **Second choices are over by a hair on two seeds, and seed 7 holds this time.** On seed 42 the attack scores 0.493, which is worse than tossing a coin, so there it has learned nothing. The warning moves from seed to seed. Codex is looking for the cause.
- **Everything else holds** on all four seeds, except that the seed is found by trying, as expected.

## With the wider shops, 28 Dec 2026, 14:37 IST

The four `wid` runs, code `76fcc08`. **Payments and the supplier's bad fortnight are inside their margins on all four seeds** (both counted twice). Second choices are over theirs on seed 7, for the third time.

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Payments, points over an honest guess (margin 1) | 0.46 | 0.66 | 0.29 | 0.92 |
| A supplier's bad fortnight, points (margin 5) | 3.2 | 3.5 | 2.9 | 3.4 |
| Second choices, AUC over an honest guess (margin 0.01) | 0.003 | **0.020** | 0.004 | -0.002 |

- **The bad fortnight** is right in 118 of 2,095 cases, and an honest guess in 48.
- **Seed 7 is too large for this machine in one piece,** so it was attacked in parts. "Lost shoppers" was done on half of the stores at a time, and holds on both halves. Everything else on that seed holds, except the seed itself, which is found by trying as expected.
- **Two checks at once on 32 wide stores need more than 15 GB.** One alone took up to 11 GB, and seed 7 more.

## With first buys sized by sales, 28 Dec 2026, 13:12 IST

The fifteen attacks on the four `fbs` runs, code `7a52b60`. **No new kind of leak, but three old ones are over their margin on some seeds.** Payments and the bad fortnight were counted twice, second choices once.

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Payments against orders, points over an honest guess (margin 1) | 0.69 | -0.05 | 0.41 | **1.19** |
| A supplier's bad fortnight, points (margin 5) | 2.4 | **6.9** | -7.7 | **8.1** |
| Second choices, AUC over an honest guess (margin 0.01) | 0.005 | **0.041** | 0.003 | 0.002 |

Over the four seeds the bad fortnight is right in 64 of 751 cases, and an honest guess in 21. Second choices went over on seed 7 before (0.027 on the `all` runs), so this may be more than chance. The seed is found by trying, as expected. No margin was moved.

## With owners who see the seasons coming, 28 Dec 2026, 11:56 IST

The fifteen attacks once more, with `season_view` on top, code `721d993`. **Nothing new leaks.** Payments are inside their margin on all four seeds (0.24 to 0.69 points), and so are second choices. A supplier's bad fortnight is over its margin on seeds 7 and 23 (7.3 and 7.1 points, margin 5). Over all four seeds it is right in 71 of 848 cases, and an honest guess in 22. The seed is found by trying, as expected. Payments and the bad fortnight were counted twice.

## With the store calendar, 28 Dec 2026, 11:40 IST

The same fifteen attacks with `store_calendar` and the two new demand habits on top, code `ishnoor/wire-calendar` `b2a9f50`.

| Attack | Seed 42 | Seed 7 | Seed 11 | Seed 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments against orders, difference in points | 0.71 | 0.67 | 0.66 | 0.34 | 1 |
| A supplier's bad fortnight, difference in points | 4.4 | **6.4** | 2.4 | **6.6** | 5 |
| Second choices, difference in AUC | 0.006 | **0.027** | -0.006 | -0.004 | 0.01 |
| The seed, found by trying | found | found | found | found | |

- **Payments are inside the margin on all four seeds.** The rows are different by chance, so this does not close the question below.
- **The bad fortnight is over its margin on two seeds.** Over all four it is right in 79 of 1,000 cases, and the honest guess in 22. So a small part of this leak is left. Without `supplier_habits` it was right in 80%.
- **Second choices on seed 7 is not a clear leak.** With ten other samples the difference is 0.008 on average, from -0.007 to 0.021. On seed 42 it is 0.005, from -0.013 to 0.026. Both averages are under the margin, but 15 of the 20 are above zero. **For the audit lane:** this row deserves a stronger test.
- **All other rows hold,** and `audit/dice.py` finds nothing shared that should not be, on four seeds.
- **Counted twice:** the payments and the bad fortnight.

## Everything on, 28 Dec 2026, 10:45 IST

All fifteen attacks on the four runs with the thirteen settings and the six new ones (`collections`, `catalog_habits`, `demand_habits`, `drawn_spells`, `owner_habits`, `supplier_habits`), code `2f5eb9b`. **Twelve hold on every seed. Three do not hold everywhere:**

| Attack | Seed 42 | Seed 7 | Seed 11 | Seed 23 | Margin of the tool |
|---|---:|---:|---:|---:|---:|
| **Payments against orders:** the true count of a box, right by the payment | 99.3% | 98.8% | 99.7% | 99.5% | |
| The same, right by the order | 98.6% | 98.6% | 98.3% | 99.4% | |
| Difference | 0.62 | 0.15 | **1.42** | 0.19 | 1 point |
| **A supplier's bad fortnight:** the exact day a late box comes | 9.9% | 6.4% | 8.1% | 6.3% | |
| The same, by an honest guess | 4.0% | 2.5% | 8.1% | 1.8% | |
| Difference | **5.9** | 3.8 | 0.0 | 4.4 | 5 points |
| **The seed, found by trying** | found | found | found | found | |

- **Payments: just over the margin on one seed of four,** as in the runs before (1.05 and 1.19 points then). On seed 11 the payment is right in 1,055 of 1,058 boxes and the order in 1,040. The margin stays where it is. An owner can do this sum too: what was paid, divided by the price of one. So the open question is whether a model should see it. The payment usually comes after the count, so a model that predicts before the bill is paid does not have it.
- **The bad fortnight stays nearly closed.** Without `supplier_habits` the day was right in 80% of the cases. Now it is 69 of 937 over the four seeds, against 33 for the honest guess. On seed 42 the tool says "leaks" for 20 against 8 of 202 cases.
- **The seed** is found because development seeds are small numbers. Seeds for training have to be large random ones.
- **Shared dice:** `audit/dice.py` with all six on, four seeds, 16 stores and 40 days. Stores share only what belongs to a region (trends, the mood about prices) or to a supplier. No two effects share dice.
- **Counted twice:** the payments and the bad fortnight, with a second program that reads the files itself. All 16 counts agreed. The other rows come from the tool alone.

## The first runs with habits

28 Dec 2026. A leak is something in the records of a store that names an answer which no real owner could know. A model that learns from it looks clever in a test and fails in a real store.

The attacks were written by the audit lane (`simulate/audit/check.py`, fifteen of them). We ran them on runs with `--owner-habits` and `--supplier-habits` (`feea9cd`), four seeds, 32 stores, 480 days, thirteen settings, and on two runs without habits.

| Attack | Without habits | With habits |
|---|---|---|
| **The day a late box comes, from a supplier's bad fortnight** | right in 80% of the cases | **right in 1% to 7%** |
| The seed of a run, found by trying | found | found |
| Lost shoppers (four attacks) | holds | holds |
| Second choices | holds | holds, see below |
| The other eight | holds | holds |

## A supplier's bad fortnight is closed by the habits

- **A separate agent wrote its own, stronger attack.** It sees all 32 stores and knows the rules of the generator and the hidden habits of the supplier. It names the exact day in 5% of 2,914 cases, where the simple attack was right in 80% before. A guess from the supplier's own past gives 2%.
- **What is left is fair:** within two days it is right in 23% of the cases, against 14% for the guess from the past. An attentive owner also sees that a supplier has a bad fortnight.
- **On seed 23 the audit's tool still says "leaks":** 7.3% against 1.6%, which is 14 against 3 of 192 cases.
- **It is still open in every run without `--supplier-habits`.** So this setting belongs in the training data.
- Not tested: the day of the second box, and whether an order will be cancelled.

## One warning was false

On seed 7 with habits the tool said that a sale shows whether it was the shopper's second choice (0.687 against 0.675). It used one sample and one shuffle. With ten others the difference is -0.009 on average and has both signs. The same on seeds 42 and 23. **For the audit lane's tool:** differences of 0.02 come from chance in this row, and its limit is 0.01, so repeat a "leaks" here before believing it.

## Shared dice

`audit/dice.py`, with both habits on, seeds 42 and 7: two stores share only the dice of a supplier, `network-habits-v1` and `supplier-habits-v1`. That is on purpose, because a supplier has the same habits in every store. No two effects share dice. Both names belong in `SHARED_ON_PURPOSE`, and both settings in `FOR_TRAINING`, when they are merged.

## Still to do

- The same again when all settings are final, on runs with large random seeds. This is the last check before the data is used.
