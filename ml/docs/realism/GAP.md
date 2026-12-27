# The gap to real data

27 Dec 2026, task 2 of the brief. `PLAN.md` defines every measure. **Set beside ten Walmart stores (M5) so far. No shoe or clothing store yet:** the Mendeley files are not here.

## The short answer

- **On seven of nine measures, all ten Walmart stores fall inside the range of the 128 generated stores.** Those are the three on periods without a sale, the two on spread, the size of the weekly pattern and the strength of the yearly one.
- **No single generated store is inside the Walmart range on all nine at once.** The most any reaches is 7.
- **First gap: our stores' months differ more.** Seven of the ten Walmart stores have a smaller `month_swing` than any generated store, and 107 of our 128 stores have a larger one than any Walmart store.
- **Second gap: the weekday explains less in our stores.** On `weekday_strength` one Walmart store is above every generated store, and 85 of our 128 are below every Walmart store.
- **This does not show that the data is realistic.** The generated ranges are wide, so falling inside them is easy. And Walmart is not what we simulate, see below.

## Beside ten Walmart stores

Shaurya's session ran our `measure_stores` on M5 and sent the ten rows (handoff of 17:30). The window is 46 weeks from 1 June 2015, the same months as the generated one.

| Measure | Generated | Real | Real stores below | Inside | Above | No value |
|---|---|---|---:|---:|---:|---:|
| zero_days | 0.346 to 0.797 | 0.481 to 0.633 | 0 | 10 | 0 | 0 |
| zero_days_to_last_sale | 0.339 to 0.791 | 0.473 to 0.623 | 0 | 10 | 0 | 0 |
| zero_weeks | 0.076 to 0.511 | 0.132 to 0.232 | 0 | 10 | 0 | 0 |
| dispersion | 1.940 to 59.728 | 4.415 to 15.132 | 0 | 10 | 0 | 0 |
| top_fifth_share | 0.343 to 0.914 | 0.614 to 0.718 | 0 | 10 | 0 | 0 |
| weekday_swing | 0.095 to 1.450 | 0.200 to 0.521 | 0 | 10 | 0 | 0 |
| weekday_strength | 0.003 to 0.765 | 0.183 to 0.789 | 0 | 9 | 1 | 0 |
| month_swing | 0.223 to 1.961 | 0.124 to 0.419 | 7 | 3 | 0 | 0 |
| month_strength | 0.098 to 0.878 | 0.473 to 0.690 | 0 | 10 | 0 | 0 |

**Why this is a weak comparison**

- **Other goods.** M5 is groceries, household goods and hobbies. Food probably has a flatter year than shoes and clothes, so the gap in `month_swing` may be right for our stores. Only shoe and clothing stores can tell.
- **Other sizes.** A Walmart store sold 0.8 to 2.0 million units of about 3,040 products in the window. Our largest sold 70,421 units. In a large total chance evens out. That can make a pattern look stronger and a swing smaller. But among our own stores the larger ones do not have clearly smaller month swings (rank correlation -0.15), so size alone probably does not explain the first gap.
- **Other products.** A generated product is a style in one colour with its sizes added up. A Walmart product is one item.
- **Few stores.** Ten, all of one company, in three states.

## Do the optional traffic rules bring the stores closer

Codex and Shaurya's session keep `store_traffic_rules` off until this lane has compared it with observed data. The same four seeds and 128 stores were made again with it on, and each store compared with itself.

| Measure | Generated, rules on | Walmart stores inside, off | On | Generated stores up | Down | Generated stores inside the Walmart range, off | On |
|---|---|---:|---:|---:|---:|---:|---:|
| zero_days | 0.342 to 0.819 | 10 | 10 | 95 | 31 | 27 | 28 |
| zero_days_to_last_sale | 0.336 to 0.793 | 10 | 10 | 90 | 36 | 26 | 31 |
| zero_weeks | 0.088 to 0.577 | 10 | 10 | 78 | 47 | 36 | 32 |
| dispersion | 2.120 to 71.237 | 10 | 10 | 83 | 43 | 61 | 64 |
| top_fifth_share | 0.340 to 0.913 | 10 | 10 | 61 | 65 | 58 | 54 |
| weekday_swing | 0.050 to 1.620 | 10 | 10 | 67 | 59 | 49 | 60 |
| weekday_strength | 0.000 to 0.660 | 9 | 6 | 42 | 84 | 43 | 20 |
| month_swing | 0.228 to 1.747 | 3 | 3 | 77 | 49 | 21 | 7 |
| month_strength | 0.039 to 0.848 | 10 | 10 | 62 | 64 | 36 | 40 |

