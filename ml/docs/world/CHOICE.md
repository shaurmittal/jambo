# V2 shopper API • integration for Shaurya

On the branch `ishnoor/simulation`, use this example from ml/ with PYTHONPATH=src. Use the existing V1 shopper OR this API for an arrival. Never call both. V1 remains available unchanged.

```python
from datetime import date
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.shopper import preferences

seed, day = 42, date(2026, 1, 1)
store = business(seed, 0)
rows = catalog(seed, store, day)
policy = preferences(seed, store)
offers = prepare(seed, store, day, rows, policy, discounts={rows[0].variant_id: 2500})
request = offers.choose("arrival-1")
```

Create one menu per store and day, rebuild for any change in offered products or published discounts. Reuse it for all arriving shoppers in that period. Pass the full ranged selection including empty shelves, with undiscounted prices. Discount keys are variant IDs, values are integer basis points (2500 means 25% off). The core must apply the accepted discount to the price of the actual sold variant at checkout. V2 keeps the same Intent type as V1 and returns None for no request.

For price comparisons enable [fixed tastes](PRICE.md) in both arms.
Store-specific [product rules](MECHANISMS.md#store-product-rules-ready-for-integration)
are also optional. The following description covers the historical defaults.

Size is drawn before the offered selection is checked. Among eligible same-size variants, scores come from LIFECYCLE.md. Multiply each score by 1 + response × discount fraction. The ratio of discounted to base total scores multiplies conversion, capped at one. This allows shifts within size and an assumed increase in conversion. The weighted draw picks first choice. A willing shopper receives up to three alternatives by weighted sampling with duplicates removed, with a deterministic fallback if 12 attempts only pick the first choice. Only a fulfilled sale can produce a return.

Run paired controls with identical seed and arrival IDs. The ID must be unique across the entire local day. Changing physical stock alone must never change an intent. Do not use hidden preferences, simulated demand weights or future stock as model inputs. The response equation is an unvalidated assumption. Multi-item baskets and causal pricing estimates are outside this module.
