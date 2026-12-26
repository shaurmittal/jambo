# V2 published prices and matched offer tests

Use prices before choice.prepare and again at checkout via the same immutable price snapshot. The core still owns acceptance, clock, inventory, observed sales and return processing. No changes to V1 or the existing V2 interfaces are required.

```python
from datetime import date, timedelta
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.shopper import preferences
from jambo_ml.simulate.world.promotions import Campaign, prices

day = date(2026, 1, 1)
store = business(42, 0)
rows = catalog(42, store, day)
offer = Campaign(store.store_id, day, day, day + timedelta(days=3),
                 2500, rows[0].style_id)
published = prices(store.store_id, day, rows, [offer], accepted={})
menu = prepare(42, store, day, rows, preferences(42, store),
               discounts=published.discounts)
request = menu.choose("arrival-37")
assert published.discounts[rows[0].variant_id] == 2500
```

* To draw one possible offer at a review date, call campaign(seed, store.store_id, day, rows). Equal choices of no offer, storewide, style and style-colour. A launched style-colour pair is drawn uniformly for targeting. That weights styles with more colours more heavily. Equal choices of 15%, 25% and 40% off, lasting 1, 3, 7 or 14 local days. These are test assumptions. Review frequency belongs to the caller. Evaluate once per review date, retain the proposal only when accepted and never reveal unpublished proposals.
* Publication and start dates are inclusive. Stop is exclusive. No retroactive discount for late publication. For sub-day changes, supply only visible offers and rebuild the menu on the visibility event. Pass only already effective, approved absolute markdowns in accepted. Do not pass all buying.plan proposals. Expire or clear accepted entries in the runtime. Highest effective discount wins. Discounts never stack. After expiry a still-active underlying markdown resumes.
* Include all ranged variants even if unavailable. Never pass inventory to determine appeal. Call prepare with original list prices and the discount mapping exactly once. For checkout look up published.cents[sold_variant_id] **after** resolving alternatives. Store that amount on the sale line and refund against the original amount even after the campaign expires. Final prices round half up to integer cents with a one-cent floor. Free gifts are excluded. Future launches have no price entry. No sale if the core cannot fulfill the intent.

## Reproducible paired audit

From ml/ run `PYTHONPATH=src python -m jambo_ml.simulate.world.promotion_audit`. The default uses 32 stores with 200 identical probe IDs each per arm, seed 42, January 1 2026. Each arm promotes the first style across colours. It holds visits fixed, skips checkout and counts first choices. Do not use these as sales, causal estimates, or historical training rows.

| Discount | Requests | Promoted style | Other styles | Additional requests vs control |
| --- | ---: | ---: | ---: | ---: |
| 0% | 2261 | 82 | 2179 | 0 |
| 15% | 2272 | 95 | 2177 | 11 |
| 25% | 2278 | 104 | 2174 | 17 |
| 40% | 2294 | 118 | 2176 | 33 |

The audit also compares simulated first-choice IDs for identical visits. Switching counts depend on how the random draws are paired. The V2 choice rule can change which item is chosen as selection weights move. An increase in promoted requests alone does not measure incremental store demand. Neutral-response stores must have identical intents in every arm.
