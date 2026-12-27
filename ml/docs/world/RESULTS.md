# Store generator comparison • 27 December

Across four development seeds the five changes together moved missed
first choices from 19.34% to 15.23%. Customers leaving empty-handed fell
from 13.26% to 10.21%. The miss rate improved in 120 of 128 stores.
The range also narrowed from 32,258 to 19,200 variants, a 40.5% reduction.
A smaller catalog changes the products shoppers can ask for. These are
synthetic scenarios, not evidence that real stores should drop styles.

## One year, adding one change at a time

| Mode | Requests | First choice missed | Left empty-handed | Frequent deferrals | Worse stores | Median stock change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| original | 1,701,427 | 19.34% | 13.26% | 30 | 0 | +0.00% |
| range | 1,697,978 | 18.26% | 12.39% | 3 | 18 | -19.82% |
| informed_range | 1,697,831 | 17.24% | 11.57% | 3 | 19 | -22.73% |
| combined | 1,697,921 | 16.34% | 11.03% | 3 | 9 | -19.40% |
| capped | 1,697,316 | 15.16% | 10.17% | 3 | 8 | -20.83% |
| capped_packs | 1,696,996 | 15.23% | 10.21% | 0 | 8 | -29.06% |

The range adjustment accounts for the largest drop in frequent deferrals.
Redistributing opening units reduced the January–February miss rate from
38.59% to 32.71%.
Smaller lots removed the last three frequent deferrers but increased the
pooled miss rate by about 0.07 percentage points versus capped. Reserve
the fixed-range control for checking how much the number of variants
changes a conclusion.

### Miss rates by development seed

| Seed | Original | Range | Informed range | Combined | Capped | Capped packs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 42 | 21.03% | 20.16% | 18.60% | 17.57% | 16.26% | 16.34% |
| 7 | 21.48% | 20.96% | 20.00% | 19.26% | 17.81% | 17.81% |
| 11 | 18.37% | 15.87% | 14.86% | 13.75% | 12.76% | 13.02% |
| 23 | 14.27% | 13.06% | 12.62% | 11.79% | 11.07% | 11.09% |

### Stores worsening by more than one percentage point

| Seed | Store | Variants | Original misses / requests | Final misses / requests | Change in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| 42 | 31 | 279 → 114 | 1,001 / 5,092 | 1,150 / 4,736 | +4.62 |
| 11 | 7 | 217 → 67 | 558 / 3,352 | 639 / 3,352 | +2.42 |
| 23 | 11 | 310 → 161 | 873 / 7,174 | 974 / 6,737 | +2.29 |
| 42 | 22 | 235 → 153 | 1,230 / 7,805 | 1,381 / 7,805 | +1.93 |
| 7 | 5 | 223 → 52 | 274 / 2,137 | 299 / 2,137 | +1.17 |

## One-year controls

| Mode | Requests | First choice missed | Left empty-handed | Frequent deferrals | Worse stores | Median stock change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| floor | 1,701,716 | 18.60% | 12.77% | 31 | 33 | +1.73% |
| mix | 1,701,489 | 18.17% | 12.33% | 31 | 12 | -2.36% |
| packs | 1,700,345 | 18.73% | 12.70% | 0 | 38 | -12.54% |
| fixed | 1,700,600 | 16.80% | 11.34% | 0 | 16 | -11.58% |
| negotiated | 1,697,546 | 16.44% | 11.08% | 0 | 14 | -28.98% |
| flexible | 1,697,913 | 16.31% | 11.00% | 0 | 9 | -22.00% |
| both | 1,697,562 | 16.40% | 11.04% | 0 | 14 | -29.14% |

The control named fixed uses the original 24 styles with informed opening,
a delivery allowance and smaller lots. It retains the earlier trend draws.
The both control adds flexible launches to negotiated and retains those
same draws. Neither is equivalent to capped_packs.

## Two continuous 52-week windows

The second window carries inventory, invoices, reservations and order
history forward. The comparison uses 728 days to align weekdays. The first
window is one day shorter than the one-year trial.

### From 5 January 2026

