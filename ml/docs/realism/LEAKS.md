# Leaks: what a store's records give away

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
