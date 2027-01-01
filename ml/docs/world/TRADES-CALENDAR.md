# The trade's calendar: when goods come, and when they are wanted

31 December 2026, world lane. Part of WP-06 of the realism rebuild. Two corrections in `goods.py` and one rule in `collections.py`.

## What was wrong

With `goods` on, the season of what a shop has on its first day lay on the trade's calendar: goods for the cold from early September, those for the warmth from the middle of March. For everything else it did not. Counted over 32 shops, 6,020 items (a style in a colour) that go with a season, computed once:

| When the item came to the shop | Within 45 days of the trade's season | 46 to 120 days off | In the opposite half of the year |
| --- | ---: | ---: | ---: |
| On the first day of the run | 1,835 | 0 | **570** |
| Before it | 695 | **660** | 0 |
| Later, with a collection | 1,086 | **1,174** | 0 |

So 40 of 100 were wrong, and 7 to 71 of 100 from shop to shop. Three causes:

1. **Colours of one style were for different seasons.** What a style is for was read off the day its first colour came, and its season was drawn for each colour. So there were boots that were wanted in March, and that sold better in a cold week.
2. **What came in the months before the run was nearly all for the cold.** `kind_of` says of itself that a style the shop had before the run is for either season, as likely. It did that only for what came on the first day itself. A run begins in January, so everything else had come in autumn, and there were twice as many styles for the cold as for the warmth.
3. **Collections came on any day of the year,** and the season of what they brought began on that day, every year.

## What the rules do now

- **One kind for all colours of a style** (`kinds_of`), and all that a shop had before the run is for either season, as likely, with the season of the trade. This holds whenever `goods` is on. It puts all 3,760 items right that were there on the first day.
- **What comes later has the season of the trade too** (`in_the_trades_seasons(..., all_of_them=True)`). Boots that arrive in November have a season that began in September.
- **Collections come when the trade delivers** (`when_the_trade_delivers`, off by default): the large ones in late February and late August, smaller ones between. Each shop lies up to 10 days before or after, with all of its collections alike. A shop with one a year has either spring or autumn.
- **A year brings as many styles as before.** With `for_the_cold` a shop with hard winters gets more of them in the second half of the year (`climate.py`). So a shop in Los Angeles no longer drifts back towards half boots.

The last two belong together. Boots that arrive on 20 December with a season that began in September are hardly wanted any more.

## The assumptions

All of them are **our assumption**, from general knowledge of how the trade delivers. None was looked up or fitted.

| Collections a year | Days around which they come, and how large one is beside the others |
| --- | --- |
| 1 | 21 February or 20 August |
| 2 | both, alike |
| 4 | 21 February (2), 1 May (1), 20 August (2), 1 November (1) |
| 6 | 15 February (2), 29 March (1), 10 May (1), 10 August (2), 21 September (1), 2 November (1) |

How many collections a year a shop has, and how much of its range they renew, stays as it was.

**Question for a shop owner:** in which months do most of your new shoes arrive, and about how many of a year's styles come outside of those?

## What it does in a shop

32 shops (8 on each of seeds 42, 7, 11 and 23), 480 days, `goods` and `local_trade` on. The first column is the code before any of this, without the leak of the coming winter. The second has all of the calendar, and the third the departments, school and winters on top ([DEPARTMENTS.md](DEPARTMENTS.md)). Computed once. The code is that of `c56d0ab`, before the new price rule.

| | Before | Trade's calendar | And departments, school, winters |
| --- | ---: | ---: | ---: |
| Seasonal items in the wrong season | 2,404 of 6,020 | 0 of 6,413 | 0 of 6,420 |
| Styles for the cold and for the warmth | 2,094 and 961 | 1,610 and 1,616 | 1,464 and 1,770 |
| Of 100 first wishes missed | 33.1 | 33.5 | 33.4 |
| Shops that miss over half | 5 | 7 | 6 |
| Pairs and pieces sold | 421,290 | 392,678 | 391,981 |
| Left at the end | 197,521 | 223,837 | 227,334 |
| Shops closed | 6 | 8 | 8 |

**The year has seasons now.** Of 100 goods for the cold that were sold in 2026, so many were sold in each month:

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before | 9 | 8 | 8 | 6 | 6 | 6 | 4 | 8 | 8 | 10 | 11 | 14 |
| Now | 13 | 10 | 6 | 2 | 2 | 2 | 2 | 7 | 11 | 13 | 15 | 17 |

- **Missed wishes do not change** beyond chance (+0.4, and chance alone gives about 0.9). Clothes shops look worse (+2.2, chance 1.3) and shoe shops better (−1.2, chance 1.1).
- **What gets worse:** 13 of 100 more is left at the end, and two more shops close.
- **All of the fall in sales is one shop.** 23/7 is the second largest. It buys one collection a year. It used to come in October by chance, and now it comes in late February: goods for about 360,000 dollars in the seventh week of the run, with 139,000 in the bank. It closes in June. The other 31 shops together sell 4,155 more.
- **School shows up where it should.** In the 11 departments of a shop to which school matters most, the four weeks before it have 3.0 times the wishes of an ordinary week, and 1.6 times without the rule (August is a good month for them anyway).
- **The place shows up.** With mild winters 37 of 100 seasonal items are for the cold, and with hard ones 52.

**A fault that this made visible: the bank does not know when the year's buying falls.** A run begins on 5 January, and what is in the bank that day is drawn without a look at the next collection. A real shop that buys once a year in February has saved for it. **Mended on 31 December** ([OWNER-PAY.md](OWNER-PAY.md), last section), and 23/7 stays open with it. The runtime has to pass one more number for it.

## What the runtime has to change to switch it on

1. A setting in `WorldOptions`, for instance `trades_calendar`, off by default. It needs `goods` and `collections`.
2. `world_store`, at the one call of `catalog` with `collections=True`: `when_the_trade_delivers=True`, and `for_the_cold=climate(seed, store).for_the_cold` once `departments` is on. The other calls of `catalog` refuse it, since they have no collections.
3. The call of `in_the_trades_seasons`: `all_of_them=True`.
4. The manifest: the days are in `arrival_days` already.

## Known limits

- What a style is for still goes by the day it comes: until the end of June for the warmth, from July on for the cold. No shop buys sandals at a sale in October.
- All collections of a shop come on one day each. In life a season's goods come over some weeks.
