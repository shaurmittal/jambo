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

## Store product rules, ready for integration

Use `product_rules(seed, store.store_id)` from `world.product` once per
store. Pass the result as `products=rules` to `choice.prepare`. Leave
it at None for historical runs. Store the resolved dataclass in the
private manifest and use `price_replay=True` for comparisons. Keep
passing the global trends flag. If the runtime records the hidden trend
factor, use the same effective flag, `options.trends and rules.trends`.
Either switch can turn trends off. Regional price pressure stays fixed.

All four draws use independent streams. These ranges are synthetic.

- Half the stores allow trends. This controls eligibility for a shock.
- The mix is balanced or favors one of basic, fad, slow-start or seasonal,
  each of these five profiles equally likely. A favored shape gets 70%
  of probability and the others 10% each. Draw once per style and colour
  across all its sizes. Keep appeal, scale and peak day unchanged.
  Set mix to None to replay the original shape draws.
- Response is none, linear, saturating or threshold with equal probabilities.
  For markdown fraction d and original sensitivity s, the weight multipliers
  are 1, 1 + sd, 1 + sd/(1 + 4d), or the linear rule starting at a cutoff
  of 10%, 20% or 30% (equal chances). Below the cutoff the multiplier is 1.
  Zero original sensitivity suppresses every response. Set response to
  linear to recover the previous formula.

### Development checks

With seed 42 across 1,000 store IDs, 515 allow trends. Lifecycle mixes
are balanced for 184, basic-heavy for 194, fad-heavy for 216,
slow-start-heavy for 190 and seasonal-heavy for 216. The 270 stores
assigned no response become **663 effectively insensitive stores** when
the existing zero sensitivities are included. Of the rest, 105 respond
linearly, 92 saturate and 140 have thresholds. This is a consequence of
two independent switches worth checking against observed behavior.

An in-process adapter on the wired runtime enabled product rules, traffic
rules and price replay for stores 0 through 31, 30 days starting
2026-01-05, seed 42. All 32 reconciled, covering 37,232 request outcomes
and all four assigned response shapes. No shared runtime files changed.

## Optional operating rules

Draw once per store. With the feature off use the four existing runtime
flags unchanged. With it on, use the following just before constructing
the runtime troubles object.

```python
from dataclasses import asdict

from jambo_ml.simulate.troubles import DrawnTroubles
from jambo_ml.simulate.world.operations import OperationRules, operation_rules

controls = OperationRules(
    returns=options.returns,
    shrinkage=options.shrinkage,
    receipt_errors=options.receipt_errors,
    late_entries=options.late_entries,
)
rules = operation_rules(seed, store.store_id).allowed_by(controls)
troubles = DrawnTroubles(seed, store.store_id, **asdict(rules))
```

Keep the effective rules in the private manifest. A disabled run switch
always wins. Keep the existing shopper intent, conditional rates, timing
and accounting in the runtime. Each event independently has an 80%
chance of being enabled in a store. That is a synthetic coverage choice,
not the probability of an event on any particular day.

Seed 42 gives all 16 combinations across the first 1,000 stores. Returns
are enabled in 788, shrinkage in 803, receipt errors in 808 and late
entries in 813. Two have all four off and 414 have all four on. Adding
these controls to the 32-store product trial above reconciled 37,222
requests. Later requests may change as returns and recorded quantities
feed into the owner's decisions.

## Paired year with all four settings

On the shared runtime merged at 08ea276, with the world changes through
6f67035, use the following command from ml/ to reproduce the comparison.

```bash
PYTHONPATH=src python tests/world/compare_policies.py --workers 4 \
  --stores 32 --days 365 --seeds 42 --modes traffic fixed_tastes products operations
```

The first mode uses the five earlier changes and per-store traffic rules.
Each following mode keeps the preceding changes. Fixed tastes turns on
price replay. Products adds store-specific style mix, trend eligibility
and response. Operations applies each store's four event switches.
The experiment uses an in-process adapter while the runtime switches
are being connected. No new defaults or exported columns are required.

All 128 store-years reconciled. Each mode had 1,285,729 visits, with
identical counts across modes on all 11,680 store-days. Rates divide
total missed first choices or walkaways by total requests. A substituted
purchase is a miss but does not count as a walkaway.

| Mode | Requests | First choice missed | Miss rate | Walkaways | Walkaway rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| traffic | 458,376 | 76,687 | 16.73% | 49,699 | 10.84% |
| fixed_tastes | 458,695 | 77,679 | 16.93% | 49,984 | 10.90% |
| products | 451,515 | 74,004 | 16.39% | 47,901 | 10.61% |
| operations | 451,482 | 75,053 | 16.62% | 49,192 | 10.90% |

| Change from preceding mode | Stores with lower miss rate | Higher | Same | Range of changes in percentage points |
| --- | ---: | ---: | ---: | ---: |
| Fixed tastes | 10 | 22 | 0 | −2.64 to +5.48 |
| Product rules | 21 | 11 | 0 | −4.88 to +5.46 |
| Operations | 12 | 5 | 15 | −0.93 to +3.46 |

Changing the sampling method changes the realized item sequence. For
example, store 3 has zero markdown sensitivity and 1,607 requests in
both first modes, yet misses 283 versus 371. Compare price policies
with fixed tastes on **both** sides. For store 2 the only operating
change was disabling returns. This removed units that could otherwise
come back to the shelf. Misses rose from 7,468 to 8,933. Returns, stock
and subsequent owner decisions can affect later prices and conversion.

These are development sensitivity checks. The single seed and the
assumed prevalence of operating rules do not establish retail accuracy.
Keep the reference run fixed while the checks lane evaluates coverage.
