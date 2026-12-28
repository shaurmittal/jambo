# Opening stock and the owner's traffic estimate

This updates the range and stock sections of CATALOG-HABITS.md. The
catalog without habits retains its previous behavior. The original 13
settings and their reference outputs require no change.

## Integration

When catalog habits are enabled, use the **same** habits in both catalog
calls, the private range manifest and the realism gate. Both range
functions now accept the optional keyword argument `habits`. If the
runtime uses None to indicate disabled habits, omit the argument in that
case. The default is the neutral profile.

```python
draw = drawn_range if options.store_range else usual_range
range_args = {} if habits is None else {"habits": habits}
ranged = draw(seed, store, **range_args)
```

Keep `ranged.weekly_requests` as the original baseline for private
reconciliation. The owner estimate affects the wanted style count before
limits. It does not change the shopper stream, the range factor or an
explicit style count. Multiplying twice would amplify the owner's error.

## Guard against extreme opening stock

When a specific cover in weeks is drawn, cap the **realized units** after
drawing colors, sizes, omissions, launch dates and integer quantities.
The limit uses a separate store stream (`opening-limit-v1`) and is uniform
between 40 and 52 weeks of baseline requests. Forty is the top of the
existing planning range. Fifty-two is the proposed one-year guard rail.
This interval is a simulation assumption pending merchant evidence.
The cap applies before any deliberate runtime stock multiplier.

A single exact ceiling would make the capped total almost a direct
measurement of demand. Drawing the ceiling per store removes that fixed
ratio, but opening stock still carries substantial information about
demand. This guard uses hidden baseline demand inside the generator.
Never give the baseline, the private limit or its seed to a model.

Scale the opening units proportionally with integer division and assign
leftover units to the largest remainders, breaking ties by variant ID.
The result does not depend on row order. Nothing is allocated to a
zero-stock row. The owner's eye then redistributes within sizes as before.

## Paired catalog check

Use the 800 synthetic stores from the checks team's 28 December panel.
These are opening catalogs, with no shopping or model training.
Run `PYTHONPATH=src python tests/world/opening_check.py` from `ml/`.
To repeat on the earlier shared commit `d91b9d5`, omit the new keyword
from the check's call to `drawn_range` only.

| Measure | Earlier habits | Revised habits |
| --- | ---: | ---: |
| Stores above 52 weeks | 39 | 0 |
| Maximum weeks | 107.44 | 51.71 |
| Median weeks | 10.93 | 10.90 |
| 95th percentile weeks | 50.84 | 43.39 |
| Log style count correlation with log requests | 0.861 | 0.834 |
| Log unit count correlation with log requests | 0.827 | 0.836 |
| Joint in-sample R² for log requests | 0.834 | 0.796 |

The two counts together still explain roughly four fifths of the variation
in this sample. Unit count alone became slightly more predictive. This
reduces one shortcut and limits extreme openings. It does not establish
that the generator is suitable for training.
