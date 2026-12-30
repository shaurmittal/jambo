# V2 style weights for the demand engine

Import from `jambo_ml.simulate.world.lifecycle`. Call `state = market(seed, store.timezone, day)` once per local day. For each launched variant compute `weight(seed, variant, day, state)`. Normalize within a shopper's requested size across all ranged choices, including empty shelves. Recompute when the selection changes. Keep V1 for a uniform-choice control. This is hidden simulator state, never a forecast feature.

Use one size draw from store.size_weights. Each style-colour gets a shared appeal across sizes. A prelaunch item scores zero. These scores change mix only. Do not multiply expected store visits or apply price effects twice. Use Market(0, 0, 1) to disable regional effects. When using V2's prepared shopper API it handles all these weights internally.

Experimental assumptions, deliberately uncalibrated:

* Equal choice of flat, fad, gradual adoption and annual profiles. Appeal is a lognormal draw with log mean 0 and log standard deviation 1.1, clipped to 0.05–15. Fads have a 7–90 day half-life and a 0.04 floor under a 3-unit launch boost. Gradual adoption uses a 7–90 day time constant rising from 0.08 to 1. Seasonal amplitude is 0.88 with peak day 1–365.
* A timezone is a crude synthetic region. Shared 91-day blocks draw price pressure from 0, 0, −0.5, 0.6 or 1. Appeal scales by (list price in currency units / 100) to the negative pressure power. Fourteen-day blocks select one of eight style groups with a factor drawn from 1, 1, 1, 0.2, 5 or 5. Each shop assigns its styles to hidden groups independently. Styles in the affected group share the regional shock even when their printed numbers differ. These blocks do not model actual historical events.
* This does not estimate causal discounts, local demand or price sensitivity. Use matched seeds with effects disabled and compare held-out scenarios later.

These are the settings of every store when no habits are given. With [demand habits](DEMAND-HABITS.md) a store draws its own spread, ageing and pull of trends, and with `drawn_spells=True` a region's trends and moods begin on no fixed grid.

## Bulk menu preparation check

The trend group is a pure function of seed, store ID and style ID. A bounded cache of 8,192 entries reuses that result across colours, sizes and days within a store. Market state and daily weights are still recomputed.

From ml/ on Python 3.13, use the following before and after changes to the offer code. Pick a new temporary output file for each run.

```bash
snapshot=$(mktemp)
PYTHONPATH=src python -m jambo_ml.simulate.world.menu_benchmark > "$snapshot"
echo "$snapshot"
```

Compare the two files using cmp on the same Python version. The benchmark prints 3 × 360 synthetic menu representations, roughly 11 MB, and reports time to stderr. Never commit snapshots. The workload covers seed 42, six stores and 60 consecutive days from 2026-01-01, or 72,736 active variant-days per pass. The timing includes formatting and writing menus. It excludes arrivals, checkout, inventory, Parquet and training. Run on the target hardware before estimating bulk throughput.

## Isolating fortnightly trends

The generated multiplier now tops out at 5×. It is an uncalibrated stress
assumption about relative appeal. The earlier 12× shock can be replayed
with `legacy_spikes=True` in market. Both modes use the same random draws
for price pressure, group and shock timing. Manually constructed Market
objects can still express larger shocks for controlled tests.

Use `prepare(..., trends=True)` for the capped scenario. The earlier
runtime omits both trends and state, which preserves the old 12× draw.
When auditing that older run use `market(..., legacy_spikes=True)`.
With an explicit state the caller controls the multiplier.

Pass `trends=False` to prepare to neutralize both downward and upward
shocks while retaining regional price pressure and individual lifecycles.
This also works when the caller supplies a Market. Record the setting in
the run manifest. For the hidden report, use the store's own calendar day
and the same settings as the demand engine.

```python
from jambo_ml.simulate.world.lifecycle import market, trend_factor

state = market(seed, store.timezone, local_day, trends=trends)
factor = trend_factor(seed, variant, state)
```

A multiplier of one means this variant is unaffected. A factor above one
marks an upward shock. A factor below one marks a downward shock. As in
weight, factor concerns style group membership only. Check launch dates
separately when evaluating variants outside the request log.
