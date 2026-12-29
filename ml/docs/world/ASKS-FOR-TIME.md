# Owners who ask for more time to pay

Without this rule every bill is due on its day. In life an owner who is short calls the landlord or a supplier and asks for a few weeks. This says what they
answer. It is effort (e) of the [rescues](RESCUES.md). The code is `world/asks_for_time.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. The founders are asked: of 10 owners who ask their
landlord for more time, how many get it, and for how long? And how many get it from a supplier?

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it. When an owner asks, and whom, is decided by
`rescues` and not here.

## How it works

1. **The owner asks one party on one day:** the landlord, or one supplier. The answer is no, or so many days more.
2. **The bill comes later and is not lower.** Nobody lets the store off a cent.
3. **Whoever had to wait before says no more often.** Each bill of theirs that was not paid on its day adds to the chance of a no, for 365 days.
   Nobody hears of the bills of others.
4. **Whoever was asked says no for a while after it,** whether they said yes or no. So a no stays a no, and nobody puts the same bill off twice.
5. **After that it is a question like the first,** with a new throw.
6. **The time of a bill that is late already begins on the day of asking.** Counted from its own day, it could be over before it was given.

Asked the same on the same day, a party gives the same answer. What one says does not change what another says, or what the same one says on another day.
One more late bill can turn a yes into a no, and never a no into a yes.

## What a store draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| The landlord says no (`landlord_no`), to a store that never paid late | Nobody is asked | 30 to 90% of the times | Evenly | From one who knows the family to a firm that goes by the contract |
| A supplier says no (`supplier_no`), to such a store | Nobody is asked | 10 to 70% | Evenly | They want to go on selling to the store, so more of them say yes |
| More of a no for each late bill (`more_no`) | | 2 to 20 points | Evenly | From one who hardly minds to one who has had enough after three |
| The most days the landlord gives (`landlord_most_days`) | | 14 to 60 | Evenly | Two weeks to two rents |
| The most days a supplier gives (`supplier_most_days`) | | 14 to 45 | Evenly | |
| Says no after being asked, for (`again_days`) | | 120 to 365 days | Evenly | Longer than any time that is given, and at most a year |

These are the same for every store: a yes is for 7 days up to the most, evenly, and a late bill is held against the store for 365 days.

**What comes out,** for 2,000 stores of seed 42 that ask for the first time, on one day. Computed once from the rule alone, without a run.

| Bills of theirs that were late | The landlord says no | A supplier says no |
| ---: | ---: | ---: |
| 0 | 62% | 40% |
| 1 | 72% | 51% |
| 3 | 87% | 71% |
| 6 | 94% | 88% |
| 12 | 98% | 96% |

A yes is for 22 days from the landlord and 18 from a supplier, on average.

## What the runtime has to change to switch it on

Not wired. The names are those of `assembly_back_office.py` at `afcc44a`.

1. **Once per store:** `asks_for_time(seed, store_id)`, and its draw in the manifest. It is hidden.
2. **Two notes for each party:** the due days of their bills that were not paid, and the last day on which the owner asked them. A bill goes on the list on the
   evening it is due, if `_pay_bills` leaves it unpaid. Use the day it is due by then. A bill in dispute does not belong there.
3. **When `rescues` says ask:** `days = more_days(seed, store_id, rule, who, today, late=..., last_asked=...)`, with `LANDLORD` or the id of the supplier. Then
   note that they were asked, whatever they said.
4. **After a yes:** each bill of theirs that is not paid gets `due_now(bill.due, today, days)` as its due day in `_unpaid`. If nothing is owed to the landlord, the
   yes is for the next rent. That is a choice of ours: the design does not say which bills an answer is for.
5. **Keep the new day by the bill's reference.** A bill in dispute leaves `_unpaid` and comes back as the supplier wrote it, so with its old day.
6. **`closes_down` and `standing` then go by the new day,** because both read it from `_unpaid`. A landlord who agreed to wait does not close the shop meanwhile. The bill
   that is posted in the books keeps the day it had.
7. **Papers and the gate.** The dice `asks-for-time-v1/`, `asks-for-time-answer-v1/` and `asks-for-time-days-v1/`, and a line in the data card.

## What it does not do

- **The answer does not go by how much is asked for,** by how long the store has been a customer, or by the season.
- **Nobody gives half of the time, or wants something for it.** No interest, no fee, and no part of the bill first.
- **All suppliers of a store lean the same way.** Each has a throw of its own, but not a character of its own. `supplier_credit` does have one for each supplier, and nothing
  ties the two together: a supplier who sends nothing any more may still say yes.
- **The staff, the bank and the carrier are not asked.** Their bills cannot wait.
- **A shop with many small bills from one supplier soon has a long list of late ones,** and then always hears no. It goes by the number of bills and not by the money.
