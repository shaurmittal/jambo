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
offer = Campaign(store.store_id, day, day, day + timedelta(days=3), 2500, rows[0].style_id)
published = prices(store.store_id, day, rows, [offer], accepted={})
menu = prepare(42, store, day, rows, preferences(42, store), discounts=published.discounts)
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
| 0% | 2261 | 165 | 2096 | 0 |
| 15% | 2286 | 198 | 2088 | 25 |
| 25% | 2310 | 216 | 2094 | 49 |
| 40% | 2341 | 251 | 2090 | 80 |

The audit also compares simulated first-choice IDs for identical visits. Switching counts depend on how the random draws are paired. The V2 choice rule can change which item is chosen as selection weights move. An increase in promoted requests alone does not measure incremental store demand. Neutral-response stores must have identical intents in every arm.

## The two sales of everything (1 January 2027, 00:59 IST)

With the setting `reasoned_sales` most owners hold a sale of the whole shop at most twice a year (`world/reasoned_sales.py`): none for a quarter of them, one at Thanksgiving for half, and a second one in the summer for the last quarter. **Every one of them began on 27 November or on 15 July, in every shop and every year** (second audit of the rebuild, finding 8). In 2026 that is the Friday after Thanksgiving, but in 2027 it is a Saturday and in 2028 a Monday. And all shops together had one spike on one day.

- **The Friday after Thanksgiving goes by the year.** Half of the owners begin on it. The others begin on a day from a week before it to the day after.
- **The summer sale** begins on a day up to three weeks before or after 15 July.
- **An owner keeps their day,** counted from the same Friday or from 15 July, every year.

How many begin when is **our assumption**. No setting is new, and nothing changes with `reasoned_sales` off. Not tried in whole shops.
