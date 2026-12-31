# Owners who cut the hours of their staff

With [`fixed_costs`](FIXED-COSTS.md) a store pays wages by what its owner hoped to earn on the first day. If it earns half of that, it pays the same,
until the money is gone. In life an owner who sees a loss sends somebody home earlier. The code is `world/cuts_hours.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. The founders are asked: when a shop
loses money for some months, what does the owner do first?

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it. **Whether it is ever switched on is the
founders' decision,** because it changes how many stores lose money and close.

## How it works

1. **Some owners never look,** as every owner today. The others look at the books every 4 to 13 weeks.
2. **They go by the store's own books:** what was sold less refunds, less what those goods cost, beside the rent, the wages and the other bills
   that fell due since the last look. They do not know who left with nothing, or what the store was drawn with.
3. **After a loss they take a step off the paid hours,** down to the least that keeps the door open.
4. **A step comes back once the store would have earned enough to pay for it.** Never over the usual hours.
5. **The shop is open as long as before.** Fewer people are paid, and the owner stands in the shop. So it is a cost and nothing else. It only leaves the owner more money to order with: nobody finds the
   door shut, and nobody is served worse.
6. **Rent stays,** for that is a contract.

## What an owner draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Never looks | Every owner | 30% of owners | | Many small shops see their books once a year, at the tax adviser |
| Looks every (`look_every_days`) | | 28 to 91 days | Evenly | From each month to each quarter |
| One step (`step_bps`) | | 5 to 30% of the usual hours | Evenly | From a shorter Tuesday to one person of three |
| The least (`least_bps`) | | 30 to 90% of the usual hours | Evenly | An owner who can do most of it alone, or a shop that needs its people |

A store that pays no wages (a quarter of them) has nothing to cut.

## One trial

8 stores of each of the seeds 42, 7, 11 and 23 for 480 days from 5 January 2026, at `80eddad`, with every habit, `core_styles`, `patient_shoppers`,
`comes_again`, `baskets`, `pays_by_record` and `markdown_steps` on, and without `next_size` and `on_the_wall`. A script outside the repository did what
the last section asks for. Computed once, by the session that built this.

| 32 stores | Without | With |
| --- | ---: | ---: |
| Stores that lose money over the 480 days | 16 | 13 |
| Closed for good | 3 | 1 |
| Wages | $8.15M | $8.01M |
| Units sold | 407,999 | 408,979 |
| First choices missed, average store | 25.7% | 25.6% |

- **19 of the 32 owners look, and 18 of them cut at least once.** 14 have fewer hours than usual at the end.
- **Of the three stores that closed, two stay open and one closes 56 days later.**
- **It does not save a store that is far off.** The worst five lose 29 to 68% of their sales without it. With it they still lose
  20 to 59%.
- **Wages fall by only 2%** because one large store pays half of all the wages here, and its owner never looks. That is luck of this draw.
- **32 stores do not settle** how many stores fewer lose money.
- **"Loses money" is** sales less refunds, less what the goods cost, less rent, wages and the other bills. Goods that were bought and not
  sold are not in it.

## What stays equal between two buying rules, and what does not

What everybody wants stays equal. **The wages no longer do:** a rule that earns more keeps more staff. So the dollars left at the end of the policy table
differ by more than the buying. The table has to say so, or refuse this setting.

## What the runtime has to change to switch it on

**Wired on 29 December 2026,** as described here, but for the dice of point 7, which are the audit lane's. The setting is still off by default, and the policy table refuses it. The names are those of `assembly_back_office.py` at `c059cb9`.

1. **A setting `cuts_hours`** in `WorldOptions`, off by default. It means nothing without `fixed_costs`, so refuse it alone.
2. **Once per store:** `cuts_hours(seed, store_id)`. The hours begin at 10,000, all of the usual ones.
3. **Three sums since the last look.** Earned: in `evening`, each sale that is posted adds `paid_cents` less the unit's `cost_cents`, and each refund
   takes `refund_cents` off, less the cost if the unit went back on the shelf. Owed and wages: in `_owe_rent_and_wages`, each bill that is posted, and those
   that begin with `staff/`.
4. **The look.** At the end of `_owe_rent_and_wages`, if `looks_tonight(rule, first_day, today)`: `hours = hours_from_now_on(rule, hours, Books(...))`,
   and all three sums go back to 0. The new hours count from the next day on.
5. **The wages.** `_costs_now` answers `with_hours(costs, hours)`, both with and without `other_costs`. What the owner keeps back for the next payday follows by
   itself. The money of the first day and the owner's own stay as they were drawn.
6. **The manifest.** `resolved["cuts_hours"]` with the draw. It is the owner's way and hidden. The smaller wage bills are in the books, as in life.
7. **Papers and the gate.** The data card's row on wages, the dice `cuts-hours-v1/` in `simulate/audit/dice.py`, and every count of stores that lose
   money has to say whether this was on.

## What it does not do

- **Nobody is served worse.** In life a shop with one person at noon loses sales, and a bad cut makes things worse. With `busy_floor` on it does ([BUSY-FLOOR](BUSY-FLOOR.md)).
- **The owner does not buy less because of a loss.** The free money does that, as before.
- **Nobody moves to a cheaper place, asks the landlord for less, or gives up before the money is gone.**
- **No busy season.** The usual hours are the same in December and in February, so a good shop may cut after a quiet winter and hire again in spring.
