# V2 buying for the shared runtime

Use once per store per local decision day instead of running the single-line policy separately. Snapshot contains only recorded data available at that decision. The caller chooses announced launch dates from a visible catalog. Never reveal hidden preferences, future sales or unannounced products.

```python
from datetime import date, timedelta
from jambo_ml.simulate.world.buying import Line, buyer, plan
from jambo_ml.simulate.world.merchant import Snapshot, Terms

day = date(2026, 1, 1)
row = Snapshot("store-0/style-1/black/M", day, 0, 0, 0, 0, 50000)
line = Line(row, Terms(1000, pack=6, minimum=8, lead_days=7),
            announced_launch=day + timedelta(days=7))
proposal = plan(42, "store-0", day, [line], buyer(42, "store-0"),
                cash_cents=100000, due_cents=10000, reserved_cents=5000)
assert len(proposal.orders) == 1
```

1. Pass the current ledger cash, unpaid invoices due within your chosen horizon and open commitments not included in those invoices. Snapshot.budget_cents is an additional per-line cap. The shared buffer applies after subtracting obligations. Feed only the current local date and unique store-prefixed variant IDs.
2. Established replenishments are prioritized by units sold over 28 days. First buys use the next priority and tie-break by variant ID. The initial order becomes eligible one promised lead time before announced launch. If the horizon starts late, delivery may miss launch. Pack and line minimum constraints always apply. Opening units remain independent. Initial buys bypass the routine review and skip schedule. Set launch_packs to zero for a no-launch-buy control.
3. Orders are proposals. On simulated acceptance, increment outstanding units, reserve cents and persist launch_ordered on that variant for its lifetime. Deduplicate by order ID. A full cancellation without a receipt can be retried on a later date by clearing the flag. Never clear it on ordinary sell-through. Release reserved cents on cancellation or convert them to invoiced obligations on receipt. Deferred IDs only cover proposals rejected during final allocation. Recounts and discount proposals require the runtime to decide and apply outcomes.
4. The buyer draw uses equal choices of 1, 3, 7 or 14 review days, 0%, 10% or 35% skip probability, 1, 2 or 4 launch packs and 0%, 10% or 30% buffer. These are experimental assumptions. This is a simulated purchasing policy, not a validated recommendation to a merchant.

See tests/world/test_buying.py for competing lines, stale data rejection, launch timing and shared caps.
