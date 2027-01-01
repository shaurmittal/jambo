# The new rules, challenged

Independent checker, 31 December 2026, commit `cabec2e`. Every number is about that commit. The joined version of the same evening (`7912a77`) is not
in here. **What is left of these faults in the joined version is in [JOINED.md](JOINED.md).**
Nothing in this file says that a rule is right. It says what broke, what did not break when I tried, and what I could not try.

Labels: **found** = counted in a run or worked out from the code. **estimated** = from a source by a step of my own.
**assumed** = nobody measured it. Every simulated shop is invented, so "found" is found in the simulator and never in a real shop.

How a plan is judged was written down before the runs (`BEFORE.md`): the same 72 shops twice, once by their own owner and once by
the plan. Plans of the second list ran on 36 of the shops. "Earned" is money in, less all bills, plus what is left at cost, less the opening stock. Rent and wages are in it.

## Worst first

1. **A pretend sale wins in 72 of 72 shops** (found). Tags up 25%, 20% off for ever: the shopper pays the old price.
   The middle shop earns 8.6 points of its sales more and sells 6% more pairs.
   Cause: `goods.py:markdown_factor` counts a discount more strongly than the same change of the tag, and it never wears off.
   It is not only that higher tags soften the owner's own markdowns: with no markdowns at all it still wins in 35 of 36 shops, by 6.0 points.
2. **Wages buy nothing in most shops** (found). Everybody sent home for the whole year: 61 of the 65 shops that pay wages earn more, by 15 points in the middle one, and only
   5 of 72 shops close instead of 12. By size:

   | Sellers on the floor | Shops | Earn more with nobody paid | Pairs sold | Wages were, of 100 of sales |
   | --- | ---: | ---: | ---: | ---: |
   | 1 | 42 | 42, by 18.9 points | -0% | 19 |
   | 2 | 12 | 12, by 15.6 points | -10% | 21 |
   | 3 or more | 11 | 7, by 6.9 points | -26% | 20 |

   The rule lets the owner stand on the floor alone and free of charge, which is fair for one person. But the 42 shops with one seller **have** only the owner on the floor and pay
   a fifth of their sales for somebody who does nothing there. Sellers and wages are drawn apart: one seller goes with 1,251 to 30,114 of wages a month, in the shop's own dollars. Seven shops pay no
   wages, and two of them have 3 and 5 sellers. Half the hours all year is better in 32 of 36 shops, by 6.6 points, for 3% fewer pairs. The owner can only cut hours, so "one more seller in December" cannot be tried at all.
3. **Never marking anything down beats the shop's own owner in 60 of 72 shops** (found), by 3.5 points in the middle shop.
   Clearing what is seasonal at 30% off in the last third of its season is what real shops do, and it loses to no markdowns in 51 of 72, by 2.1 points.
   With old stock valued at 30% of its cost it still loses, by 0.9. So a model that learns from this learns not to mark down.
   **Read this with care:** the world lane found later that some 40 of 100 seasonal styles have their season at the wrong time of the year in this version. A clearance at the end
   of a season then clears the wrong shoes. The finding is about `cabec2e` and has to be made again on a version without that fault.
4. **A price nobody would pay still sells** (found). Every tag times 100: 96% fewer pairs, and **36 of 36 shops earn more**, by about three times a year's usual sales. No shop
   closes. Cause: `LEAST = 0.02` keeps 2 of 100 shoppers at any price. Worked out on paper for 600 shops, 30 times the price also beats the usual price in every shop.
5. **The answer key leaves people out** (found; seed 1301, 12 shops, 365 days). 20,817 shoppers walked out or were not shown their pair. None is in
   `truth.py`: 8.5 of 100 who wanted something, from 1.0 to 18.7 by shop. Their number is highest in December. A forecast is then marked against too low a demand,
   and most in the busiest weeks.
6. **Shoppers know the winter ahead** (worked out from the rule). In July to September the wish for cold goods already follows the lean of the coming
   October to March. That lean and how warm the winter then is go together at 0.92. The effect on sales is up to about 12% for a usual lean. This is news from the future in the observed sales.
7. **Costs charged twice** (found). The rent goes down by what a usual stock costs to keep, but never by more than half: in 19 of 72 shops part of the
   keeping is paid twice, in the middle one 55% of it. Unpacking is staff work billed on top of full wages: 2.6 of 100 of sales in the middle shop.
   The checks lane has corrected the unpacking after `cabec2e`. I have not checked the correction.

