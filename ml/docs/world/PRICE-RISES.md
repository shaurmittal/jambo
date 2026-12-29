# Brands raise their prices with a new list

Without this a style costs the shop and its customers the same on every day of a run, and a style that comes after a year is as dear as if it had come on the first day.

**The founders' answer (Ishnoor, 29 December, for both founders):** a brand raises its prices once or twice a year, with the new season's list, and seldom on stock that is out. By 3 to 7% on some styles and not on all, about 1 to 2% a year on average, and 3 to 4% in a year of tariffs. Hardly ever back down. Styles that carry on move far less.

**The setting is `price_rises`, off by default and not wired yet.** The code is `world/price_rises.py`.

## How it works

- **A brand sends one or two lists a year,** always on the same days: one in January or February, one in July or August.
- **With each list some styles are dearer,** by 3 to 7%. Mostly those that are new on it. A style that the shop has already goes up a quarter as often.
- **In a year of tariffs that is many more styles,** at every brand at once.
- **What the shop pays and what its tag says go up together.** The shop pays the new price for what it orders from that day on. Its own price goes up in its own steps, so 129.95 becomes 135.95 and not 136.45.
- **A shoe that is marked down or dropped keeps its tag** when the list goes up, for a brand seldom raises stock that is out. The shop pays the new price for it at once. The tag follows when the shoe is back at the full price.
- **Nothing gets cheaper again,** other than by the shop's own markdowns.

| What | Range | Why this range |
| --- | --- | --- |
| Brands with two lists a year (`TWICE`) | 50 of 100 | "Once or twice" |
| By how much one style goes up (`BY_PERCENT`) | 3 to 7%, evenly | The founders |
| New styles that are dearer than a year before (`DEARER`) | 20 to 40 of 100, by brand | Worked out: at 5% each it is 1 to 2% a year for all of them |
| The same in a year of tariffs (`DEARER_TARIFFS`) | 60 to 80 of 100 | Worked out: 3 to 4% |
| Years of tariffs (`TARIFFS`) | 1 in 5 | Our assumption. Each world draws its own years |
| How much less often a style that carries on goes up (`CARRIES_ON`) | A quarter as often | "Far less" |

## What it does

32 stores (seeds 42, 7, 11 and 23, 480 days), with all that was wired at `1e40364`, computed once.

| | Without | With |
| --- | ---: | ---: |
| New styles that went up at least once within the run | 0 | **25 of 100** |
| How much dearer the new styles are by the end, all together | 0% | **1.4%** |
| Styles that were there on the first day and went up | 0 | **12 of 100** |
| How much dearer those are, all together | 0% | **0.6%** |
| What the shops pay for a pair, dollars | 39.10 | 39.32 |
| What shoppers pay for a pair, dollars | 89.12 | 89.57 |
| Units sold | 470,655 | 470,578 |
| First choices missed, average store | 35.1% | 35.2% |
| Shops that close | 3 | 3 |

- **It is small, as the founders said.** It is there so that no model learns that prices never move.
- **Of the four worlds only seed 11 has a year of tariffs,** 2027, and the runs end in April of it.
- **One shop sells 9 of 100 fewer pairs,** and the others move by 3 at most. With every rise set to 1% the same shop moves by less than 1. One small shop swings a lot when anything changes.

## What the runtime has to change to switch it on

1. **`WorldOptions.price_rises`,** off by default. `resolved["price_rises"]` holds `rises(...)` of each style that has any, and is hidden until its day.
2. **`rises(seed, store_id, style_id, supplier_id, launch, first_day=..., days=...)`** once for each style. A shorter run is the beginning of a longer one.
3. **In the morning of a day with a rise:** `cost_on(row.cost_cents, rises, today)` and `price_on(row.price_cents, rises, today, habits)` take the place of the row's cost and price, always from the row as it was drawn. Then make the supplier's terms (`at_cost`) and the carton offers again. An order that is out keeps its old cost, because it has terms of its own. A style that is marked down or dropped that morning keeps its price until it is back at the full price. **The trial above did not do this last part.** For a style whose colours launch on different days, `launch` is the earliest.
4. **The `catalog` table** has one cost and one list price for a style. It needs a day from which a price is good, as an observed table, for a brand's list is no secret. The checks in core compare the list price with the scenario's, and have to take the day's.
5. **Before its launch day a style is on the shop's list at the old price** if the rise is still to come. Then the owner plans with that.
6. **Dice:** `price-list-v1/` (shared by a brand's shops on purpose), `tariffs-v1/` (shared by all) and `price-rise-v1/`.

## What it does not do

- **Shoppers do not mind.** How wanted a shoe is goes by its full price on the first day, and stays there. Only what is taken off counts.
- **The same style in two shops** does not go up together, because no style here is in two shops.
- **No shop goes its own way,** keeps the old tag on old stock or buys a lot before the new list.
- **Rent and wages** do not go up with it.
