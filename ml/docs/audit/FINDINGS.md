# Findings of the audit lane

One row per finding. "Computed once" unless it says otherwise. All runs: 32 stores, 365 days from 2026-01-05, the thirteen settings, seeds 42, 7, 11 and 23 (development seeds, never test seeds).

## Side doors: an engineer's fix

| # | What, in plain words | The number | Seeds | Whose file | State |
|---|---|---|---|---|---|
| S1 | **A small seed can be found by trying numbers.** With it and the code, every hidden row can be made again | The seed is the only match below 100,000, found in about a second | all four | How runs are made (Shaurya's session) | Left as it is: known since the first audit. Seeds for training and testing have to be large random numbers |
| S2 | **Two runs of one seed name each other's lost shoppers** | Against the same stores under `last_month`: 21% of lost shoppers named, 93.5% of the names right. Under `weeks_of_stock`: 31%, 98.1% right | 42. The third audit has all four | The loader that will feed a model (Shaurya's session) | Open: `exports_that_share_a_seed` finds such pairs, and nothing calls it yet |
| S3 | **When a supplier is in trouble, one late box tells the exact day all the others come** | Right to the day for 82%, 80%, 80% and 79% of the late orders it speaks about (517, 1,074, 203 and 184). The commonest lateness of all other suppliers and fortnights is right for 0.2%, 1.1%, 31% and 0%. It speaks about 0.5% to 2% of orders | all four | `world/network.py` | Open, known since the second audit (habit E) |

**Tried again and closed:** gaps in the row numbers at any moment, order of rows in a file, rows that point at something not yet visible, a cut at the exact moment a late sale is keyed in, a stock record or a bank balance that moves without a visible reason, hidden words or columns, and fits that look for lost shoppers or second choices in row numbers, clock digits, the books, orders and counts.

**Not a side door after all:** the owner pays for the units that really came while the stock record stays wrong. But the units ordered less the units cancelled already say the same in 99.3% to 99.8% of those deliveries, and a store has both. What stays odd is that an owner who knows does not correct the record (habit F of the third audit).

## Habits a model would wrongly learn

Only habits that no other document lists. Each was turned into a rule of a line or two and scored next to the same rule without the habit, on an export of each run. The rules, the scores and the yardstick come out of one command, in under a minute for the four runs together:

```bash
uv run python -m jambo_ml.simulate.audit.habits --run <a run's name or folder>
```

**Two scores, both "lower is better".** *Daily score:* WRMSSE against what sold, as in the leaderboard. *Four-week miss:* for each item, the units forecast for 28 days against the units shoppers asked for, all misses added up as a share of all units. That is close to what an owner needs for a reorder.

### The most important finding: the exam measures luck more than skill (T1)

We gave a forecast everything the simulator had decided about each store, and kept from it only the later throws of the dice (weather, shocks, later trends, how busy each day turns out). Nothing trained can be expected to do clearly better.

| Four seeds: 42, 7, 11, 23 | Daily score | Four-week miss |
|---|---|---|
| The last 28 days, a baseline we have | 0.981, 1.024, 0.810, 0.941 | 43.5%, 40.1%, 39.8%, 41.6% |
| The same, with one number per store for weekends | 0.945, 0.996, 0.772, 0.904 | the same |
| **Knows everything but the later dice** | **0.831, 0.936, 0.692, 0.830** | **19.1%, 19.7%, 19.9%, 22.6%** |

- **On the daily score a perfect model wins only 6% to 12%** over a rule of one line. A good model and a poor one would look nearly alike.
- **On four-week totals per item a perfect model about halves the miss.** There a good model can show itself.
- **So before anything is trained,** put a score per item over 28 days next to the daily one, and print this yardstick next to every result. The code is in `simulate/audit/ceiling.py`.
- **The one-line rule belongs in the baselines.** It beats all ten of today's on all four seeds. On seed 42 the lead over `auto_ets_7` is only 0.001 (0.945 against 0.946). A model that beats today's baselines by 3% may have learned only that weekends differ.

*Limits.* The yardstick does not know which offers will run, and it aims at the average, so the true limit is a little lower. It assumes the thirteen settings.

### For the founders to judge: is a real shop like this?

The first three matter most.

| # | Habit | The number | Whose file |
|---|---|---|---|
| H1 | **A store sells every style in the same mix of sizes.** One curve per store fits every shoe and every shirt. In a real shop some styles run small or draw other customers | Dividing a colour's sales by the store's one curve, and not by what each size sold: the four-week miss per size falls from 54.4% to 50.6%, 49.1% to 45.5%, 53.1% to 49.1% and 51.1% to 47.8%. **The habit with the most to win, and it wins on all four seeds.** A real shop has a curve too, so part of this gain is honest | `world/choice.py`, `world/business.py` |
| H2 | **There is no holiday season.** No run-up to Christmas, no Black Friday, no back-to-school | Units a day from 1 to 24 December against October: 0%, +5%, -11% and -2%. The week of Black Friday: -4%, -7%, -17% and -2% | `world/scenarios.py`, `world/traffic.py` |
| H3 | **The sizes of one shoe have different prices.** Each size is marked down alone, by its own fixed discount, and for one size in four that discount is nothing | When two sizes of a colour sold on one day and one was reduced, their prices differed in 59%, 59%, 52% and 59% of cases | `world/merchant.py`, `decide` |
| H4 | **Christmas Day is one of the best days of the year.** The card says that holidays never close a store. This is what it does | 25 December is the 5th, 2nd, 5th and 5th busiest of 365 days, and 32, 30, 31 and 29 of 32 stores sell something | `world/scenarios.py` |
| H5 | **Monday to Friday are exactly alike, and so are Saturday and Sunday** | One weekend number against seven weekday numbers: 0.003 to 0.012 better on the daily score, on all four seeds. Small | `world/environment.py` |
| H6 | **A good month says nothing about the next one.** Apart from the season, no store grows, fades or has a good spell | What is left of a store's week after its yearly wave does not carry over to the next week: a correlation of -0.01, -0.08, -0.05 and -0.10 | `world/traffic.py` |
| H7 | **What a store carries does not change how many people buy.** Each visitor decides to buy before the range comes in. Ten good styles or two, the store gets the same requests | By reading the code, not measured: the chance to buy is one number per store, moved only by discounts | `world/choice.py`, `prepare` |

### An engineer's fix

| # | Habit | The number | Whose file |
|---|---|---|---|
| E1 | **All five test dates fall on the same day of the trend cycle.** Trends change every 14 days on fixed dates, and the test dates are 28 days apart, so each one is the third day of a trend | A rule that knows the dates of the cycle against the same rule half a cycle off: four-week miss 49.9% against 51.4%, 44.3% against 45.6%, 45.0% against 46.5%, 45.0% against 46.2%. Both lose to the plain 28 days, so nobody gains from it yet | `backtest/folds.py` or `world/lifecycle.py`. Habit H of the third audit has the cycle, and this adds the test dates |

### Looked for, and worth little or nothing

- **The yearly wave is one perfect curve.** A rule that knows the curve gains 0.8, 0.7 and 2.5 points of four-week miss on three seeds and loses 1.1 on the fourth. With a wrong year of 250 days it does about as well on two of them.
- **Styles age along four exact curves.** Fitted to the sales of each item, they helped on two seeds and hurt on two. A trained model may still find them. (Tried in a scratch script, not in the command.)
