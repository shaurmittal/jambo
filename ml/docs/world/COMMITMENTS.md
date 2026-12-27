# V2 purchase commitments • runtime integration

Use one PurchaseLedger per store **instead of** Ledger when the core delegates purchase accounting to this module. It inherits sale, credit, refund, payment and payable handling. Physical units, simulated approval, launch state and the private delivery queue still belong to the core. A new run starts with an empty commitment book.

## Drop-in smoke test

Run from ml/ with PYTHONPATH=src. This single-order illustration advances straight to each due date. A full simulation must interleave all events by local day.

```python
from datetime import date
from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.network import deliveries
from jambo_ml.simulate.world.supply import Order

book = PurchaseLedger("s", "CAD", opening_cents=10000)
order = Order("po1", "s/a", date(2026, 1, 1), 12, Terms(500, 6, 12, 7))
book.accept(order, "supplier-1", net_days=14)
assert book.on_order("s/a") == 12 and book.reserved_cents == 6000
for event in deliveries(42, "supplier-1", order):
    invoice = book.settle(order.order_id, event, day=event.due)
    if invoice is not None:
        assert book.balance(invoice.reference) == event.received * 500
assert book.on_order("s/a") == book.reserved_cents == 0
assert book.cash_cents == 10000
```

## Daily sequence

1. Dispatch scheduled events only when the runtime clock reaches their due date. Pass the actual local clock date to settle. Keep the standard supply and network event IDs ending in /partial or /final. Duplicate or mismatched events raise ValueError. The final event must resolve all remaining units. Calling settle posts an invoice automatically for received units only. Never post it again. Stage the physical stock update and commit it once with the successful financial transition. The adapter does not provide database transactions or crash recovery.
2. Record other visible postings in chronological order. For payments and credits use invoice.reference and a distinct event ID. Reserve the receipt/ prefix for generated invoice events. Payment terms count calendar days from receipt. A cancellation has no payable and creates no cash inflow.
3. Populate Snapshot.on_order from book.on_order(variant_id). Call buying.plan with cash_cents=book.cash_cents, reserved_cents=book.reserved_cents and due_cents=book.due_through(horizon). For a conservative policy use date.max for all currently posted unpaid bills. A shorter horizon intentionally excludes later bills and can increase available funds on receipt. Never pass scheduled future invoices. Do not subtract the same reservation elsewhere.
4. Call accept once for each approved order, then enqueue network.deliveries privately. The book records decisions, it does not enforce a cash ceiling. Use the existing buying policy before acceptance. Record accepted launch orders separately as described in BUYING.md. A fully cancelled initial order may be retried with a fresh ID.

Example in cents: accepting 12 × 500 reserves 6,000. Receiving four moves 2,000 to payables and leaves 4,000 reserved. Cancelling eight releases 4,000. A payment of 2,000 clears the payable and reduces cash by exactly 2,000. See tests/world/test_commitments.py for these checks and a 500-order replay.

## Optional supplier bill matching

The standard call still invoices the accepted unit cost times the units
received. Use the optional path only with a supplied bill at receipt.
It requires a payment process that can handle disputed balances.

- Pass `bill=BillLine(supplier_id, reference, receipt_id, units, unit_cents)`
  from `world.billing` to settle. Reference identifies a **bill line**
  uniquely for its supplier, for example a bill number plus line number.
  Receipt ID is the fulfillment event ID. A cancellation alone cannot
  take a bill. Wrong suppliers, wrong receipts and reused bill lines
  fail before stock commitments change.
- The posting records the supplier's gross claim. Approved order cost and
  actual quantities control reservation release, including cancellations.
  Use the returned posting's reference for all book operations. The original
  bill line is available through `book.invoice_match(reference).bill`.
- Inspect `needs_review` even when the net difference is zero. Five units
  at 400 cents and four units at 500 cents have equal totals. They differ
  in both quantity and price. A negative difference does not create an
  invented debt. A positive difference goes on hold until credited.
- `due_through` includes disputed amounts. Limit payments to
  `payable_cents(reference)` and cash available. Credits reduce the hold
  first and do not move cash. Overpayments and duplicate credits fail.
  The runtime must schedule actual credits, retain unpaid balances and
  expose exceptions before enabling explicit bills. There is no automatic
  dispute resolution or bill generation in this path.

For four units received at 500 cents and five billed at 520 cents,
the gross liability is 2,600 cents. Up to 2,000 can be paid and 600
is held. A 250-cent credit leaves 350 disputed. A second credit of
350 clears it. Original match details remain available for audit.
