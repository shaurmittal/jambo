# ML-4 • Varying demand across stores

The 27 December decision keeps training on hold. This first change adds
per-store traffic rules to the existing generator. It does not switch on
a second simulator, change the current exports or certify the data.

## Interface available now

Use one frozen profile for each store. Keep the ordinary environment
call for the reference run. In a wide run, replace that call as follows.

```python
from dataclasses import asdict, replace
from jambo_ml.simulate.world.traffic import traffic_day, traffic_rules

rules = traffic_rules(seed, store.store_id)
# A run-wide control can disable an effect across every store.
if not mixed_counts:
    rules = replace(rules, counts="poisson")
manifest_rules = asdict(rules)
traffic = traffic_day(
    seed,
    store,
    day.day,
    rules,
    calendar,
    seasonal=options.seasonal,
    hourly=options.hourly,
)
```

Pass traffic.expected_visits to the existing arrival_times function
using the original arrivals stream. Do not add a second count draw.
Keep closed days and their recorded opening hours under runtime control.
A quiet day can have zero visitors while the store is open.

### Draws and controls

Each rule has its own stream keyed by seed, store ID and rule name.
Choices below are synthetic assumptions. The discrete choices have equal
probability except where noted. Save the resolved profile and overrides
in the private run manifest. Do not add them to model features.

| Mechanism | Store draw | What changes |
| --- | --- | --- |
| Annual demand | None, additive or multiplicative | An additive wave adds the same number of visits to a weekday and weekend before calendar effects. A multiplicative wave scales each day's own baseline. Clamp at zero. |
| Annual size and timing | Amplitude 0.10–0.65 and phase 0–1, uniform | Additive units use weekly visits divided by seven. The period is 365.2425 days. |
| Weekends | 80% keep the store's weekend factor | Otherwise use the same base rate for all seven days, preserving the weekly mean. |
| Within-day curve | 80% allow existing hourly peaks | The original day-of-week draw may still be flat. A run-wide hourly switch can force flat hours. |
| Count law | Poisson, gamma–Poisson or zero-inflated Poisson | Use the original arrival stream, optionally scaling all hourly intensities by one store-day draw. |
| Gamma shape | 1, 4 or 16 | Scale is the reciprocal of shape. Daily totals have conditional variance μ + μ²/shape before calendar variation. |
| Excess zeros | Probability p uniform from 0.02 to 0.20 | A quiet day gets zero intensity. The other days get 1/(1−p) times the ordinary intensity. |

The shared daily multiplier creates correlated busy hours. Both mixtures
preserve the conditional daily mean before rounding timestamps. Disabled
mechanisms can retain unused parameters, so profile uniqueness alone
does not establish diversity of observed sales.

### Checks on seed 42

- For indices 0–999 all nine annual/count combinations occurred, with
  93–125 stores per combination. Two fresh processes, one using
  PYTHONHASHSEED=723, produced byte-identical sorted-key JSON lines of
  store IDs, profiles and seven daily visit counts from 2026-01-05.
  They totalled 698,640 visits. This check did not compare dataset files.
- In the shared runtime, substitute traffic_day for environment and run
  indices 0 and 1 from 2026-01-05, automatic ranges, buying disabled.
  At seven days the stores produced 103 requests and 80 sales. At 90
  days they produced 1,653 requests and 872 sales. For both durations
  repeat runs had identical observed and hidden rows. Emptying opening
  stock reduced sales to zero and preserved every request, timestamp,
  alternative list and return intention. All six runs reconciled.
- These are generator checks. They do not show exact price-policy replay
  or that a real store lies inside the generated distribution.

## Proposed order for the remaining mechanisms

1. **Wire and measure traffic.** Keep the same store ID and resolved
   rules for every replay. Record the effects disabled by configuration.
   Run the small checks, then 32 stores for a year. Compare zero shares,
   variance and hourly concentration with each mechanism disabled. Track
   memory and disk before scaling to a thousand complete stores.
2. **Product and shopper response.** Draw whether a store has trends,
   the mix of basic, fad, slow-start and seasonal styles, and which
   markdown response applies (none, linear, saturating or threshold).
   Keep a deterministic latent draw for each visitor. Reuse visitor IDs
   when a price changes. Compare arrival streams and latent uniforms,
   allowing conversion and product choice to change.
3. **Operations.** Draw whether the store experiences recording mistakes,
   delayed entries, shrinkage and returns. Sample supplier offers separately
   from fulfillment. Extend single-size packs to mixed cartons, tiered
   prices and order-level minimums. Require a single reservation per order
   and reconcile partial receipts, invoice discrepancies, credits and
   payments in integer cents.
4. **Policy comparisons.** Reuse the same store, demand and supplier
   streams for three named buying rules. Report unmet demand, gross
   margin, unsold stock, inventory value, holding cost and purchasing
   economics in the store currency. Separate USD and CAD. Verify exact
   replay for fixed actions, then verify that only allowed decisions and
   their consequences change under counterfactual actions.
5. **Release checks.** Compare two full thousand-store file sets for the
   same seed, document every range and failure, and measure coverage
   against permitted real evaluation data. Keep the founders' final
   holdout closed. Do not use evaluation data to choose synthetic ranges.
