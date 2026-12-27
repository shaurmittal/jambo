# Do returns explain why some stores have fewer empty shelves?

**In the generator, putting sellable returns back reduced empty shelves
in all 32 stores compared with refunding without restocking.** Relative
to disabling returns entirely, ordinary returns reduced empty shelves
in 31 stores. This is a controlled test of the simulator. It cannot tell
a retailer which return policy to adopt.

The checks team found an association between return probability and
empty shelves in its thousand-store report. I tested the mechanism with
three runs for each of 32 seed-42 stores. Each ran for 365 days from
2026-01-05 with the reference owner, traffic and catalog. Daily visitor
counts were identical within each set. All 96 store-years reconciled.
The ordinary run's empty counts and denominators also matched the
observed Parquet snapshots from the separate Linux reference run, store
by store.

| Scenario | Returns | Restocked | Recorded empty | Physically empty | First choice missed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ordinary returns | 48,260 | 43,355 | 3.91% | 3.98% | 11.61% |
| Returns disabled | 0 | 0 | 5.15% | 5.23% | 14.90% |
| Refund without restocking | 46,386 | 0 | 5.34% | 5.42% | 15.11% |

## Measurement

Use the checks team's first complete Monday after 90 days and all
complete weeks through the end of the run. This gives 39 weeks from
6 April 2026 through 3 January 2027 inclusive. Each scenario contains
1,523,886 variant-days. Recorded empty is the share with closing stock
at or below zero, pooled across stores. The median of individual store
rates is 4.06%, 5.25% and 5.39% respectively. The other two percentages
are hidden diagnostics. Physical empty counts zero actual units at
close. Misses include substitutions and walkaways as a share of requests.

Refund without restocking changes the sellable share from 90% to zero
inside a trial worker. All other rules stay fixed. The owner can still
respond to stock and cash. The same visitor may face different prices
and later purchases can change, so return counts need not match.

## The exception matters

Store 3 had exactly 1,273 requests in each case. All amounts below are USD.
Days with a deferral count only lines recorded by the reference runtime,
which omits refills rejected before allocation.

| Store 3 | Recorded empty | Misses | Units received from suppliers | Days with a deferral | Minimum closing cash |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ordinary returns | 10.49% | 333 | 732 | 46 | $6,066.45 |
| Returns disabled | 9.79% | 207 | 1,099 | 0 | $11,637.41 |
| Refund without restocking | 26.94% | 874 | 354 | 132 | $2,399.54 |

This store received more supplier stock with returns disabled, despite
losing the 294 units normally restocked from customers. Its response
also accounts for 2,388 of the 2,939 additional empty variant-days
between the refund-only and no-return scenarios. Across the other 31
stores those two pooled rates were 5.14% and 5.11%. Treat the apparent
cash effect cautiously. This trial does not separate cash from subsequent
purchases, pricing decisions and stock corrections.

## Reproduce

Run from ml/ with the shared simulator and world code present.

```bash
PYTHONPATH=src python tests/world/return_audit.py --workers 4
```

The CSV contains three rows per store. It separates observed and hidden
counts, includes currency and reports cash in cents. Compare rows within
the same seed and store. Keep this development output out of training.
