# The new rules, challenged

**Draft, runs still going.** Independent checker, 31 December 2026, commit `cabec2e`. Later changes on `ishnoor/realism-rebuild` are not in here.
Nothing in this file says that a rule is right. It says what broke, what did not break when I tried, and what I could not try.

Labels: **found** = counted in a run or worked out from the code. **estimated** = from a source by a step of my own.
**assumed** = nobody measured it. Every simulated shop is invented, so "found" is found in the simulator and never in a real shop.

How a plan is judged was written down before the runs (`BEFORE.md`): the same 72 shops twice, once by their own owner and once by
the plan. "Earned" is money in, less all bills, plus what is left at cost, less the opening stock. Rent and wages are in it.

## Worst first

1. **A pretend sale wins in 72 of 72 shops** (found). Tags up 25%, 20% off for ever: the shopper pays the old price.
   The middle shop earns 8.6 points of its sales more and sells 6% more pairs.
   Cause: `goods.py:markdown_factor` counts a discount more strongly than the same change of the tag, and it never wears off.
2. **Wages buy nothing in most shops** (found). Everybody sent home for the whole year: 61 of the 65 shops that pay wages earn more, by 15 points in the middle one, and only
   5 of 72 shops close instead of 12. By size:

   | Sellers on the floor | Shops | Earn more with nobody paid | Pairs sold | Wages were, of 100 of sales |
   | --- | ---: | ---: | ---: | ---: |
   | 1 | 42 | 42, by 18.9 points | -0% | 19 |
   | 2 | 12 | 12, by 15.6 points | -10% | 21 |
   | 3 or more | 11 | 7, by 6.9 points | -26% | 20 |

   The rule lets the owner stand on the floor alone and free of charge, which is fair for one person. But the 42 shops with one seller **have** only the owner on the floor and pay
   a fifth of their sales for somebody who does nothing there. Sellers and wages are drawn apart: one seller goes with 1,251 to 30,114 of wages a month, in the shop's own dollars. Seven shops pay no
   wages, and two of them have 3 and 5 sellers. The owner can only cut hours, so "one more seller in December" cannot be tried at all.
3. **Never marking anything down beats the shop's own owner in 60 of 72 shops** (found), by 3.5 points in the middle shop.
   Clearing what is seasonal at 30% off in the last third of its season is what real shops do, and it loses to no markdowns in 51 of 72, by 2.1 points.
   With old stock valued at 30% of its cost it still loses, by 0.9. So a model that learns from this learns not to mark down.
4. **A price nobody would pay still sells** (worked out from the rule, 600 shops): `LEAST = 0.02` keeps 2 of 100 shoppers at any price, so 30 times the
   price brings in more money than the usual price in every shop.
5. **The answer key leaves people out** (found; seed 1301, 12 shops, 365 days). 20,817 shoppers walked out or were not shown their pair. None is in
   `truth.py`: 8.5 of 100 who wanted something, from 1.0 to 18.7 by shop. Their number is highest in December. A forecast is then marked against too low a demand,
   and most in the busiest weeks.
6. **Shoppers know the winter ahead** (worked out from the rule). In July to September the wish for cold goods already follows the lean of the coming
   October to March. That lean and how warm the winter then is go together at 0.92. The effect on sales is up to about 12% for a usual lean. This is news from the future in the observed sales.
7. **Costs charged twice** (found). The rent goes down by what a usual stock costs to keep, but never by more than half: in 19 of 72 shops part of the
   keeping is paid twice, in the middle one 55% of it. Unpacking is staff work billed on top of full wages: 2.6 of 100 of sales in the middle shop.
   The checks lane has corrected the unpacking after `cabec2e`. I have not checked the correction.

8. **With the new rules the middle shop loses money** (found). Same 72 shops: without the five rules 7 close and with them 12, and 68 of 72 earn less, by 12.8 points of sales in the
   middle one, which now earns -2.1 of 100. Nobody drew that on purpose. Existing shops that lose money in the middle are not what a founder should expect to see in a normal year.
   The checks lane has added `sound_shops` since. I have not checked it.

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
- **No sensible plan was found so far that can never win.** Clearing late in the season comes nearest: it beats the owner in 49 of 72 and loses to no markdowns in 51.

## Leaks

Command: `python -m jambo_ml.simulate.audit.check --run data/synthetic_v1/leak1301 --no-fits`, on the run of item 5 with all five rules on.
**None of its ten attacks got through.** That is only what these ten try. The three attacks that need a fit were not run, because my task is not to train anything.
None of the ten looks for item 6, which is no column but the sales themselves.

## What I did not or could not check

- `local_trade` has nothing that an owner decides, so there is no plan to try against it. I only read it and worked it out on paper.
- Whether any number fits a real shop. No real shop was looked at.
- The pages behind the sources: this machine may not open them. See `REGISTER-AND-EVIDENCE.md`.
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
