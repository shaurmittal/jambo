# Replaying a price decision

A single draw on a cumulative menu can cross a boundary between two
unchanged items when a third item goes on sale. The optional
`price_replay=True` path gives each visitor a fixed taste for each item.
An item's clock reads `-log(U) / weight`. The first clock wins. The next
three are the alternatives when the shopper will substitute. Independent
exponential clocks give the same theoretical first-choice shares as
sampling in proportion to weight. The old fallback could stop short
after twelve attempts, so alternative lists can now be longer.

The visitor key includes the seed, store and local date. A separate
versioned BLAKE2b draw incorporates the variant ID. Menu positions,
prices, quantities, process order and the other items are absent from
the draw. Keep the raw weights, since subtracting adjacent cumulative
totals can introduce rounding changes to unchanged items. Ties follow
sorted variant ID. The size, conversion, substitution and return draws
stay on their original streams. No new field goes into the observed data.

## Matched development check

From ml/ run `PYTHONPATH=src python tests/world/price_audit.py`.
The script emits the four rows below as CSV. It exits nonzero on a lost
buyer, a changed return plan, a conversion count difference between
methods or a switch to full price under fixed tastes. Use `--stores 1
--days 2 --visits 20` for a quick check.

For seeds 42 and 7, stores 0 through 7, start 2026-01-05, automatic
catalog size, default preferences, trends enabled, use the first 100
runtime visitor IDs each day for 30 days. Draw one item and then a
sample of floor(n/3) items from the launched catalog in catalog order
with the same Python Random seeded by `trial/{seed}/{index}/{day}`.
Use a fresh full-price control for each method.

| Offer | Method | Requested in both | New requests | Lost requests | Changed first item | Switched to full price |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| One at 40% off | Cumulative | 16,262 | 32 | 0 | 134 | 99 |
| One at 40% off | Fixed tastes | 16,262 | 32 | 0 | 19 | 0 |
| Third at 25% off | Cumulative | 16,262 | 992 | 0 | 1,665 | 722 |
| Third at 25% off | Fixed tastes | 16,262 | 992 | 0 | 483 | 0 |

These are synthetic requests before checkout. They do not measure sales
or estimate customer elasticity. Subsequent availability, fulfillment
and buying decisions can still differ. The invariant applies to the
relative rank of items with unchanged weights, including fallback ranks.
