# Suppliers who have none left

Without this setting each cancelled order is a throw of its own. A supplier that cannot send a 9 today fills the same order tomorrow with the usual
odds, and every shoe can be ordered for ever. In life a size is sold out at the supplier for weeks, and one day a shoe is not made any more. The code is
`world/supplier_stock.py`.

**Why it matters for Jambo.** "Order this again" is what Jambo will say most often. An owner who hears "we have none until March" has to
do something else, and a shoe that is not made any more is one whose last sizes should be sold.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. The founders are asked: of 10 times that a
shop orders a size again, how often does the supplier say it has none? Of 10 shoes a shop has this year, how many can it still order next year?

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it.

## How it works

1. **Sold out for a while.** A supplier makes each size of a shoe in runs. Some runs are sold out before the next one. The sizes run out each by
   itself.
2. **Stopped.** Some shoes are not made any more from one day on, in all sizes at once.
3. **An order for such an item is refused as a whole, 1 to 5 days later.** The supplier says from which day there is more, or that there will be none.
4. **The owner goes by that answer and by nothing else.** Until that day they do not ask again. They hear nothing before they order.
5. **Fewer and fewer people want a shoe that is stopped.** There is a newer one, and nobody advertises the old one. It goes by the day, so what is left of it sells more slowly
   too. They want something else then, so no store has fewer shoppers for it.
6. **A first buy is always filled.** Shops order that ahead, and the supplier makes it for them.
7. **It goes by the supplier, the store's item and the day alone,** and never by what a store sells or orders. Late boxes, split boxes and the usual
   cancellations stay as they are, on top.

## What a supplier draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Runs that are sold out before the next one (`runs_out`) | None | 0 to 60% | Evenly | From a brand with a full warehouse to one that makes little and sells it all |
| Shoes stopped in a year (`stops_a_year`) | None | 0 to 40% | Evenly | From a maker of the same boots for twenty years to one with a new version of most models |
| Days until half as many want a stopped shoe (`half_life_days`) | | 60 to 365 | Evenly by ratio | From last season's fashion to a boot that people ask for a year later |
| Days between two runs of one size | | 42 to 182 | Shorter ones are likelier | From six weeks to half a year |
| Part of that time without any, if it is sold out | | 5 to 50% | Evenly | From a few days to three months |
| Days until the supplier answers | | 1 to 5 | Evenly | An email |

So the average supplier has none of an item 8% of the time.

## One trial

8 stores of each of the seeds 42, 7, 11 and 23 for 480 days from 5 January 2026, at `2f93430`, with every wired setting on but `one_back`, so with
[`on_the_wall`](ON-THE-WALL.md) and `next_size`. A script outside the repository did what the last section asks for. Computed once, by the session that built this.

| 32 stores | Without | With |
| --- | ---: | ---: |
| Orders refused | 0 | 5.1% |
| First choices missed, by what was wanted, average store | 25.9% | 29.7% |
| Of those, wishes for a shoe that is stopped | 0 | 4.2 points |
| First choices missed, by what was asked | 22.4% | 25.9% |
| Stores that miss over 30%, by what was wanted | 7 | 13 |
| Stores that miss over 50% | 1 | 1 |
| Left with nothing, of those who asked | 45,588 | 53,963 |
| Units sold | 422,565 | 408,900 |
| Stores that lose money | 14 | 15 |
| Closed for good | 3 | 3 |

- **It makes stores miss more,** and moves row 6 of the gate the wrong way.
- **All of that is wishes for shoes that nobody makes any more.** The rest stays where it was (25.5 and 25.9%). No buying rule can save those. Whether row 6 should count
  them is the same question as for a shoe that the owner has dropped ([why missed](WHY-MISSED.md)).
- **The first version had no forgetting,** and there the answer key counted a stopped shoe for ever: 32.1% missed and 8.4 points of it for stopped shoes. A shoe with
  a newer model does lose its shoppers, so it got a half-life. The range was set before the run and was not changed after it.
- **An earlier version said "never" too soon,** of a size that would come back only after the shoe stops. So the owner gave up all its sizes while they were still made. The helper
  who wired this found it. The mend moves the totals by less than 0.2%: 408,757 units sold before it, 408,900 after.
