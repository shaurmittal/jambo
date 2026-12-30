# How different are a thousand generated stores

27 Dec 2026, task 3 of the brief. Seed 42, 1,000 stores, 365 days, code `a36610a`. (The manifest says `8654590-dirty`, because files of this lane were being written in the same folder. No file of the simulator had changed, and the fingerprint `11066645` is the one Shaurya's Mac got.) Generated data: nothing here describes a real store.

## The short answer

- **The stores differ a lot in size, and no two are copies.** The largest sells 71 times the units of the smallest.
- **They differ less in range than in size, because the range has a floor and a ceiling.** 355 stores carry exactly 6 styles and 343 carry exactly 24, the smallest and largest number the generator allows. That is 698 of 1,000 stores.
- **A few settings explain most of it.** How many requests a store expects a week goes with nearly all of its place in the size order, and its weekend draw with most of its weekly pattern.

## What was measured

The first 90 days are left out, because a new store is still finding its feet. That leaves 39 whole weeks, from 6 April 2026 to 3 January 2027. Everything in this table comes from what a store's own systems would show.

| Trait | Lowest | 5% | 25% | Middle | 75% | 95% | Highest | What it is |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| units | 768 | 1,230 | 1,590 | 4,209 | 10,962 | 33,896 | 54,201 | units sold |
| products | 6.000 | 9.000 | 13.000 | 24.500 | 45.000 | 52.000 | 59.000 | products that sold, one style in one colour each |
| sell_through | 0.548 | 0.642 | 0.698 | 0.735 | 0.775 | 0.830 | 0.911 | units sold, as a share of starting stock, units received and returns put back |
| empty_share | 0.003 | 0.011 | 0.020 | 0.028 | 0.041 | 0.069 | 0.173 | share of size-days (one size, one day) with 0 or fewer units recorded at closing |
| zero_weeks | 0.042 | 0.115 | 0.209 | 0.275 | 0.335 | 0.420 | 0.548 | share of product-weeks without a sale |
| weekday_swing | 0.052 | 0.131 | 0.236 | 0.413 | 0.735 | 1.215 | 1.509 | busiest minus quietest weekday, as a multiple of the average day |
| month_swing | 0.082 | 0.266 | 0.419 | 0.592 | 0.843 | 1.266 | 1.771 | busiest minus quietest month, as a multiple of the average week |

A product is one style in one colour. The table is about one seed. Other seeds would move the lowest and highest values.

## Two limits that bunch the stores

**Styles.** The generator gives a store 24 styles for every 200 requests it expects a week, and never fewer than 6 or more than 24 (`catalog.py`).

| Styles | Stores | Units sold in the 39 weeks |
|---:|---:|---|
| 6 | 355 | 768 to 2,732 |
| 7 to 23 | 302 | 1,889 to 8,025 |
| 24 | 343 | 6,586 to 54,201 |

Among the 343 stores with 24 styles, the one that sells most sells 8 times what the least does. They are not alike in traffic: they expect between 197 and 1,451 requests a week. A store in the upper part of that span gets more shoppers and no more styles. Of the 698 stores at a limit, 658 were moved there by it. The other 40 would have had 6 or 24 styles anyway. Whether real stores behave like that is a question for real data. We only report that the ceiling is there.

**Visits.** The run raises the quietest stores to about 30 to 40 requests a week (`traffic_floor`). It did so for 252 of the 1,000 stores. All of them have 6 styles, and they sold between 768 and 2,085 units. The 300 stores with the fewest expected requests sold between 768 and 2,219.

## What goes with the differences

Stores are put in order on each measure and on each setting. The table gives the share of the differences in one order that goes with the other. The settings are taken one at a time and overlap, so a row does not add up to 100%.

| Trait | weekly_requests | styles | opening_units | pack_limit | weekend_lean | season_size | return_probability | segment | timezone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| units | 97% | 91% | 89% | 65% | 0% | 0% | 0% | 0% | 1% |
| products | 81% | 88% | 85% | 51% | 0% | 0% | 0% | 0% | 1% |
| sell_through | 23% | 15% | 15% | 24% | 0% | 1% | 4% | 5% | 0% |
| empty_share | 1% | 1% | 2% | 2% | 0% | 0% | 24% | 0% | 0% |
| zero_weeks | 38% | 30% | 31% | 32% | 0% | 1% | 0% | 0% | 0% |
| weekday_swing | 1% | 1% | 1% | 0% | 84% | 0% | 0% | 0% | 1% |
| month_swing | 0% | 0% | 0% | 0% | 0% | 52% | 0% | 0% | 1% |

- **Size and range** follow the expected requests: the visitors a store expects, times the share of them who want something. Visitors alone go with 61% for units. Styles, opening stock and the pack limit are partly worked out from the same requests, so they are not separate causes.
- **The weekly pattern** follows how far weekends were drawn from ordinary days.
- **The yearly pattern** follows the season a store drew for about half. 502 stores drew a flat year, and still 112 of them have months more than 0.6 of an average week apart (376 of the other 498 do). We have not split up the rest. Holidays, weather, closed days, trends, products that rise and fade, campaigns, markdowns and chance are all candidates.
- **Empty shelves go with returns more than with anything else here (24%).** Stores whose shoppers bring more back have empty shelves less often. More than 4% of size-days were empty in 149 of the 334 stores with the lowest chance of a return, 76 of the middle 333 and 34 of the 333 with the highest. The independent recheck found this, not our first draft. Codex then tested the reason in the simulator (`ml/docs/world/RETURNS.md` on `ishnoor/simulation`): the same 32 stores with returns refunded but never put back on the shelf. Putting them back meant fewer empty shelves in all 32. We checked its numbers for the ordinary runs against our own copy and they match. We did not repeat the other runs. It says how the simulator works and nothing about real stores.
- Shoes or clothes, and the time zone, go with almost nothing. The most is 5%, sell-through and shoes or clothes.

## Is any store a near copy of another

- **Exact copies: none.** All 1,000 catalogs differ, and so do all 1,000 series of daily sales.
- **Near copies:** put the stores in order on each of the seven measures and ask which pairs are close on all seven at once. Of the 499,500 pairs, 1 is within 5% of the order on every measure, and 47 are within 10%. If the seven measures had nothing to do with each other, chance alone would give about 4 or 5 pairs within 10%. Units, products, sell-through and weeks without a sale go together, and with that taken into account chance gives roughly 20 to 35. We do not know why there are still a few more here. The run of seed 7 has 28 (`GATE.md`).
- **The closest pair is not a copy.** `store-27` sells shoes and `store-946` sells clothes, and they differ in visits, opening stock and opening cash. Their results happen to be alike.
- **Most pairs' weeks do not move together.** Over all pairs, the correlation of weekly sales is between -0.37 and 0.48 for nine in ten. A few go higher, up to 0.94. Among the 47 close pairs the highest is 0.74.

## What this does not say

- Whether these differences are the size real stores have. That is task 2.
- Whether 1,000 stores are enough to train on.

**How it was checked.** A separate agent recomputed the tables from the files with its own code. All 112 cells matched, and seven sentences of the first draft were corrected. The return column was added after that and worked out by both.

To repeat it: `uv run python -m jambo_ml.simulate.realism.variety --run <run folder> --out <new folder>`