| Mode | Requests | First choice missed | Left empty-handed | Frequent deferrals | Worse stores | Median stock change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| original | 1,697,358 | 19.35% | 13.27% | 30 | 0 | +0.00% |
| combined | 1,693,865 | 16.36% | 11.04% | 3 | 9 | -19.37% |
| negotiated | 1,693,491 | 16.45% | 11.10% | 0 | 14 | -28.96% |
| calm | 1,693,425 | 13.40% | 8.99% | 3 | 5 | -23.86% |
| capped_packs | 1,692,940 | 15.24% | 10.22% | 0 | 8 | -28.99% |

### From 4 January 2027

| Mode | Requests | First choice missed | Left empty-handed | Frequent deferrals | Worse stores | Median stock change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| original | 1,701,904 | 11.40% | 7.47% | 14 | 0 | +0.00% |
| combined | 1,695,353 | 10.43% | 6.72% | 0 | 31 | -32.36% |
| negotiated | 1,694,543 | 10.55% | 6.81% | 0 | 44 | -42.20% |
| calm | 1,695,098 | 8.10% | 5.15% | 0 | 14 | -37.13% |
| capped_packs | 1,694,400 | 9.65% | 6.17% | 0 | 35 | -42.29% |

## How to read and reproduce the results

- Use [the comparison script and settings](HANDOFF.md#reproduce-the-comparisons).
  For all one-year controls add the mode names from the controls table.
  Add capped_packs to the two-window command. Use indices 0–31 for each
  of seeds 42, 7, 11 and 23. These seeds remain development-only.
- Each scenario ran separately with a single store. All 2,304 runs
  reconciled. The 1,664 one-year runs and 640 longer runs yield 2,944
  store-window rows. One-year results for seed 42, store 0 were replayed
  across all 13 modes. All 18 reported fields matched.
- First choice missed means fulfilled variant differs from first choice,
  including substitutions. Left empty-handed counts requests with no sale.
  Sum numerators and denominators over all stores before dividing.
  Promotions, conversion and offered products may change request totals.
- Frequent deferrals count stores with a deferred purchase on at least
  90% of calendar days, using the runtime's existing hidden deferred table.
  This excludes refills blocked before allocation. Zero stores meeting
  the threshold does not mean zero deferred orders.
- Worse stores count positive changes in each store's unrounded miss
  rate against original in the same window. Stock change is the median
  across stores of each store's percentage change in the sum of daily physical
  closing inventory at cost. Each ratio compares the same currency.
- January–February uses local request dates before 1 March 2026.
  The opening period diagnoses the generator. It is outside forecast
  evaluation. These checks precede training and exclude the new optional
  [traffic mechanisms](MECHANISMS.md).

## Why the same two catalog counts appear so often

Following the checks team's thousand-store comparison, I repeated the
catalog calculation on four development seeds. The table covers indices
0–999 for each seed and automatic catalogs beginning 2026-01-05. It
uses opening inputs alone. No forecast or retail evaluation set enters
this calculation.

| Seed | Six styles | 24 styles | Count changed by a limit | Visits raised by the floor |
| --- | ---: | ---: | ---: | ---: |
| 42 | 355 | 343 | 658 | 252 |
| 7 | 359 | 359 | 668 | 237 |
| 11 | 356 | 357 | 663 | 241 |
| 23 | 353 | 356 | 657 | 239 |

For each store multiply weekly visits by its baseline conversion to get
neutral weekly requests. Round 24 times that quantity divided by 200
to the nearest integer with Python round. The catalog limits the result
to 6 through 24. For seed 42, 698 catalogs land on an endpoint. Of
these, 40 would have been exactly 6 or 24 even without the limits.
Compare weekly visits to `business(seed, index, traffic_floor=False)`
to detect the separate traffic adjustment.

### What this means for depth

These are medians across stores for seed 42. Opening variants are all
launched size and colour combinations, including those starting empty.
Depth divides opening units by opening variants. Coverage divides the
same opening units by neutral weekly requests.

| Total styles | Requests per week | Styles launched | Opening variants | Units per variant | Weeks of coverage |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6 | 37.06 | 5 | 42 | 6.52 | 7.44 |
| 7 to 23 | 107.15 | 11 | 90 | 9.21 | 7.58 |
| 24 | 423.45 | 20 | 160 | 20.62 | 7.82 |

The 24-style group spans 97–275 opening variants. Its busiest store
expects 1,451 neutral requests a week. The same style cap accommodates
very different volume mainly by changing depth. This matters for
evaluating pack sizes. Compare outcomes by range and depth before
drawing conclusions from the combined rate. These checks leave the
limits unchanged.
