# A store's own calendar

Until now no store had a holiday season, and 25 December was one of the best days of the year.
Monday to Friday were exactly alike, and a good month said nothing about the next one. An audit
found all of that in the data (`docs/audit/FINDINGS.md` on the audit branch, rows H2, H4, H5 and
H6). With this setting each store has a calendar of its own: seasons, holidays that close it, a week
in which days differ, and good and bad months. The code is `world/calendar.py`, used by
`world/scenarios.py`. The spells behind the good and bad months are in `world/spells.py`.

**The dates are public facts. Every strength is our assumption.** None was measured in a store, and
none comes from a dataset. Each range holds "not at all", which is what every store has today. The
other end is as far as we could go without one that nobody would believe of an independent shop.
Replace them when owners have answered.

**It is off by default.** Nothing changes until a caller passes `calendar=` to `conditions`.
`tests/world/test_demand_habits_off.py` and `test_calendar_off.py` hold hashes of the answers from
the code before each change.

```python
from jambo_ml.simulate.world.calendar import store_calendar

calendar = store_calendar(seed, store)  # hidden: only for the private manifest
today = conditions(seed, store, day, habits=habits, calendar=calendar)
```

Each part has a random stream of its own, keyed by the seed, the store and the part's name. "By
ratio" means that half as much is as likely as twice as much. "Evenly" means that every value in the
range is as likely as any other.

## Seasons of the trade

A strength is how many times the visits a day at the height of the season has. For every season by
itself, one store in five does not feel it at all. The others draw their strength by ratio.

| What (field) | Today | Range | The ramp | Why this range |
| --- | --- | --- | --- | --- |
| Run-up to Christmas (`christmas`) | 1: none | 1 to 4.5 | Rises from the store's first day of it, highest from 20 to 24 December, gone on the 25th | Together with the week and the closed days, a third of stores sell to more than twice as many visitors in 1 to 24 December as in October, and 7% to more than three times |
| When it begins (`christmas_days`) | - | 24 to 47 days before Christmas, evenly | | From 1 December to 8 November |
| Week of Black Friday (`black_friday`) | 1: none | USA 1 to 5, Canada 1 to 3 | Four days either side of the Friday, small on Cyber Monday | An American day that Canada took over |
| Week after Christmas (`boxing_week`) | 1: none | Canada 1 to 5, USA 1 to 2.5 | Highest on 26 December, nearly gone in the first days of January | Boxing Day is Canada's sales day |
| Back to school (`back_to_school`) | 1: none | Shoes 1 to 2.5, clothes 1 to 1.8 | 25 July to 12 September, highest around 18 August | Children need shoes |
| Quiet January and February (`quiet_winter`) | 1: none | 0.5 to 1 | Comes by mid-January, stays until mid-February, gone by 12 March | At worst half the usual visitors |

**What a season does to the year.** Seasons mostly move visits from one part of the year to another.
A drawn part of what they bring, evenly from none to all of it, comes on top. We chose this over a
year that always stays the same, because some stores live on December and others only sell sooner
what they would have sold anyway. `level` is what an ordinary day has left, and `year_factor` is the
whole year against a year without seasons. Both are in the manifest. Over 2,000 drawn stores the year
is 1.4% higher in the middle store, with 90% of stores between 2% lower and 10% higher. So
`weekly_visits` is still about the average week of the year, and an ordinary week in October is a
little below it.

## Holidays and days off

| What | Today | With a calendar |
| --- | --- | --- |
| Christmas Day | Open in every store | Closed in 96% of stores |
| New Year's Day | Open | Closed in 75% of those that ever close |
| Thanksgiving of its country | Not known | Closed in 85% (USA) or 50% (Canada) of those |
| Easter Sunday | Not known | Closed in 50% of those |
| 4 July or 1 July | Open | Closed in 35% of those |
| Labour Day | Not known | Closed in 30% of those |
| Memorial Day or Victoria Day | Not known | Closed in 25% of those |
| Never closes on a holiday | Every store | 4% of stores |
| Shut on one day of every week (`closed_weekday`) | Never | Every Sunday in 12% of stores, every Monday in 8% |

