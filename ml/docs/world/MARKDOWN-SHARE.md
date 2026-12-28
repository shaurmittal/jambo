# Which stores can respond to a price cut?

Use `world.markdown.markdown_profile` to draw the shopper policy and product
rules together. The optional `markdown_response_share` is a probability from
0 to 1. Leave it at `None` for exact historical behavior. No new probability
has been selected for a run.

## Integration for the shared runtime

At the point where assembly draws product rules, call

```python
from jambo_ml.simulate.world.markdown import markdown_profile

policy, products = markdown_profile(
    seed,
    store,
    store_product_rules=options.store_product_rules,
    markdown_response_share=options.markdown_response_share,
)
```

Pass this policy to WorldDemand and use these products in both the resolved
manifest and the demand source. A second call to preferences would lose the
change. The same joint draw belongs in profile reconstruction for variety
and forms. Keep the policy private. When adding the CLI option, use
`--markdown-response-share` with no value selected by default, reject
nonfinite or out-of-range values, distinguish zero from omission, and
record explicit overrides in run identity. The helper alone does not
enable the option in the shared command.

## What the share means

Half the usual shoppers have positive sensitivity. With product rules on,
three quarters of the response curves also allow a lift. Both conditions
must hold, giving 37.5% in expectation. Without product rules the default
is 50%. The helper changes only the fraction of previously active or
inactive stores needed to reach the requested probability. A higher share
keeps every previously active store active. Newly enabled stores keep any
existing positive sensitivity or active response shape. Missing ones use
the same ranges as the usual positive draws on separate random streams.

The measure is a multiplier above one at 30% off, which reaches every
current threshold. At a smaller discount some threshold stores will
remain unchanged. A larger multiplier need not mean an additional sale.
A shopper may switch products, find no stock or already intend to buy.
Actual lift requires a separate paired replay.

## Development check

First 1,000 profiles per seed with store product rules enabled. Values are
counts, so a 50% setting need not select exactly 500 stores.

| Requested share | 42 | 7 | 11 | 23 | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Default | 337 | 404 | 386 | 354 | 1,481 |
| 0% | 0 | 0 | 0 | 0 | 0 |
| 25% | 216 | 262 | 249 | 240 | 967 |
| 50% | 474 | 515 | 502 | 503 | 1,994 |
| 75% | 738 | 743 | 759 | 756 | 2,996 |
| 100% | 1,000 | 1,000 | 1,000 | 1,000 | 4,000 |

The tests replay the same visitors under full and reduced prices, check
thresholds and verify that conversion, returns, substitution, trend and
lifecycle settings are unchanged. From `ml/`, run
`PYTHONPATH=src python -m pytest -q tests/world/test_markdown_share.py`.

A separate replay on the shared world at `d91b9d5` used stores 0 through
31 for each of those seeds, the default catalog rows launched by 5 January
2026 and 100 visits per store with IDs 0 through 99 as strings. With
`price_replay=True`, every full-price intent was identical across the
four settings below. The count is the number of nonempty results from
`prepare(...).choose(visit_id)` before checking stock.

| Share | Full price | Every offered item 30% off |
| --- | ---: | ---: |
| 0% | 4,579 | 4,579 |
| Default | 4,579 | 5,341 |
| 50% | 4,579 | 5,656 |
| 100% | 4,579 | 6,811 |

This is a controlled check of the mechanism using an artificial uniform
discount. It does not estimate a promotion's effect on a real store.
