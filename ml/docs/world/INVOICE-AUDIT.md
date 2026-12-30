# What a supplier invoice can reveal

## Decision

Use the three-way comparison to queue a receipt for review. A positive
gap alone cannot assign blame, authorize withholding payment or measure
a supplier's error rate. It can mean the store recorded too few units.
A receipt entered too high can also conceal an inflated invoice.

Keep payment and credit outcomes out of any prediction made at invoice
time. Under the simulated settlement rule the owner knows the delivered
quantity even when someone miskeys it. Dividing eventual payments by the
order price can therefore expose the physical quantity. The ability to
recover it is a consequence of how this simulator pays suppliers. It is
not evidence that a real merchant has that information at intake.

## Scope

Run each simulated store separately. Join the purchase order, receipt
and gross invoice by supplier and delivery. Reject records that only
became visible after invoice posting, including later on the same day.
The audit fails if any invoice is missing evidence. These generated runs
have complete joins. In live data missing records would need their own
pending queue. Deliveries without invoices are outside this denominator.

Freeze the visible flags before reading any hidden receipt errors,
payments or credits. A positive alert means the invoice exceeds the
recorded units times the agreed unit cost. The audit scores that alert
against the units actually delivered. A correct alert can still have
the wrong amount. All excess amounts are gross, before supplier credits.

## Matched settings on the same seed and store panel

The original runtime is `406f9d5`. The revised runtime is `4a1cfc9`.
The weekend target is a probability across stores. Samples vary.

| Invoice audit | Original weekends | 27% target |
| --- | ---: | ---: |
| All invoices | 168,303 | 167,844 |
| Entered with the wrong quantity | 4,197 | 4,172 |
| True overcharges | 10,467 | 10,463 |
| Positive discrepancies | 12,356 | 12,355 |
| True alerts | 10,355 | 10,351 |
| Correct invoices flagged | 2,001 | 2,004 |
| Overcharges hidden by an exact match | 26 | 26 |
| Overcharges with a negative discrepancy | 86 | 86 |
| Invoices with a payment by year-end | 153,982 | 153,478 |
| Payment at invoice close | 64 | 64 |
| Payment at a subsequent close | 153,918 | 153,414 |
| Paid invoices with receipt entry errors | 3,815 | 3,785 |
| Precision | 83.81% | 83.78% |
| Recall | 98.93% | 98.93% |

In both runs the payment on every paid invoice equaled physical units times the
order price, including every paid invoice with a mistyped receipt.
An unpaid disputed balance can remain. Some suppliers allow zero days to pay. Even a join restricted to the
invoice timestamp can expose the outcome of that same closing process.
For a decision before settlement use only the order, receipt and gross
invoice. Keep the settlement out even if both timestamps are equal.

This exercise measures a possible shortcut. It does not show that a
trained model used it, and these rates do not estimate merchant accuracy
in the field.

## Reproduction

Run from the shared `ml/` checkout with the trial scripts in `tests/world`.
The audit uses the 12 switches listed in `launch_carton_trial.py` plus
the optional weekend change. The first day is 5 January 2026. Each
setting uses the first 32 stores on seeds 42, 7, 11 and 23 for 365 days,
including the opening period.

```bash
PYTHONPATH=src python tests/world/invoice_signal_audit.py --workers 5
PYTHONPATH=src python tests/world/invoice_signal_audit.py --workers 5 --flat-weekends-27
```

Sum counts across the eight seed and currency rows within one run.
Sum cents only within each currency. The output contains aggregate
diagnostics, no row-level training examples.

## Do the current demand baselines read those fields?

On `4a1cfc9`, the sales inputs stayed identical after removing all cash
and posting rows from a temporary synthetic fixture. The test exports
twice, checks that the data versions differ, then compares the entire
sales table and each of five forecast histories at both style/color and
variant level. The example uses two stores, 262 days and seed 42. It
checks that the fixture actually includes invoices and payments.

This covers direct use in the current demand history builder. Cash can
still affect purchasing and therefore sales during simulation. It also
does not establish that future invoice models or other readers of the
full export exclude settlement outcomes. No model is fitted by the test.

```bash
PYTHONPATH=src python -m pytest -q tests/world/test_settlement_isolation.py
```