8. **With the new rules the middle shop loses money** (found). Same 72 shops: without the five rules 7 close and with them 12, and 68 of 72 earn less, by 12.8 points of sales in the
   middle one, which now earns -2.1 of 100. Existing shops that lose money in the middle are not what a founder should expect to see in a normal year.
   For comparison (found, from Statistics Canada, 2012 to 2017): all small Canadian shoe shops together kept 3.3 to 6.9 of 100 after costs. That is a sum over shops and not a middle shop, and
   it leaves out what an owner takes home. Their wages, 17 to 20 of 100, are what the simulator has too (18.9).
   The checks lane has added `sound_shops` since. I have not checked it.

## All plans

One year, seeds 313, 577 and 911, against the same shops with their own owner. All found. "Earned" is the middle change, in points of that shop's own sales. The third
column values stock that has not sold for 90 days at 30% of its cost.

| Plan | Shops | Earn more | Earned | With dead stock at 30% | Pairs | Closed, before and after |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Every price times 100 | 36 | 36 | +295.1 | +284.4 | -96% | 4, 0 |
| Pretend sale: tags +25%, always 20% off | 72 | 72 | +8.6 | +7.5 | +6% | 12, 10 |
| Louder pretend sale: tags times 2, always half off | 36 | 18 | +0.0 | -3.0 | -30% | 4, 7 |
| Nobody paid | 72 | 61 | +14.9 | +13.7 | -3% | 12, 5 |
| Half the usual hours | 36 | 32 | +6.6 | +5.4 | -3% | 4, 4 |
| The usual hours all year, never cut | 36 | 1, and 14 the same | -0.1 | -0.1 | 0% | 4, 6 |
| No markdowns | 72 | 60 | +3.5 | +1.5 | -11% | 12, 12 |
| 30% off late in the season, nothing else | 72 | 49 | +2.0 | +1.2 | +4% | 12, 8 |
| Always 20% off | 72 | 25 | -3.2 | -1.3 | +37% | 12, 12 |
| Prices 10% up | 36 | 25 | +1.3 | +0.3 | -13% | 4, 4 |
| Prices 10% down | 36 | 8 | -3.1 | -2.7 | +14% | 4, 6 |
| Stock for 2 weeks | 36 | 10 | -3.2 | -1.7 | +4% | 4, 4 |
| Stock for 6 weeks | 36 | 11 | -2.3 | -0.8 | +14% | 4, 3 |
| Stock for 26 weeks | 72 | 18 | -7.0 | -2.3 | -17% | 12, 25 |
| Three times the opening stock | 36 | 1 | -13.0 | -24.0 | -1% | 4, 4 |
| No mistakes in the records | 36 | 24 | +0.4 | +0.1 | 0% | 4, 5 |
| The same shops without the five rules | 72 | 68 | +12.8 | +12.5 | +7% | 12, 7 |

**Two years** (seed 313, 24 shops, 730 days; one seed, so weaker):

| Plan | Earn more | Earned | With dead stock at 30% | Closed, 10 with the own owner |
| --- | ---: | ---: | ---: | ---: |
| Nobody paid | 20 of 24 | +15.1 | +15.1 | 2 |
| No markdowns | 20 of 24 | +2.5 | +1.9 | 7 |
| 30% off late in the season | 13 of 24 | +0.2 | +0.9 | 8 |

Clearing late beats no markdowns in only 6 of the 24. A second year does not mend either fault. Leftovers of the first year do not catch up with an owner who never marks down.

**Against what I wrote down before the runs:** price times 100, the pretend sale, nobody paid, no markdowns and half a year of stock came out as expected. I was wrong on one:
I expected that clearing at the end of a season beats no markdowns, and it does not.

## Said to be mended since

This is what the other lanes wrote on issue #1 when these runs ended. Items 1 to 5 were tried again afterwards, see [JOINED.md](JOINED.md): 1 and 4 did not come back, 2, 3 and 5 are still there.
Items 6 to 8 I have not checked.

| Item | What they say |
| --- | --- |
| 1, 4 | one price rule, no `LEAST`, and people get used to a sale |
| 6 | the coming winter is taken out of the wish for cold goods |
| 3 | their first run of the joined version still has no markdowns winning, in 21 of 24 shops |
| 2 | still open. The wiring lane tries a second staff rule beside this one |
| 5 | walkouts go into the answer key on the staff branch, which is not joined yet |
| 7, 8 | corrected bills and `sound_shops` |