- Shut means shut for the whole day through `Conditions.closed`, the same way as a closed day today.
- A holiday on which the store stays open has the store's own holiday factor, busy or quiet, as
  today. It now also has it on the holidays that were not known before.
- 26 December is no longer one of those days: it is the first day of the week after Christmas.

## The week

`store.weekend_weight` stays the base. Seven factors come on top (`week`, Monday first):

| What | Today | Range |
| --- | --- | --- |
| A Friday against a Monday | Alike | From about 0.8 to 1.8 times, in a line over the week |
| Any weekday off that line | Alike | Up to 1.3 times more or less |
| A Saturday against a Sunday | Alike | From 0.7 to 2.5 times |
| Stores whose week is as today | All | 15% |

- **A week keeps its visits.** Monday to Friday average 1, and so do Saturday and Sunday. So a weekend
  is as busy next to the other days as `weekend_weight` says. What a day off costs goes to the other
  six days.
- **A flat weekend stays flat.** In a store whose weekends are like its weekdays, the weekend keeps
  the average of the other days, and its Saturday and Sunday stay alike.

## Good and bad months

| What (field) | Today | Range | Drawn |
| --- | --- | --- | --- |
| Growing and fading (`drift`) | 0 | 0 to 0.7 on a log scale | Mostly small: the square of an even draw. None in 15% of stores |
| Good and bad weeks (`swing`) | 0 | 0 to 0.8 on a log scale | Evenly. None in 15% of stores |
| How long it grows or fades at one rate (`DRIFT_DAYS`) | - | 250 to 500 days | By ratio, for each stretch |
| From one good or bad moment to the next (`SWING_DAYS`) | - | 14 to 42 days | By ratio, for each stretch |

A store goes in a straight line from one turning point to the next. How good each point is comes from
an even draw. Over a year, 90% of stores change by less than 26% down or 31% up, and the most extreme
of 2,000 fell to 0.37 or doubled. On every day the average over all that could be drawn is exactly 1,
so no level creeps, however far away the day is. The turning points lie on no grid, and a day's
factor needs no walk from the first day.

**It shows in sales only where it is strong.** The factor itself carries over from one week to the
next with a correlation of about 0.8. In a store's requests the luck of single days covers most of
that. We made up 39 weeks for 157 stores with 48 expected requests a week or more and took the yearly
wave out: stores with a `swing` over 0.53 have 0.24, those from 0.27 to 0.53 have 0.19, and those
below have none to speak of (-0.02), like stores without it (-0.05). That is why the range goes to
0.8. With 0.6 the strongest stores had 0.16.

## One trial in the real runtime

The real runtime ran 32 stores of seed 42 and 32 of seed 7 for a year from 5 January 2026, with the
thirteen settings proposed for training. "Habits" has the first part of [DEMAND-HABITS.md](DEMAND-HABITS.md)
and `drawn_spells`. "Everything" adds the calendar, `size_lean` and `range_pull`. All of it was patched
in memory by a scratch script, and nothing of it is kept. All store-years reconciled.

| | Seed 42 habits | Seed 42 everything | Seed 7 habits | Seed 7 everything |
| --- | ---: | ---: | ---: | ---: |
| Units a day, 1 to 24 December against October | -2% | +35% | +5% | +36% |
| The same per store: lowest, middle, highest | 0.62, 0.98, 1.82 | 0.76, 1.23, 3.02 | 0.44, 0.99, 1.93 | 0.26, 1.49, 3.11 |
| Week of Black Friday against October | -7% | +14% | -2% | +18% |
| Black Friday itself | -4% | +88% | -9% | +83% |
| 26 December to 1 January | +17% | +35% | -7% | +4% |
| Stores that sell something on 25 December | 29 | 2 | 29 | 0 |
| Busiest weekday over the quietest, Monday to Friday, middle store | 1.19 | 1.35 | 1.18 | 1.29 |
| What is left of a week after the yearly wave: correlation with the next week, average store | -0.05 | 0.30 | -0.03 | 0.23 |
| The same up to 15 November, so without the holiday season | -0.05 | 0.24 | -0.06 | 0.17 |
| Closed days, lowest and highest store | 0 and 10 | 3 and 59 | 0 and 9 | 3 and 64 |
| How far a colour's size mix is from its store's curve, middle colour | 3.8% | 7.5% | 3.7% | 8.6% |
| Audit rule, four-week miss per size: from the size's own sales | 44.8% | 46.7% | 42.6% | 45.1% |
| The same, from the store's one size curve | 39.4% | 45.7% | 38.8% | 45.9% |
| Requests | 418,992 | 483,898 | 568,447 | 642,556 |
| First choice not met | 13.4% | 15.2% | 14.7% | 16.3% |

