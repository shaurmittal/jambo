# The gap to real data: the generated side

27 Dec 2026, task 2 of the brief. **The real side is not here yet,** so this page cannot say whether generated stores look real. `PLAN.md` defines every measure.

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

**How it was checked.** A separate agent recomputed the tables with its own code, and all 108 cells matched. Its own classifier, with other features, also landed near 0.5 (0.47 to 0.55 over the six pairs). The four runs carry three commit names (`b5aacf7`, `8654590`, `0e4b786`). Only files of this lane differ between them.