Two stores drew rules that equal the old behaviour and did not change at all, and a third kept the same `zero_weeks`. They are in neither column.

- **Beside these ten stores, no.** With the rules on, 6 instead of 9 Walmart stores are inside the range on `weekday_strength`, and the other counts of Walmart stores do not change.
- Seen from the other side, fewer generated stores fall inside the Walmart range on `weekday_strength` (20, not 43) and `month_swing` (7, not 21). More do on `weekday_swing` (60, not 49). The other six move by 5 stores or fewer.
- **This is no reason to drop the rules.** They were made to vary how stores differ and not to match Walmart. We suggest waiting for the shoe and clothing data before deciding.
- Units sold in the 46 weeks change by -0.2% in all stores together, and by -15% to +15% in single stores.

## The generated side

Four development seeds, 32 stores each, 480 days from 5 January 2026. Measured over 46 weeks, 1 June 2026 to 18 April 2027, from the observed tables only.

| Measure | Lowest | 5% are below | 5% are above | Highest | What it is |
|---|---:|---:|---:|---:|---|
| zero_days | 0.346 | 0.454 | 0.761 | 0.797 | share of product-days without a sale |
| zero_days_to_last_sale | 0.339 | 0.443 | 0.745 | 0.791 | the same, up to each product's last sale |
| zero_weeks | 0.076 | 0.130 | 0.409 | 0.511 | share of product-weeks without a sale |
| dispersion | 1.940 | 2.479 | 26.095 | 59.728 | how uneven a product's weeks are; about 1 is pure chance |
| top_fifth_share | 0.343 | 0.497 | 0.759 | 0.914 | share of units from the best-selling fifth of products |
| weekday_swing | 0.095 | 0.113 | 1.256 | 1.450 | busiest minus quietest weekday, in average days |
| weekday_strength | 0.003 | 0.010 | 0.620 | 0.765 | share of the day-to-day differences the weekday explains |
| month_swing | 0.223 | 0.277 | 1.489 | 1.961 | busiest minus quietest month, in average weeks |
| month_strength | 0.098 | 0.145 | 0.807 | 0.878 | share of the week-to-week differences the month explains |

The range over the 32 stores of each seed:

| Measure | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| zero_days | 0.448 to 0.796 | 0.346 to 0.781 | 0.454 to 0.797 | 0.459 to 0.794 |
| zero_days_to_last_sale | 0.436 to 0.791 | 0.339 to 0.774 | 0.442 to 0.786 | 0.443 to 0.786 |
| zero_weeks | 0.120 to 0.466 | 0.076 to 0.415 | 0.128 to 0.511 | 0.132 to 0.504 |
| dispersion | 2.344 to 52.543 | 2.073 to 59.728 | 1.940 to 23.934 | 2.257 to 18.250 |
| top_fifth_share | 0.441 to 0.779 | 0.343 to 0.715 | 0.385 to 0.914 | 0.463 to 0.827 |
| weekday_swing | 0.114 to 1.140 | 0.113 to 1.450 | 0.109 to 1.404 | 0.095 to 1.375 |
| weekday_strength | 0.011 to 0.648 | 0.007 to 0.765 | 0.003 to 0.761 | 0.003 to 0.630 |
| month_swing | 0.233 to 1.567 | 0.300 to 1.615 | 0.223 to 1.961 | 0.228 to 1.499 |
| month_strength | 0.130 to 0.878 | 0.098 to 0.851 | 0.157 to 0.835 | 0.110 to 0.863 |

- The ranges are wide. The four seeds overlap on every measure, but one seed is not enough: seed 7 has the lowest value on 5 of the 9 and the highest on 3 others.
- In every store, the products' weeks taken together are more uneven than pure chance at a steady rate would make them: the lowest dispersion is 1.94. That is not true of every single product.
- **The control for the classifier:** each seed against each other seed, 32 stores a side, gives an AUC between 0.47 and 0.56 over the six pairs and three groups of numbers. 0.5 is guessing.

**How it was checked.** A separate agent recomputed the generated tables with its own code, and all 108 cells matched. Its own classifier, with other features, also landed near 0.5 (0.47 to 0.55 over the six pairs). The four runs carry three commit names (`b5aacf7`, `8654590`, `0e4b786`). Only files of this lane differ between them. The runs with the traffic rules on are from `8df9b44`, with uncommitted files of this lane. The new tables were recomputed too: 115 of 117 cells matched and the other two are corrected. The Walmart rows are as Shaurya's session sent them; this lane has no M5 data to recompute them from.
