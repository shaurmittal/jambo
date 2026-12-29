# A card or a credit line, for a month or two

Ishnoor, 30 December, on what owners do when money is short: first the extra pay goes, then they stretch what they owe, "suppliers' terms, old invoices, cards, a credit line, the rent", for one to two months until that slack is used up, and only then the living pay or the shelves give way. The simulator had all of it but the card and the credit line.

| Ishnoor's layer | Where it is |
| --- | --- |
| 1. The extra goes first | [`owner_pay`](OWNER-PAY.md): nothing goes home before what is owed and on order is covered |
| 2. They stretch what they owe | [`supplier_credit`](SUPPLIER-CREDIT.md): 80 of 100 owners order before the money is in, and suppliers lose patience. The landlord in [`rescues`](RESCUES.md). **The card and the line: here** |
| 3. The pay or the shelves, by degrees | `owner_pay`: the pay comes from what nobody is owed, and falls by itself |
| 4. After months of loss they stop feeding slow stock | `rescues`: freeze, clear, narrow |

**Every number below is our assumption.** None comes from the survey that the answer names. **It is off by default and not wired yet.** The code is `world/credit_line.py`.

## How it works

1. **A bill is due and the bank does not cover it:** the line pays what is missing, the oldest bill first. All that is missing or nothing.
2. **Some owners also count on it when they order.** What is open on it is taken off again, so that a bill paid with the line makes no room for more orders.
3. **Money that comes in pays it back first,** down to one or two weeks of what the shop pays.
4. **After 30 to 60 days in debt the owner takes no more** until all of it is paid back. The bank asks for nothing but the interest.
5. **Interest once a month,** on what is open that day, as a bill of its own.
6. **The line comes before the loan of `rescues`.** It is used on the evening the bill is due, without asking anybody. The loan is asked for weeks later, by an owner who has begun to save the shop. Who has both owes both.

## What a store draws

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| Has one (`HAS_ONE`, `NEW_HAS_ONE`) | 70 of 100, and 50 of 100 new openings | | Most small firms have a card at least |
| The limit, in months of all that the shop pays (`LIMIT_MONTHS`) | 0.25 to 1.5, half of that for a new opening | Half as much is as likely as twice as much | From one card to a real line |
| Orders with none of it (`NEVER_COUNTS_ON_IT`) | 40 of 100 owners | | It is there for a bad week |
| The part that the others order with (`COUNTS_ON`) | 30 to 100 of 100 | Evenly | |
| Days in debt until they take no more (`MOST_DAYS`) | 30 to 60 | Evenly | Ishnoor: one to two months |
| Interest a year (`YEARLY_INTEREST`) | 10 to 30% | Evenly | From a bank's line to a card |
| Kept in the bank before anything goes back (`KEEPS_WEEKS`) | 1 to 2 weeks | Evenly | |
| The day of the bill for interest | 1 to 28 | Evenly | |

**All of it is hidden.** The records show only what was taken and paid back.

## One trial

The first 8 stores of the seeds 42, 7, 11 and 23, 480 days, `shaurya/join-32` `bb7b419` with everything and `steady_start` on, a changed copy of the runtime, computed once.

| 32 stores, 24 of them with a line | Without | With |
| --- | ---: | ---: |
| Order evenings short of money | 28% | 26% |
| First wishes missed, average store | 40.1% | 41.4% |
| Stores that miss over half | 7 | 8 |
| Closed | 5 | 5 |
| Days open, average store | 452 | 463 |
| Units sold | 421,827 | 424,362 |

- **6 of the 24 used it, and all 6 got stuck in it:** they were in debt for longer than the 30 to 60 days, and 5 still owed something on the last day. It works like a card in a shop that does badly.
- **It buys time and saves nobody.** Two shops that closed after 105 and 255 days closed after 251 and 439. In their last months they sell little, and so more wishes are missed over the whole run: 41 and now 62 of 100, 37 and now 64.
- **One shop is helped:** store 3 of seed 7 misses 49 and not 58 of 100.
- The other 18 never needed it for a bill. Those who count on it order a little more at times.

## What the runtime has to change to switch it on

The names are those of `assembly_back_office.py` at `bb7b419`.

1. **The setting `credit_line`,** off by default, only with `fixed_costs` and `owner_pay`, since the plan of what the shop pays comes from there.
2. **Once per store:** `credit_line(seed, store_id, planned_week_cents * 365 / 84, is_new=...)`, where new is by the setting `new_openings`. It goes into the manifest. The store starts with `NO_DEBT`.
3. **In `_owe_rent_and_wages`:** if `interest_cents(rule, debt, today)` is not 0, one more bill, `bank/line/{today}`, due tonight. It comes first like the loan's.
4. **In `_pay_bills`,** for each bill that is due and that the bank does not cover, before the owner's own savings: `takes_cents(rule, debt, today, bill_cents=..., cash_cents=...)`. If it is not 0, that much comes into the bank as a line of the kind `loan`, `debt = after(debt, today, taken_cents=...)`, and the bill is paid.
5. **After the bills:** `pays_back_cents(rule, debt, cash_cents=..., late_cents=..., a_week_cents=planned_week_cents)` leaves the bank, and `after(..., paid_back_cents=...)`. It is no cost of the shop, so `books_so_far` leaves it out. The interest is one.
6. **In `_ask_who_gives_credit`:** `orders_with_cents(rule, debt, today)` is added to `self._credit`. It can be below 0, also for an owner who counts on nothing.
7. **In `_pay_the_owner`:** what is open is added to `owed_cents`, in both calls.
8. **A shop that closes** still owes it. Nobody collects it here.

## What it does not do

- **No bank changes a limit** because a shop does badly, and nobody misses a payment of the interest in a way of its own: it is a bill that is late.
- **It is not used for what is not due yet,** nor to pay the owner.
