# A store's own demand habits

Until now several numbers about demand were the same in every store: one spread between hits and
flops, one way for a fad to fade, 2.5% of days with a shock, no return after 30 days. The trends of
all regions also began on the same day, every 14 days. A model could learn such a number by heart
instead of learning about stores. With these settings each store draws its own, and trends begin on
no grid. The code is `world/demand_habits.py`, `lifecycle.py`, `choice.py`, `shopper.py` and
`scenarios.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a
dataset. Each range holds what every store has today, and is as wide as we could make it without an
end that nobody would believe of an independent shop. Replace them when owners have answered.

**It is off by default.** Nothing changes until a caller passes `habits=` or `drawn_spells=True`.
`tests/world/test_demand_habits_off.py` holds hashes of 190,000 answers from the code before the
change.

```python
from jambo_ml.simulate.world.demand_habits import demand_habits

habits = demand_habits(seed, store.store_id)  # hidden: only for the private manifest
```

## A store's habits

Each habit has a random stream of its own, keyed by the seed, the store and the habit's name. A
store keeps its habits for the whole run. "By ratio" means that half as much is as likely as twice
as much. "Evenly" means that every value in the range is as likely as any other.

| What (field) | Today, in every store | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| How unequal styles are (`appeal_spread`) | 1.1 | 0.4 to 1.8 | Evenly | The best of 40 styles is wanted about 2, 10 or 43 times as much as the middle one, at 0.4, 1.1 and 1.8. So some stores sell everything about evenly and others live on a few hits |
| How long a style's life takes (`ageing_pace`) | 1 | 0.5 to 2 times | By ratio | Stretches today's 7 to 90 days to 4 to 180. From fast fashion to a shop with patient customers |
| A fad's start (`fad_boost`) | 3 times | 1.2 to 6 times | By ratio | From a small push to a rush |
| What is left of a fad (`fad_floor`) | 0.04 | 0.01 to 0.25 | By ratio | From dead to a quarter of a steady seller |
| Where a slow start begins (`slow_start`) | 0.08 | 0.02 to 0.5 | By ratio | From nearly unknown to half known |
| Swing of a seasonal style (`season_swing`) | 0.88 | 0.4 to 0.97 | Evenly | From a jacket for three seasons to a sandal. Never quite zero in the off season |
| How hard a trend of the region lands (`trend_pull`) | 1 | 0.2 to 1.3 | Evenly | A power: a trend of 5 times is 1.4 times at 0.2 and 8 times at 1.3 |
| Closed days (`closed_chance`) | 0.8% of days | 0% to 2% | Evenly | From never to about 7 days a year, for illness or a family event |
| Days with a shock (`shock_chance`) | 2.5% of days | 0% to 6% | Evenly | From none to about 22 days a year |
| The least a shock does (`shock_least`) | 0.1 times the visits | 0.05 to 0.6 times | By ratio | From an empty street to a slow day |
| The most a shock does (`shock_most`) | 2 or 6 times | 2 to 8 times | By ratio | From a good day to a street fair at the door. Each shock then draws its own size by ratio between the store's two limits, where it was one of three values |
| Visits on a holiday (`holiday_factor`) | 0.55, 1, 1.8 or 3.5 times | 0.3 to 4 times | By ratio | A number and not four values |
| Pull of the weather (`weather_reach`) | -0.35, 0, 0.5 or 0.9 | -0.5 to 0.9 | Evenly | Below zero, bad weather brings people in, as in a mall |
| Most returns come within (`return_days_most`) | 30 days | 14 to 45 days | Evenly | A store's own return period |
| How early they come (`return_skew`) | 1: any day as likely | 1 to 2.5 | Evenly | Above 1, most come in the first two weeks |
| Returns after that (`late_return_share`) | none | 0% to 15% of returns | Evenly | The owner who makes an exception |
| How much later, on average (`late_return_days`) | - | 10 to 40 days | By ratio | Most are a little late, a few come after 60 or 90 days. Never more than 120 days after the sale |
| Returns that can be sold again (`sellable_share`) | 90% | 50% to 100% | Evenly | From shoes worn outside to clothes with the tag still on. Drawn here, used by the runtime |

Two things stay as they were on purpose:

- **The luck is the same luck.** With habits, a style that was the best stays the best, and a
  shopper who brings something back still does. A day that was closed stays closed in a store that
  closes more often. Only sizes, limits and times change. So a run with habits can be laid next to
  one without.
- **The clip on appeal moves with the spread.** Today appeal is held between 0.05 and 15. In a store
  with a spread of 1.8 that becomes 0.0074 and 84. A fixed limit would have made ties of exactly the
  hits that such a store is about.

## Sizes, and what the range does

These two came later (28 December, after the audit's rows H1 and H7). They are fields of the same
`DemandHabits`, with 0 as today's value.

| What (field) | Today, in every store | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Styles that run small or large (`size_lean`) | 0: every style sells in the store's one mix of sizes | 0 to 0.6 | Evenly | At 0.6, a style with a usual lean is wanted 3.3 times as much at one end of the sizes as at the other, next to the store's mix. At 0.1 it is 1.2 times |
| Pull of the range (`range_pull`) | 0: the range does not change how many ask | 0 to 0.6 | Evenly | At 0.6, twice the opening range wins 1.4 times the requests, and no range wins more than 2.5 times |

- **The lean moves which style a shopper wants, not how many shoppers a size has.** A shopper still
  draws a size from the store's curve first. Each style and colour has a slope along the sizes, mostly
  shared by the colours of the style, and a little noise per size. As many styles run small as large.
- **The pull compares today's range with the range of the first day,** size by size. What counts is the
  appeal of all that has launched. Age and trends are not in it. For a range that is `times` as good as
  the opening one, the chance to ask is `times / (pull + (1 - pull) * times)` as high. It is 1 on
  the first day, so today's level is kept there. It needs `opening=` in `prepare`, and without that
  there is no pull.
- **The pull looks at the range and never at the shelf,** so two buying rules still meet the same
  shoppers. `catalog.py` sizes a range from the store's traffic and its chance to buy, and neither
  changes. If a later rule lets an *owner* drop a style, the rows differ per owner and so will the
  number of requests. Then a comparison of buying rules needs `range_pull` at 0.

## A region's trends and moods

The trend and the mood for cheap or dear goods belong to the region and are the same for all its
stores, with or without this setting. `drawn_spells=True` changes when they begin and how strong
they are:

| What | Today, in every region | With `drawn_spells` | Drawn |
| --- | --- | --- | --- |
| How long a trend lasts (`TREND_DAYS`) | 14 days, on one grid everywhere | 7 to 42 days, then the next begins | By ratio |
| How strong it is (`TREND_SIZE`) | 5 times up or down | 1.5 to 8 times up or down, per trend | By ratio |
| How often there is none, one up, one down | A half, a third, a sixth | The same | - |
| How long a mood lasts (`ECONOMY_DAYS`) | 91 days, on one grid everywhere | 45 to 180 days | By ratio |
| The mood itself | 0, 0, -0.5, 0.6 or 1 | 0 for 40% of the moods. The others are any number from -0.5 to 1 | Evenly |

Each seed and region has days of its own on which spells begin. The spells are drawn 3,000 days at a
time and kept in a cache, so a day's market is quick to find and does not depend on which days were
asked before. The stretches fit end to end without a spell that is too short or too long.

## One trial in the real runtime

This trial was made before `size_lean` and `range_pull` existed. [CALENDAR.md](CALENDAR.md) has the one
with everything on. The real runtime ran 32 stores of seed 42 and 32 of seed 7 for a year from 5 January 2026, once as
today and once with changes 1 to 5 below patched in memory. Both had the thirteen settings proposed
for training. This was a scratch script and nothing of it is kept.

All 128 store-years reconciled. Eight stores were run a second time in each arm and gave the same
rows.

| | Seed 42 today | Seed 42 with habits | Seed 7 today | Seed 7 with habits |
| --- | ---: | ---: | ---: | ---: |
| Requests for the best style and colour over the middle one, lowest store | 2.8 | 2.1 | 3.6 | 1.7 |
| The same, middle store | 9.2 | 7.1 | 10.0 | 9.4 |
| The same, highest store | 25.1 | 69.1 | 32.8 | 63.3 |
| A style's share of requests moves threefold from one week to the next, at a step of the old grid | 10.3% | 2.7% | 7.1% | 1.9% |
| The same, in the middle of a fortnight | 3.4% | 2.6% | 3.1% | 2.1% |
| Returns more than 31 days after the sale | 0% | 9.0% | 0% | 11.2% |
| More than 60 days | 0% | 1.1% | 0% | 1.3% |
| More than 90 days | 0% | 0.3% | 0% | 0.3% |
| Longest gap in days | 31 | 120 | 31 | 120 |
| Returns that could be sold again | 90% | 71% | 90% | 78% |
| Closed days, lowest and highest store | 0 and 6 | 0 and 9 | 1 and 7 | 0 and 9 |
| Requests | 444,952 | 418,992 | 598,297 | 568,447 |
| First choice not met | 16.87% | 13.39% | 16.93% | 14.75% |

- In the 24 stores with a spread under 0.9, the best-selling tenth of styles and colours took 35%
  of the requests today and 23% with habits (middle store). In the 23 stores with a spread over 1.3
  it went from 38% to 49%.
- **There were 5% to 6% fewer requests.** Special days explain it: worked out for the same stores,
  they give 5% to 6% fewer expected requests, and 3 to 4 points of that are the shocks, which are
  milder on average than 0.1, 2 or 6 times.
- **Fewer first choices were missed.** We did not measure which habit does that. Whoever compares a
  run with habits to an older run has to know that both levels moved.
- The two seeds are development seeds. This shows that the habits work together, and not how large
  each effect is.

## What the runtime has to change to switch it on

**Done on 28 Dec 2026** as the settings `demand_habits` and `drawn_spells`. With `catalog_habits` on, the
owner judges the store's own spread of appeal. The forecasting yardstick (`simulate/audit/ceiling.py`)
does not know either setting and refuses such a run. The list is kept as the record. The names are those of `assembly.py` and `troubles.py` at `e9a249d`.

1. **Two settings in `WorldOptions`,** both off by default. For example `store_demand_habits` (the
   store's own numbers) and `drawn_spells` (the region's). They work apart and together.
2. **The habits.** In `world_store`, `habits = demand_habits(seed, store.store_id)` with the setting
   on, and `USUAL` with it off. Give them to `WorldDemand` as a new field.
3. **The menu.** In `WorldDemand.requests_for`, call
   `prepare(..., habits=self.habits, drawn_spells=options.drawn_spells)`. That covers appeal, ageing,
   trends, the time of a return and `size_lean`. For `range_pull`, also work out
   `opening = range_appeal(seed, store, rows, first_day, habits)` once in `world_store`, give it to
   `WorldDemand` and pass `opening=` here. Without it that habit does nothing and says nothing.
4. **Special days.** `_conditions` calls `conditions(seed, store, day, habits=habits)`. It has two
   callers, `requests_for` and `closed_days`, and **both need the same habits**. Otherwise shoppers
   arrive on a day on which the store is shut.
5. **Returns that can be sold again.** `DrawnTroubles` needs a field for the store's share, in place
   of `SELLABLE_SHARE` in `return_visit` and in `settings()`, which writes it to the manifest.
6. **The manifest.** Write `resolved["demand_habits"] = asdict(habits)` with the setting on. They are
   all plain numbers. It is hidden truth and never a feature. The setting `drawn_spells` is in the
   options by itself.
7. **Caches.** The runtime has none to change. The world's own caches already tell stores with
   different habits apart.
8. **Whoever asks for the market again** has to pass the same `drawn_spells`:
   `market(seed, zone, day, trends=..., drawn_spells=...)`. In a hidden report
   `trend_factor(..., habits=...)` needs the store's habits too.
9. **Papers and tests.** The data card needs a row for each setting, and the checks lane has to know
   both names.

**A choice for later:** `catalog.py` gives more of the opening stock to styles that are wanted more
(`_informed_opening`). It asks `lifecycle` without habits, so the buyer knows the right order of the
styles but bets as if the spread were 1.1. We left it: an owner does not know how extreme the hits
will be. To let the buyer know, pass `spread=habits.appeal_spread` to that one call. In a third arm of the trial that hardly
mattered: 13.51% of first choices were not met where it was 13.39%, and 14.85% where it was 14.75%.

## What it does not do

- No shopper buys two things, and none stays away after an empty shelf.
- No store is cheap or expensive as a whole. These three are separate work.
- Every fad of one store starts at the same multiple and falls to the same floor. Only their speed
  differs.
- A store reacts to all four holidays in the same way, and it is open on all of them. The
  [calendar](CALENDAR.md) changes that.
- A shock lasts one day. A store never closes for a week.
- The short lists in `traffic.py` and `product.py` stay: three ways for days to differ, five mixes of
  shapes, three thresholds for a markdown.
- A late return is as likely to be sold again as an early one.
- A store has no habits that go together: one with wild trends is no more likely to have hits.
- It does not show that a model gets better on a real store. Only a trained model on real data can
  show that.
