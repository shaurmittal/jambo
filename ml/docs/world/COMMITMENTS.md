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

### Synthetic billing errors and credits

Use `billing_rules(seed, supplier_id)` once per supplier. The four
independent draws choose an error kind (none, price, quantity, mixed),
a per-receipt error probability (1%, 5%, 10%), the chance of a credit
(50%, 90%, 100%) and a delay (0, 7, 14, 30 calendar days). Choices
within each set are equally likely. Mixed errors choose one of the two
kinds equally. A quantity error adds a unit. A price error adds 5% of
unit cost rounded half up, at least a cent. The generated errors are
overcharges only. Explicit BillLine inputs can model undercharges too.
These are stress assumptions shared by a supplier across its stores.

At receipt, call `bill_for_receipt(seed, supplier_id, order, event, rules=rules)`.
It returns None for pure cancellations. Pass the result to settle.
For each nonempty invoice retrieve `book.invoice_match(invoice.reference)`
and call `scheduled_credit(seed, invoice, match, rules=rules)` exactly
once. Keep the resulting posting, if any, private until its day. Post
it through the existing book. A same-day credit follows the invoice.
Make no additional manual credit for the same discrepancy in this mode.
Recompute payable amounts at payment time. Keep unresolved holds on the
book after the undisputed amount is paid. A zero payable amount requires
no payment posting. Leave the original no-bill path unchanged by default.

### Reproduce the supplier check

From ml/ run `PYTHONPATH=src python tests/world/carton_audit.py`. Each
quote in the [carton trial](SUPPLIERS.md#development-trial) gets a fresh
book, actual store currency and opening cash equal to the quote. Run
all events through the last due date, paying the undisputed part only.
Final cash must equal cancelled units at contracted cost. Open orders and
reservations must both be zero. Outstanding payables must equal holds.

Two processes with different hash seeds agreed on all 2,346 quotes and
13,495 invoices. There were 373 discrepancies. Credits resolved 276
and 97 remained on hold. These counts include multiple mutually exclusive
quotes for the same store. They do not estimate real invoice error rates.

## A recount signal from visible records only

The financial match above uses an actual delivery in the simulator.
The separate `world.receiving.review_receipts` check can operate on
what the store has recorded. Pass observed purchase orders, receipts
and postings, with a timezone-aware `as_of` cutoff. For each delivery,
compare its typed quantity times agreed unit cost to the matching gross
invoice. Match within the same run and store using the order ID and
the supplier's receipt reference. Recheck separately for each partial
delivery. A payment or credit does not rewrite the original bill.

Only return a flag after **all three** records are available. A flag
means check the receiving slip, the shelf and the supplier bill. It
cannot establish who made a mistake. Do not change inventory or release
a payment automatically. Missing invoices and unlinked orders cannot
be evaluated yet. Duplicate records fail explicitly. This assumes the
synthetic reference format and excludes freight, taxes and price changes
outside the agreed order price.

### Why it matters

The 32-store Linux reference report's longest recorded stockout lasts
312 days. In store 27 the black size 6 of style 3 launched on 27 February
2026. The order for one unit cost 10,485 cents. The 31 March receipt
recorded zero units and zero cancellations. That evening an invoice for
10,485 cents became available. A review could start then, before the
30 April payment. Hidden records confirm a unit was present on 280 of
the 312 evenings. Only 32 were actually empty. The sole first-choice
request was on 18 March, before receipt. This case shows a stale stock
record, not evidence of 280 days of lost sales.

### Development evidence

From ml/ run `PYTHONPATH=src python tests/world/receipt_audit.py RUN_FOLDER`
on the seed-42, 32-store reference dataset with ordinary billing. The
script computes both flag sets before opening the hidden error table.
The extra bill amounts are applied in memory only.

| Check | Findings |
| --- | --- |
| Original records | 35,968 order lines, 39,499 delivery records, 37,185 invoices. All 1,117 entry errors flagged, including 123 typed as zero. No extra flags. |
| Artificial supplier overcharges | Independently add one unit at cost to about 10% of invoice amounts. 3,716 bills change, of which 113 also have a receipt error. |
| Combined errors | 4,693 flags. Of those, 3,603 have a billing error only. On 27 other deliveries the two errors offset and no disagreement is visible. |

Exact matching in the first row follows from a simulator that generates
exact invoices independently of entry mistakes. The second trial shows
why a mismatch is useful for review but insufficient for correcting a
count. Neither trial establishes accuracy on real stores.