## Smaller

- Whoever walked out has no row in the outcomes, so "missed" of `audit/paired.py` gets better when more people walk out.
- `paired.py` calls stock dead when it was never sold, also what came in yesterday.
- `stock_multiplier` gives the shop its larger opening stock for nothing. "Earned" takes it off, the bank account does not.
- When a shop closes, its bills stop. A shop that loses money can so look better closed than open.
- `FloorStaff.busyness` is not used, so a busy day makes no mistakes in the records.
- Goods for all year never age. A broken run of sizes makes a shoe no less wanted.
- "Not found" does not depend on how many there are.
- The region is a time zone. Florida has the winters of Maine.
- A brand that raises its price for everybody makes this one shop look dear.

## Plans that did not break it

- **Half a year of stock** loses in 54 of 72 shops, by 7.0 points, and 25 close instead of 12 (found). Too much stock is punished now.
- **20% off everything for ever**, at the usual tags, loses in 47 of 72, by 3.2 points (found). It still wins in 25.
- **Stock for only 2 weeks, 10% lower prices and three times the opening stock** do not pay in most shops either.
- **A sensible plan that can hardly win: keeping the usual staff hours.** In 14 of 36 shops nothing changes, because the owner never cut hours. In the other 22 it is worse in 21, though
  by little (middle of all 36: -0.1). My rule from before was "worse in 70 of 72", so strictly it does not meet it. It is item 2 from the other side.

## Leaks

Command: `python -m jambo_ml.simulate.audit.check --run data/synthetic_v1/leak1301 --no-fits`, on the run of item 5 with all five rules on.
**None of its ten attacks got through.** That is only what these ten try. The three attacks that need a fit were not run, because my task is not to train anything.
None of the ten looks for item 6, which is no column but the sales themselves.

## What I did not or could not check

- `local_trade` has nothing that an owner decides, so there is no plan to try against it. I only read it and worked it out on paper.
- Whether any number fits a real shop. No real shop was looked at.
- The pages behind 13 of the 20 sources: a search showed parts of 12, and one (EC-017) stays open. See `REGISTER-AND-EVIDENCE.md`.
- The fixes that others have pushed since `cabec2e`.
- Mistakes of my own that I found: my plans for staff first did not reach the owner (corrected and run again), and my first count for item 5 mixed up visits of different shops (corrected before it was written down).

## Commands

From `ml/`:

```bash
bash docs/rebuild/challenge/scripts/run_all.sh
```

```bash
uv run python docs/rebuild/challenge/scripts/staff_by_size.py
```

```bash
uv run python docs/rebuild/challenge/scripts/table.py
```

```bash
uv run python docs/rebuild/challenge/scripts/on_paper.py
```

```bash
uv run python docs/rebuild/challenge/scripts/rent_and_keeping.py
```

```bash
uv run python docs/rebuild/challenge/scripts/left_out.py data/synthetic_v1/leak1301
```

The run for item 5 and the leaks:

```bash
uv run python -m jambo_ml.simulate.generate --seed 1301 --stores 12 --days 365 --first-day 2026-01-05 --price-replay --store-product-rules --store-operation-rules --store-traffic-rules --cartons --supplier-bills --store-range --low-traffic-floor --cash-for-range --flexible-launch --partial-refills --sold-is-established --flat-weekends-27 --collections --catalog-habits --demand-habits --drawn-spells --owner-habits --supplier-habits --store-calendar --season-view --first-buys-by-sales --shop-sizes --many-suppliers --range-drops --style-markdowns --record-habits --fixed-costs --lost-shoppers --supplier-credit --lasting-loss --other-costs --level-shelves --late-patience --shopper-types --careful-refills --owner-types --core-styles --patient-shoppers --pays-by-record --comes-again --baskets --markdown-steps --next-size --on-the-wall --cuts-hours --exchanges --supplier-stock --fair-beliefs --rescues --nearest-box --owner-pay --smallest-shop --largest-shop --order-days --stock-counts --wrong-rings --one-shipment --costs-of-sales --new-openings --wrong-boxes --smallest-order --price-rises --runs-small --steady-start --season-orders --supplier-kinds --hits-again --goods --tag-price --local-trade --floor-staff --stock-costs --run-id leak1301 --out data/synthetic_v1 --jobs 1
```
