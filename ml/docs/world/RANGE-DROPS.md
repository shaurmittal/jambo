# An owner who drops slow items

Without this setting a style stays in the range for ever once it is listed. A real shop stops carrying
what does not sell. With this setting an owner looks at the range now and then and drops some of the
slowest items. An item here is a style in a colour. The code is `world/range_drops.py`, and
`buying.py` knows what a dropped item means.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset.

**It is off by default.** Nothing changes until a caller passes `Line(..., dropped=True)`.
`tests/world/test_owner_golden.py` and `test_plan_golden.py` hold hashes of the owner's answers from the
code before the change.

## What a store draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Items dropped for each one that arrives (`per_arrival`) | None | 0, a half or 1 | Each as likely | From an owner who keeps everything to one whose range never grows |
| The same in a store that brings in no collections | None | 0, 2.5% or 5% of the range at each look | Follows `per_arrival` | At four looks a year, at most about a fifth of the range in a year |
| How far liking counts against sales (`taste`) | - | 0 to 1 on a log scale | Evenly | From an owner who only reads the numbers to one who keeps a shoe they love that sells a third of another |
| Which days are for looking (`phase`) | - | Any of 91 | Evenly | So stores have no common beat |

Fixed for every store: the owner looks at 13 weeks of sales, nothing goes in its first eight weeks,
nothing goes that sells better than half of the range, and the last 6 items always stay.

## What the owner does

1. **They look at the range in the evening of the day a collection arrives.** A store without
   collections looks every 13 weeks.
2. **What sold least a day goes first,** by the store's own records. The owner's liking counts too. It
   belongs to the item and is the same at every look.
3. **A dropped item is never ordered again.** What is on the way still comes. What is left is sold,
   counted and marked down as before.

**The owner is sometimes wrong, and that is wanted.** An item that was out of stock looks slow in the
records. Some of what goes is still asked for. That is the demand a till never sees.

## One trial in the real runtime

The real runtime ran 32 stores of each of the seeds 42, 7, 11 and 23 for a year from 5 January 2026, with
the thirteen settings proposed for training, `collections`, all the habits, the calendar, first buys by
sales and the season view. What is not wired yet was patched in memory, and nothing of that script is
kept. All 256 runs of a store reconciled. Computed once.

| | Nothing dropped | With drops |
| --- | ---: | ---: |
| Stores that dropped something | 0 | 79 of 128 |
| Items dropped, of 5,950 | 0 | 637 |
| First choice not met | 13.6% | 13.8% |
| Shoppers who left with nothing | 9.5% | 9.6% |
| Units bought | 1,285,230 | 1,279,727 |
| Stock at the end, at cost, all stores | $17.0M | $16.9M |

- **A little gets worse.** 39 stores miss more first choices and 4 miss fewer. Shoppers asked 12,311 times
  for something that was already dropped, of 1,665,655 requests. 3,735 of those were not met.
- **Money hardly moves.** After bills, 49 stores have more and 9 have less. Counted with the stock at cost,
  8 are better off and 36 worse: an owner who drops an item gives up some sales.
- **Dropped is not gone.** At the end of the year 51,480 units of dropped items were still in the stores,
  about 80 for each. Slow items with a deep stock take long to sell out.
- **In the store that dropped most, 47% of all items were dropped by the end of the year.**

## What the runtime has to change to switch it on

Nothing here is wired. The names are those of `assembly_back_office.py` at `9ee649e`.

1. **A setting in `WorldOptions`,** off by default: `range_drops`. It means nothing without an owner at
   work. It works with or without `collections`.
2. **What the owner remembers.** `WorldBackOffice` keeps a table from (style, colour) to the evening it
   was dropped, empty at the start of a run: a field with `init=False` and `default_factory=dict`, like
   `_marked_down`.
3. **The review.** In `_review`, before the lines are made:
   - `rule = drop_rule(seed, store_id)`, once.
   - `items`: every style and colour of `_known(today)` that has launched and is not dropped.
     `days_on_sale` is the days from its launch, or from the run's first day when that is later, tonight
     included, and at most 91. `units_sold` is `visible.units_sold` over the last 91 days, for all its
     sizes together.
   - `arrived`: how many of those launched today, if today is more than `LAUNCH_DAYS` (60) after the first
     day. **`None` when the store brings in no collections:** `collections` is off, or its rule has
     `a_year` 0.
   - If `is_review(rule, today, arrived=arrived)`, add what `drops(...)` returns to the table.
4. **The lines.** `_line` passes `dropped=` for the row's style and colour.
5. **A simple buying rule** decides about refills itself (`assembly_buying_rules.py`), so it has to leave
   out dropped lines. Otherwise it orders them again.
6. **A hidden table** says which item was dropped on which evening, for the checks and for scoring. No new
   observed column: the records already show that an item is not ordered any more. The manifest gets
   `resolved["range_drops"] = asdict(rule)`.
7. **Papers and tests.** The data card needs a row, and `FOR_TRAINING` in `simulate/audit/dice.py` needs
   the setting. The checks lane has the name already.

## What it does not do

- **Shoppers do not forget a dropped item.** They go on asking for it for as long as the run lasts, as
  they do for anything that is out of stock. In a run of several years that adds up. [`on_the_wall`](ON-THE-WALL.md)
  mends it.
- **A dropped item never comes back,** and nobody asks the owner to.
- **No clearance.** A dropped item is marked down when it has been quiet for long, like any other.
  [`level_shelves`](LEVEL-SHELVES.md) clears what is left.
- **The range is not refilled.** Dropping makes no room and saves no money for something new. Collections
  bring what they bring.
- **No supplier discontinues a style** without [`supplier_stock`](SUPPLIER-STOCK.md).