- **Knowing "one size curve per store" won 5.4 and 3.8 points before. Now it wins 1.0 and loses 0.8.**
  A real shop has a curve too, so a small gain is as it should be. The rule is the audit's own code
  (`audit/habits.py` on `origin/shaurya/audit`).
- The size mix is measured on colours with 300 requests or more. The 3.8% without the habit is
  mostly chance, and partly offers, which are made size by size. The weekday and week rows are for stores that sold 2,500 units or more.
- **There are 13% to 15% more requests.** Without `range_pull` it is 4% to 6%, so most of it is that
  habit: a third of the colours launch after the first day, and each launch now brings requests. Of
  the rest, 2% to 4% is what the seasons bring on top of the year.
- Part of the correlation is not momentum: without `drift` and `swing` it was 0.18 and 0.11, and 0.11
  and 0.03 up to 15 November. Seasons such as back to school also last for weeks.
- One seed's 32 stores say little about one week: after Christmas seed 7 gained 4% and seed 42 35%.

## What the runtime has to change to switch it on

**Done on 28 Dec 2026** as the setting `store_calendar`. `range_pull` is wired too, and acts whenever
`demand_habits` is on. The list is kept as the record. The names are those of `assembly.py` at `e9a249d`. The list for the habits is
in [DEMAND-HABITS.md](DEMAND-HABITS.md#what-the-runtime-has-to-change-to-switch-it-on).

1. **A setting in `WorldOptions`,** off by default, for example `store_calendar`. It works with or
   without the habits.
2. **The calendar.** In `world_store`, with the setting on, after the traffic rules are known:

   ```python
   seen = store if rules is None or rules.weekly else replace(store, weekend_weight=1.0)
   calendar = store_calendar(seed, seen)
   ```

   With the setting off it is `USUAL_CALENDAR`. The first line matters: the traffic rules take the
   weekend away from a fifth of the stores, and the calendar has to know, or the week of a store with
   a day off does not add up.
3. **Every day.** `_conditions` calls `conditions(..., calendar=calendar)`. **`requests_for` and
   `closed_days` must pass the same calendar.** Otherwise shoppers arrive on a day on which the store
   is shut. `WorldDemand` needs a field for it. Nothing else changes: `environment` and `traffic_day`
   read the new `Conditions.calendar_factor` by themselves. Do not multiply it again.
4. **The manifest.** Write `resolved["store_calendar"]` from `asdict(calendar)`, with `week` and
   `closed_on` as lists. It is hidden truth and never a feature. The turning points of `drift` and
   `swing` are not in it. `momentum(seed, store_id, day, calendar)` gives them back.
5. **What says today that holidays never close a store.** The data card does, and the checks lane
   counts closed days and sales on 25 December.

## What it does not do

- **The owner does not see it coming,** unless they are given a [view of the seasons](SEASON-VIEW.md),
  a setting of its own. Without it they follow their last weeks of sales, and December empties more
  shelves than in a shop whose owner knows the year.
- **No season changes what people buy.** December has no gifts and August no school shoes. Only the
  number of visitors moves. Offers do not follow the seasons either.
- No opening hours change: no late evenings in December and no half day on the 24th. A store that is
  shut on Sundays stays shut on the Sundays before Christmas.
- No Mother's Day, no Prime Day, no long weekends, no Easter season, no Good Friday and no holidays of
  one state or province.
- A store never closes for two weeks in summer, and never for good.
- Good and bad months belong to one store. Nothing yet makes a whole town do well.
- A store's strengths do not go together: one with a strong Christmas is no more likely to have a
  strong Black Friday. They are also the same every year.
- It does not show that a model gets better on a real store. Only a trained model on real data can.
