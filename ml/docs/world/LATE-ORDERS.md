# Owners who cancel an order that is late

Without this setting every owner waits for a late order for as long as it takes, up to 120 days in the checks lane's
count. The shop owner whom Ishnoor asked cancels after 15 days. Both founders decided on 28 December 2026 that this is
built for the first dataset. The code is `world/late_orders.py`.

**It is off by default.** No other file of the world uses it.

## What an owner draws

| What | Range | Drawn | Whose number |
| --- | --- | --- | --- |
| Never cancels | One owner in three | | Our assumption. Some suppliers' terms give a shop no right to cancel |
| How long the others wait after the promised day | 7 to 90 days | Half as many as likely as twice as many, so 25 in the middle | The range is the checks lane's proposal |

The owner who said 15 days is inside the range. We did not aim at it.

## How it works

1. What comes by the last day of waiting comes as before.
2. What is still missing on the evening of that day is cancelled. Of an order in two boxes, the first is kept and paid.
3. **Nothing is received and nothing is paid** for what was cancelled, and the money kept back for it is free again.
4. If a first buy was cancelled whole, the owner orders the style again, as when a supplier cancels.

## One trial

16 stores of each of the seeds 42, 7, 11 and 23 for a year from 5 January 2026, with every setting that was wired but
`fixed_costs`, `lost_shoppers` and `pays_by_record`, and without `level_shelves`. A changed copy of the runtime did what the
last section asks for. Computed once, by the session that built this.

| 64 stores | Without | With |
| --- | ---: | ---: |
| Orders the owner cancelled | 0 | 34,600 of 315,000 (11%) |
| First choices missed, average store | 14.9% | 16.3% |
| Stores that miss over 30% | 3 | 4 |
| The worst store | 35.3% | 40.3% |
| Units sold | 910,000 | 892,000 |
| Money on the last day | $43.3M | $43.5M |

| Owners | Stores | Orders cancelled | Missed without | Missed with |
| --- | ---: | ---: | ---: | ---: |
| Wait up to 3 weeks | 18 | 25% | 14.5% | 18.1% |
| Wait longer | 26 | 4.5% | 14.7% | 15.4% |
| Never cancel | 20 | 0% | 15.7% | 15.7% |

**An owner with little patience hurts themselves:** they cancel one order in four, start again with a new one, and wait
once more. That is because our suppliers are late so often, and it is one more reason why stores differ.

## What it does not do

- **No penalty and no quarrel.** No supplier ships anyway, sends a bill, or likes the owner less afterwards.
- **One patience for all suppliers and seasons.** A real owner waits longer for a brand they cannot do without.
- **The owner does not decide again.** Someone who sold out may take the goods late after all. Ours never does.

## What the runtime has to change to switch it on

1. **A setting `late_patience`** in `WorldOptions`, off by default. It needs no other setting.
2. **One line in `WorldBackOffice._expect`:** `schedule = cancel_late(self.patience, order, schedule)`, with
   `self.patience = late_patience(seed, store_id)`. Cartons go through the same place. Everything after it is as with a
   supplier's cancellation.
3. **What an owner sees.** The cancellation is in the deliveries already. **Say who cancelled:** the owner did when the
   last event is not the supplier's. An owner knows this, so it may be in an observed table.
4. **Hidden truth.** `PlannedDelivery` then holds the supplier's plan as the owner cut it. If a check wants the
   supplier's own plan, keep both.
5. **Papers.** The data card, the row on late boxes in the checks lane's table, and the list of dice in
   `simulate/audit/dice.py`: `late-patience-v1/`.
