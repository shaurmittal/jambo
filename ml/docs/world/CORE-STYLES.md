# Core styles all year, seasonal ones once

Without this setting an owner refills every style by the same rule until it is dropped. Ishnoor's answers of 28 December 2026 are
different: "keep in mind the core (evergreen) shoe reordering is different from seasonal ordering", "out of 10 styles, ~40% are
core. exceptions are always there", and seasonal ones are "mostly bought once before the season, exceptions are always there".

**It is off by default.** The code is `world/core_styles.py`. It works with `careful_refills` and without.

## How it works

1. **The owner calls each style core or seasonal.** It is an opinion. A shoe that really sells steadily is more likely to be called core
   than a fad or one with a season, and the owner is sometimes wrong. It holds for all colours and sizes, and it never changes.
2. **A core style is refilled all year** by the rule the store has, careful or not.
3. **A seasonal item has one season a year.** It begins on the date it went on sale. An item that is there from the run's first day has
   it around the time it sells best, or at any time of the year if it has none.
4. **It is bought once for the season,** early enough to be there about two weeks before. It is what the store sells of that size in a
   day, times the days of the season, times how much of that the owner dares to buy, and by the owner's belief in the style. What
   is there already is taken off. The first buy of a new collection is sized in the same way.
5. **A store that opens in the middle of a season** buys once for the rest of it, as soon as the owner can tell what sells. Nobody
   buys for the last two weeks.
6. **After that nothing is refilled,** but for the exceptions: a share of the seasonal items, drawn per store, which are refilled during
   their season like core ones.
7. If a season's buy is cancelled whole, it is made again. What is left after the season is sold, marked down or cleared by the
   settings that do so for everything.

## What an owner draws

| What | Range | Drawn | Whose number |
| --- | --- | --- | --- |
| Styles that are core | 10 to 80% | 35% is likeliest, 42% on average | **About 40% is Ishnoor's.** The range is our assumption |
| How well the owner tells them apart | The odds of a steady style are 1 to 6 times those of another | Half as many as likely as twice as many | Our assumption |
| Length of a season | 90 to 210 days | Evenly | Our assumption |
| How much of the season is bought | 50 to 110% | Evenly | Our assumption. Some owners would rather sell out |
| Seasonal items that are refilled after all | 0 to 50% | Under 12.5% in half of the stores | "Exceptions are always there". The numbers are our assumption |

## What it does not do

- **Shoppers do not know of it.** What they want has kinds of its own, and this changes only what the owner buys.
- **The opening stock is as it was,** also of a store that opens in the middle of a season.
- **A shoe of a new collection comes back a year later,** unless the owner drops it. A real owner would often take the next model.
- **The owner does not learn** that a style they called seasonal sells all year.