- **Without `on_the_wall`** and without forgetting it was 31.5% against 25.7% by what was asked. Being sold out for a while made 1.2 points of that.

## What the store knows, and what stays hidden

**The answer of the supplier is something the store knows from that day on, so it needs a row that the store can see:** the order, the day of the
answer, and the day from which there is more, or that there will be none. The owner acts on that row alone. Until then, both days are hidden.

Whether a store's POS has such a row is another question. It is usually an email. So a feature should not use it until the founders say that Jambo
will be told. **Without the reason, the order in the records looks like any other that was cancelled.**

## What stays equal between two buying rules, and what does not

What everybody wants stays equal, and so does what each supplier has on each day. Which orders are refused goes by when they are placed. So the
policy table can go on comparing buying rules with this setting on.

## What the runtime has to change to switch it on

**Wired on 29 December 2026,** as `--supplier-stock`, but for the checks of point 8 and the dice of point 9, which are the audit lane's. The row of point 7 is the observed table `supplier_answers`, and it is in no export. The names are those of `assembly_back_office.py` at `366d883`.

1. **A setting `supplier_stock`** in `WorldOptions`, off by default. The runtime should refuse it without `on_the_wall`.
2. **Once per supplier:** `supplier_stock(seed, supplier_id)`. Like the habits, its three numbers are the same in every store. When a size is out and when a shoe stops goes by the store's own
   items: no two stores here sell the same shoe.
3. **What people want.** `still_wanted(seed, rule, row, day)` for each shoe, once a day. `WorldDemand` multiplies it into `wishes`, the numbers that
   `core_styles` gives for its seasons, and makes them where there are none. The owner is not told.
4. **In `_place`,** for each order that is not a first buy (the item was there on the first day of the run, or is in `_first_buy` already): if
   `none_left(seed, rule, row, order.placed)` answers something, the schedule is `refused(seed, order)`. In `_place_cartons` one such size refuses the
   whole carton.
5. **When that event is settled,** and not before, the owner hears `back`. With a day: this item is not ordered until then. With `None`: the shoe is not
   ordered again in any size. `Line.dropped` does that already for a supplier that sends nothing (`_standing`), so the same line serves.
6. **A buy for a season** ([core styles](CORE-STYLES.md)) that is refused leaves the season open, as every cancelled one does. The owner tries again on the day that was
   said.
7. **An observed row for the answer,** as above. **The hidden days go nowhere but the private manifest:** `resolved["supplier_stock"]` with the three numbers of
   each supplier, and which shoes were stopped and when.
8. **Checks that compare cancelled orders with chance.** Refusals come in runs: whoever is refused today would be refused tomorrow. That is honest and
   no leak, but a check that takes cancellations for separate throws has to leave refused orders out.
9. **Papers.** The data card says today that no supplier ever stops making a style. The dice in `simulate/audit/dice.py`: `supplier-stock-v1/`,
   `supplier-stock-run-v1/`, `supplier-stock-stops-v1/`, `supplier-stock-answer-v1/` and `supplier-stock-spells-v1/`.

## With other settings

- **`core_styles`:** a core shoe that is stopped has no successor. The owner takes no other shoe into the core for it.
- **`comes_again`:** the shop may have a name on its list for a size that never comes. They stay away after their last try, as before.
- **`careful_refills`:** each small refill can be refused. A refused one does not count as refilled, like every cancelled order.
- **`late_patience`:** an order that is refused is no late order. The answer comes before the promised day, except where that is less than 5 days away.
- **`range_drops`:** a stopped shoe is not dropped by the owner and is cleared out by nobody. It sells off, or is marked down when it is quiet.

## What it does not do

- **What sells well everywhere runs out no sooner.** In life the size that every shop wants is the one that is gone.
- **No supplier sends it later by itself** when it has more, and none sends something else instead.
- **Nobody is told that a shoe is about to stop.** In life there is often a last order. Here the supplier may name a day for a size, and stop the shoe before it. The owner then
  waits for that day, orders, and hears that it is not made any more.
- **No new version comes for a shoe that is stopped.** With `collections` new shoes come, but none takes over what the old one sold.
