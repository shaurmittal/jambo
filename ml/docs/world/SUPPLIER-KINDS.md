# How many boxes come on time, by kind of brand

Each cause of a late box had a range of its own ([SUPPLIER-HABITS.md](SUPPLIER-HABITS.md)), and nobody looked at the sum. In a count over 32 stores (30 December, computed once) **half of all pairs came after the promised day, and a fifth by more than two weeks.** Nobody meant that: with only one cause left on, 72 to 89 of 100 come on time.

**Ishnoor's answer (30 December), a guide and no fixed value, of 10 boxes:**

| | By the promised day | 1 to 14 days late | Over two weeks late | Never |
| --- | ---: | ---: | ---: | ---: |
| Established and core brands | 8 to 9 | 0.8 to 1.5 | 0.2 to 0.6 | 0.1 to 0.3 |
| Smaller and seasonal brands | 6.5 to 7.5 | 1.5 to 2.2 | 0.8 to 1.3 | 0.3 to 0.6 |

What the simulator had "only fits a crisis year or a disorganized vendor". And an established brand sends 1 to 1.5 of 10 boxes short on the core sizes.

**The setting is `supplier_kinds`, off by default and not wired yet.** The code is `world/supplier_kinds.py`. It needs `supplier_habits` and `one_shipment`.

## How it works

1. **Each brand is of one kind,** the same for all its stores.
2. **The whole is drawn first:** how many of its boxes are late, how many of those by more than two weeks, and how much never comes.
3. **Then it is shared out** to the brand's own lateness and its bad fortnights, in the proportion that the brand has them today. A brand whose boxes mostly wait in bad fortnights still has mostly those. The days that a late box takes follow from the share over two weeks.
4. **A box is short as a whole.** One throw says whether anything is missing in it, and only then is there a throw for each size. Without the setting each size is thrown by itself, and something is missing in most large boxes.
5. **A badly run brand stays as every brand is today.**
6. Everything else of a brand stays: how long it promises, its packs, its terms, its bills, and how often it is early.

**The dice stay the same.** A box that is late with the setting was mostly late without it.

## What a brand draws

| What | Established | Small | Badly run | |
| --- | --- | --- | --- | --- |
| Of 100 brands (`KINDS`) | 55 | 40 | 5 | Our assumption |
| Of 100 boxes, late (`LATE`) | 5 to 26 | 14 to 44 | As today | Around Ishnoor's answer, and wider on both sides |
| Of the late ones, over two weeks (`VERY_LATE`) | 12 to 40 | 22 to 50 | As today | The same |
| Never comes, of 100 (`NEVER`) | 0 to 4 | 0 to 9 | As today | The same |
| Boxes in which something is missing (`SHORT`) | 5 to 20 | 10 to 35 | Each size by itself | Ishnoor for established ones. The small ones are our assumption |
| Of the sizes in such a box, short (`SHORT_SIZES`) | 10 to 50 of 100 | The same | | Our assumption |

All are drawn evenly. **What comes out,** for 500 made-up brands with 60 orders of 8 sizes each (seed 42), computed once and not tuned:

| Of 100 boxes that come | On time | 1 to 14 days late | Later | Never, of all | Short |
| --- | ---: | ---: | ---: | ---: | ---: |
| Established | 85 | 11 | 4 | 2 | 14 |
| Small | 71 | 18 | 11 | 5 | 25 |
| Badly run | 61 | 21 | 18 | 8 | 83 |

- **A box promised for a Sunday that comes on Monday** counts as on time here. Many suppliers bring nothing on a weekend, and promise it all the same.
- **By brand** 62 to 100 of 100 are on time among the established ones, and 43 to 93 among the small ones.

## One trial

The first 8 stores of the seeds 42, 7, 11 and 23, 480 days, `shaurya/simulation` `fbf8b90` with everything and `steady_start` on, a changed copy of the runtime, computed once.

| 32 stores | Without | With |
| --- | ---: | ---: |
| Of 100 pairs ordered: there by the promised day | 41 | 59 |
| 1 to 14 days late | 22 | 18 |
| Later | 7 | 4 |
| Called off by the owner or the supplier | 19 | 8 |
| Refused at once, the supplier has none | 7 | 8 |
| First wishes missed, average store | 40.1% | **36.2%** |
| Stores that miss over half | 7 | 5 |
| Order evenings short of money | 28% | 27% |
| Closed | 5 | 6 |
| Pairs ordered | 564,199 | 520,316 |
| Pairs that came | 390,620 | 421,546 |
| Pairs sold | 421,827 | 442,024 |

- **26 of the 32 stores miss at least a point less, and none a point more.**
- **Owners call off 8 and not 19 of 100 pairs.** Most of what they called off before was only late. So they order less and get more.
- **What gets worse:** one shop more closes.
- The day here is the plain promised day, so a box that comes on Monday and not on Sunday counts as late.
- **No number was moved after this trial.** The ranges are around the founder's answer and were written down before it.

## What the runtime has to change to switch it on

The names are those of `assembly_back_office.py` at `fbf8b90`.

1. **The setting `supplier_kinds`,** off by default, only with `supplier_habits` and `one_shipment`.
2. **Once per supplier:** `kind = supplier_kind(seed, name, supplier_habits(seed, name))`, where `habits_of` is filled. `habits_of[name] = kind.habits`. So the bills, the credits and all the rest follow by themselves. The kind, the new habits and `short_boxes` go into the manifest. They are hidden.
3. **In `_place`:** `deliveries(..., short_boxes=kind.short_boxes)`.
4. **In `_place_cartons`:** `habits=kind.carton_habits`, since a carton is a box by itself.
5. **`audit/own_day.py`** works out the odds of a late box from `supplier_habits(seed, supplier)`. With the setting it needs the habits of the kind.

## What it does not do

- **Which size is missing is luck.** In life the core sizes run out first.
- **What a supplier refuses because it has none** (`supplier_stock`, 7 of 100 pairs) is not in these numbers. The store hears of it within days.
- **The kind has nothing to do with price or season.** A small brand is not dearer, and a brand of winter boots is not more often a small one.
