# Handoff from the audit lane (Ishnoor + Codex)

Newest entry first. Times are IST. This lane edits only `simulate/audit/`, `tests/audit/` and `docs/audit/`. It reports and never fixes. Findings are in [`FINDINGS.md`](FINDINGS.md).

## 30 Dec 2026, 10:20 IST: the sixth 128, with hit shoes ordered again: every leak check holds. The set for the founders

Four seeds, 32 stores each, 480 days, from `a37bec4`: the fifth plus `hits_again`, and orders ahead held to the brand's smallest order. Off: `one_back`, `credit_line` and `seasonal_sells_out`. Computed once. The checks are those of `ishnoor/wire-everything` `a7d297b`.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -2.2 | -1.6 | -2.2 | -2.2 | 1 |
| Late orders, points ahead | 0.9 | 1.1 | -0.5 | -6.1 | 5 |
| Second choices, average of four samples | 0.000 | 0.001 | 0.000 | -0.004 | 0.01 |

- **Lost shoppers hold in all eight halves,** by at most 0.0075 of a margin of 0.01. That one is seed 7, second half, from all columns together. The next is 0.006. It was 0.006 in the fifth, so I read it as noise, but it is the nearest to a margin of all.
- **Nobody looks ahead** (6 tests). "Trying seeds" says leaks on three seeds, as expected on a development seed.
- **Late orders:** 4,452 of 7,980 are right. If every box had its own day 4,470 would be, and 4,130 to 4,724 in 95 of 100 draws (as many or more in 62%). Luck explains it.

**The shops, counted as the gate counts them.**

| | Fifth | **Sixth** | Sixth, existing (97) | Sixth, new (31) |
|---|---:|---:|---:|---:|
| First wishes missed, average store | 37.7% | **34.1%** | 33.0% | 37.4% |
| Middle store | 34.7% | 31.6% | | |
| Stores that miss more than half | 25 | **17** | 10 | 7 |
| Order evenings short of money | 26% | 26% | 24% | 34% |
| Close within 480 days | 25 | 26 | 17 | 9 |
| Rent of 100 dollars sold, middle payer | 7.2 | 7.1 | 6.6 | 13.9 |
| Staff of 100 dollars sold, middle payer | 15.9 | 15.6 | 15.5 | 17.3 |
| Lose money before the owner's pay | 51 | 47 | | |

- **By seed (42, 7, 11, 23):** 32.5, 36.0, 35.0, 32.8.
- **Store by store against the fifth:** 82 of 128 miss at least a point less, 10 a point more, the worst of them 3.7 points more. All stores together take 3% more money.
- **All first wishes together:** 28% missed (31% in the fifth).

| First wishes for | Missed, average store, fifth | Sixth | Stores over half, sixth |
|---|---:|---:|---:|
| evergreen | 33% | 32% | 19 |
| seasonal, main weeks | 40% | 33% | 17 |
| seasonal, last third | 50% | 40% | 23 |
| seasonal, out of season | 46% | 42% | 33 |

The gain is where the rule aims: at seasonal shoes in their season. Existing shops close a little more often than the founder's guide of 11 to 14 of 100 (17 of 97). Chance can explain that. No 1,000-store run and no dataset before both founders say yes.

## 30 Dec 2026, 08:00 IST: the fourth 128 hold too, and a wrong row in the entry below is mended

From `7e64d73`, without `supplier_kinds`. Four seeds, 32 stores each, 480 days, computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -1.1 | -1.4 | -2.2 | -1.4 | 1 |
| Late orders, points ahead | -0.8 | 0.0 | -5.9 | -4.4 | 5 |
| Second choices, average of four samples | 0.000 | 0.004 | 0.002 | 0.001 | 0.01 |

- **Everything else holds too,** lost shoppers in all eight halves by at most 0.004, and nobody looks ahead (6 tests). "Trying seeds" says leaks on three seeds, as expected on a development seed.
- **Late orders:** 2,293 of 8,423 are right. With a day of its own for every box 2,418 would be, and 2,052 to 2,738 in 95 of 100 draws.
- **My mistake in the entry below:** its row "Payments" first had -1.3, -1.4, -2.1 and -1.5. That is the older measure, against the order alone, which has not decided since 28 December. The row has the deciding one now. The verdict is the same.

## 30 Dec 2026, 07:45 IST: the fifth 128, with kinds of brands: every leak check holds

Four seeds, 32 stores each, 480 days, from `13c3e53`, everything on with `new_openings`, `wrong_boxes`, `smallest_order`, `price_rises`, `runs_small`, `steady_start`, `season_orders` and `supplier_kinds`. Off: `one_back` and `credit_line`. `hits_again` was not there yet. Computed once. The checks are those of `ishnoor/wire-everything` `9d260f4`, where `own_day.py` knows the kinds.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -2.2 | -1.7 | -2.4 | -2.0 | 1 |
| Late orders, points ahead | 2.0 | 1.2 | -0.4 | -0.8 | 5 |
| Second choices, average of four samples | -0.003 | 0.002 | 0.002 | 0.002 | 0.01 |

- **Everything else holds too,** lost shoppers in all eight halves by at most 0.006, and nobody looks ahead (6 tests). "Trying seeds" says leaks on three seeds, as expected on a development seed.
- **Late orders:** 4,198 of 7,611 are right. If every box had its own day 4,155 would be, and 3,826 to 4,400 in 95 of 100 draws (as many or more in 42%). Luck explains it.

**The shops, counted as the gate counts them.** The fourth is `7e64d73`, the same without `supplier_kinds`. Its leak checks are in the entry above.

| | Third | Fourth | Fifth | Fifth, existing | Fifth, new |
|---|---:|---:|---:|---:|---:|
| Stores | 128 | 128 | 128 | 97 | 31 |
| First wishes missed, average store | 43.2% | 41.3% | **37.7%** | 36.8% | 40.6% |
| Stores that miss more than half | 34 | 35 | **25** | 18 | 7 |
| Order evenings short of money, average store | 32% | 27% | 26% | 23% | 34% |
| Close within 480 days | 24 | 25 | 25 | 17 | 8 |
| Rent of 100 dollars sold, middle payer | 7.5 | 7.6 | 7.2 | 6.6 | 13.9 |
| Staff of 100 dollars sold, middle payer | 16.7 | 17.0 | 15.9 | 15.6 | 17.6 |

- **110 of the 128 stores miss at least a point less than in the fourth,** and 3 a point more.
- **51 of 128 lose money before the owner's pay** (47 in the third). The middle store keeps 10 of 100 dollars.
- **Beside the founder's numbers for 16 months:** 17 of 97 existing shops close (17.5%), where 11 to 14 of 100 was the guide. Of the new ones 8 of 31, where it was 16 to 27 or more. So few shops can miss by that much through luck.
- **`misses_apart`:**

| First wishes for | Of all wishes | Missed, all together | Missed, average store | Left with nothing | Stores that miss over half of these |
| --- | ---: | ---: | ---: | ---: | ---: |
| evergreen | 57% | 24% | 33% | 15% | 18 of 128 |
| seasonal, main weeks | 24% | 37% | 40% | 22% | 32 of 128 |
| seasonal, last third | 11% | 47% | 50% | 28% | 59 of 128 |
| seasonal, out of season | 9% | 44% | 46% | 24% | 50 of 128 |
| all first wishes | 100% | 31% | 38% | 19% | 25 of 128 |

## 29 Dec 2026, 22:37 IST: the 128 for the founders, with new openings: every leak check holds

Four seeds, 32 stores each, 480 days, from `b37b5b4`, everything on with `new_openings` and with owners who take nothing in a loss, without `one_back`, `wrong_boxes` and `smallest_order`. Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -1.4 | -1.4 | -1.5 | -1.4 | 1 |
| Late orders, points ahead | 0.2 | -0.2 | -5.0 | -1.8 | 5 |
| Second choices, average of four samples | 0.006 | 0.004 | -0.003 | -0.001 | 0.01 |

- **Everything else holds too,** lost shoppers in all eight halves by at most 0.006, and nobody looks ahead (6 tests). "Trying seeds" says leaks, as always on a development seed.
- **Late orders:** 2,439 of 7,310 are right. If every box had its own day 2,299 would be, and 1,985 to 2,653 in 95 of 100 draws (as many or more in 20%). Luck can explain it.

**The shops, counted as the gate counts them.** The checks lane has the same from runs of its own.

| | Exist already | New openings | All |
|---|---:|---:|---:|
| Stores | 97 | 31 | 128 |
| Close within 480 days | 16 | 8 | 24 (4, 7, 7, 6) |
| Rent of 100 dollars sold, middle payer | 6.4 | 16.5 | 7.5 |
| Staff of 100 dollars sold, middle payer | 16.4 | 17.2 | 16.7 |
| First wishes missed, average store | 41.8% | 47.4% | 43.2% |
| Stores that miss more than half | 24 | 10 | 34 |
| Order evenings short of money, average store | 29% | 42% | 32% |

- 47 of 128 lose money before the owner's pay, and the middle store keeps 10 of 100 dollars.
- **The missed wishes are the open point.** The world lane's trial on 32 stores of seeds 7 and 23 says the owner's pay makes 6.5 points of it, and has a question for the founders. So I do not repeat my trial of four.

## 29 Dec 2026, 21:05 IST: every leak check holds with the new rent, and why so many shoppers go without

Four seeds, 32 stores each, 480 days, everything on except `one_back` and `new_openings`, from `0508f70`. Seed 23 has the one-line mend of the owner's own payment. Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -1.3 | -1.4 | -1.4 | -1.6 | 1 |
| Late orders, points ahead | -2.2 | 0.1 | -8.7 | -0.4 | 5 |
| Second choices, average of four samples | -0.005 | 0.003 | -0.001 | -0.003 | 0.01 |

- **Everything else holds too,** lost shoppers in all eight halves by at most 0.003, and nobody looks ahead (6 tests). "Trying seeds" says leaks, as always on a development seed.
- **Late orders have far more cases now** (7,621, there were 535), because boxes are cut up. 2,698 are right. If every box had its own day 2,471 would be, and 2,140 to 2,826 in 95 of 100 draws (as many or more in 10%). Luck can explain it.

**The shops, counted the way the gate counts them.** The checks lane has the same numbers from runs of its own.

| | `rescues` only | With the owner's pay | With the new rent too |
|---|---:|---:|---:|
| Rent of 100 dollars sold, middle payer | 15.0 | 20.8 | **7.3** |
| Staff of 100 dollars sold, middle payer | 17.7 | 21.5 | 16.2 |
| Stores that close | 5 | 32 | **22** |
| Stores that lose money, without the owner's pay | 54 | 67 | **43** |
| First wishes missed, average store | 31.9% | 41.3% | **41.8%** |
| Stores that miss more than half | 5 | 33 | **31** |
| Order evenings short of money, average store | 3% | 35% | 29% |

- **The missed wishes came with the second column, before the new rent.** `costs_of_sales`, `order_days`, `stock_counts`, `wrong_rings` and `one_shipment` came after it. Together they hardly moved it.
- **In the trial of seed 42 it is `owner_pay`.** With it the average store misses 36.8% and is short of money on 30% of its order evenings, without it 31.1% and 4%. 11 of 32 stores are short on half of those evenings only with the pay. They miss 48% with it and 32% without. The 20 that are short on fewer than half with it miss 30% either way.
- One seed with one setting off. The world lane's trial on seeds 7 and 23 is the better proof.
- First choices missed were 29% and 36% in the entries below. Those count every request, and this counts one first wish for each person, with those who saw that it was not there.

## 29 Dec 2026, 18:02 IST: the owner's pay is what closes the shops

Seed 42, 32 stores, 480 days, on `49f309a` with `order_days` off. Computed once.

| | Lose money | Close | First choices missed, average store |
|---|---:|---:|---:|
| Everything | 13 | **8** | 32% |
| Without `owner_pay` | 11 | **2** | 27% |
| Without `nearest_box` | 14 | 8 | 32% |
| Without the shop limits | 13 | 10 | 38% |

- **Of the 8 shops that close, 6 stay open without the pay.** All six were weak already: without it they keep between -78 and 0 of 100 dollars that they sell.
- **The rent is about twice what the founders say,** in all four runs. After `costs_of_sales` the same four run again.

**Ready for `wrong_rings`:** the two checks of second choices go by what a shopper took home, and `labelled` allows a row of the till to name another size only where the hidden table says so. On seed 11 the result is the same as before.

## 29 Dec 2026, 17:03 IST: owners' pay, saving a shop, the shop limits and the nearest box, all together

Four seeds, 32 stores each, 480 days, every setting in `EVERYTHING` as it is in `37bb7a7`, on the simulator of `038c5f1`. Not in it: the shelves mend of `owner_pay`, `order_days`, `lower_rent`, `stock_counts` and `one_back`. Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -1.4 | -1.6 | -1.8 | -0.7 | 1 |
| Late orders, points ahead | 4.4 | **6.8** | 2.7 | **8.0** | 5 |
| Second choices, average of four samples | -0.002 | 0.000 | 0.002 | 0.002 | 0.01 |

- **Late orders are over the margin on seeds 7 and 23.** On the four together 51 of 535 are right. If every box had its own day 32 would be, and 7 to 71 in 95 of 100 draws (as many or more in 14%). So luck can explain it, and it does not prove that nothing is there. The runs before were also a little above their average, but they have the same seeds and many of the same boxes, so they are no new evidence.
- **Everything else holds,** lost shoppers in all eight halves by at most 0.003. Nothing shares dice, nobody looks ahead (6 tests), and the bank balance adds up with loans and with what owners take home.
- **"Trying seeds" says leaks, as always** on a development seed. See S1.

**The shops do much worse than before.** It is no leak, and the founders have to see it. "Before" is the run with `rescues` and without the four others.

| | Before | Now |
|---|---:|---:|
| Stores that lose money, without the owner's pay | 54 of 128 | **67 of 128** (14, 14, 15, 24) |
| Stores that close within 480 days | 5 | **32** (9, 5, 7, 11) |
| What the middle store keeps of 100 dollars | 4 | **-2** |
| Rent of 100 dollars sold, middle store | 15 | **22** |
| Staff of 100 dollars sold, middle store | 16 | 19 |
| First choices missed, average store | 29% | **36%** |

- **Rent goes with it.** Of the 55 stores that pay more than 25 of 100 dollars for rent, 46 lose money and 27 close. Of the 73 others, 21 and 5.
- **What came first is not shown.** A store with empty shelves sells less, and its rent is then a larger part.
- **Four settings changed at once,** and so did 45 stores. This run cannot say which one did it.

## 29 Dec 2026, 13:20 IST: everything holds, on all four seeds

Four seeds, 32 stores each, 480 days, every setting in `EVERYTHING`, now with `fair_beliefs` (`4869c6b`, whose simulator is the same as in `1c6b22b`). It has the mend of A-EXCH and the shops with final sale. `one_back` is not in it, nor the wider `baskets` of `1ac34d1`. Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -1.1 | -1.4 | -1.3 | -0.9 | 1 |
| Late orders, points ahead | 2.0 | 4.4 | 0.0 | 3.4 | 5 |
| Second choices, average of four samples | 0.000 | 0.000 | -0.002 | 0.000 | 0.01 |

- **A-EXCH is closed.** The clock of a sale says nothing any more: 0.000 ahead on seed 23, where it was 0.016 before the mend.
- **Late orders:** 33 of 560 right, and 32 would be if every box had its own day (12 to 62 in 95 of 100 draws).
- **Lost shoppers hold** in all eight halves, the furthest ahead by 0.006. Nothing shares dice, and nobody looks ahead (6 tests).
- **"Trying seeds" says leaks, as always** on a development seed. See S1.
- **Stores that lose money:** 53 of 128 (41%; 9, 11, 13 and 20), and the middle one keeps 2.8%. The same as without `fair_beliefs`.
- **Still too much on sale:** 36% of the stock in the middle store from July on, and 25% of the stores lie in Ishnoor's 10 to 25%. `fair_beliefs` does not change it.

**Tests** on `1c6b22b` with `fair_beliefs` in `EVERYTHING`: 110 in `tests/audit/`, the 6 on looking ahead with the run, and the 178 in the eight files outside this folder that take the list. Ruff is clean. The whole suite was not run here.

**This is not a sign-off for the data.** Every new rule needs the same again: the wider `baskets`, `rescues`, `owner_pay`, `smallest_shop` and `nearest_box`.

## 29 Dec 2026, 11:55 IST: suppliers that run out, with everything else on

Four seeds, 32 stores each, 480 days, every setting in `EVERYTHING`, now with `supplier_stock` (`120cc7a`). `one_back` is not in it, and neither are the mends of A-EXCH and of the owner's belief, which came later. Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -1.1 | -1.4 | -1.5 | -0.9 | 1 |
| Late orders, points ahead | 3.0 | 4.7 | -1.4 | 3.2 | 5 |
| **Second choices, average of four samples** | +0.005 | +0.007 | +0.007 | **+0.014** | 0.01 |

- **`supplier_stock` gives nothing away that I can find.** Every other check holds on all four seeds.
- **Second choices on seed 23 are A-EXCH again,** the whole seconds of a size swap. Without those 12,209 sales it is +0.001, and seed 11 is +0.002. This run was made before the mend.
- **Late orders are inside the margin on all four seeds,** for the first time since `core_styles`. 35 of 587 right, and 30 would be if every box had its own day (11 to 58 in 95 of 100 draws).
- **Lost shoppers hold** in all eight halves, the furthest ahead by 0.007. Nothing shares dice, and nobody looks ahead (6 tests).
- **Stores that lose money:** 53 of 128 (41%; 10, 11, 13 and 19), and the middle one keeps 3.1%. It was 52 without `supplier_stock`.

**New in `dice.py`:** `final-sale-v1` may be shared by the stores of a run, on purpose: each run has its own share of shops with final sale.

**Tests:** 110 in `tests/audit/` pass on `shaurya/books-from-day-one` with this line in it. The 6 on looking ahead were not run there. On this branch alone `test_the_wider_shops_share_nothing_else_either` fails until that branch is merged: it wants every listed name to be thrown, and the draw is not here yet.

**Next:** when `fair_beliefs` is in `shaurya/simulation`, it goes into `EVERYTHING` and all of it runs once more, with A-EXCH mended.

## 29 Dec 2026, 10:36 IST: cuts_hours and exchanges attacked, and one small thing found

Four seeds, 32 stores each, 480 days, everything of the last entry and `cuts_hours` and `exchanges` (`4f80e15`). `one_back` and `supplier_stock` are not in it. Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -1.2 | -1.7 | -1.7 | -0.7 | 1 |
| **Late orders, points ahead** | 2.6 | **6.0** | **7.5** | 2.9 | 5 |
| **Second choices, average of four samples** | +0.004 | +0.006 | +0.003 | **+0.013** | 0.01 |

- **Found: a sale of an exchange has no fraction of a second (A-EXCH).** It is made at the moment of the refund, and refunds are at whole seconds. All 12,977 such sales of seed 23 are, and not one of the other 380,473. So the clock of a sale says "this was an exchange", and an exchange is never a second choice. Without those sales seed 23 is at +0.005, and seed 7 falls from +0.006 to -0.004. It gives away little: the refund at the same moment says the same. No real till does it, so it should be mended before the data is made.
- **Late orders:** 55 of 825 right, and 39 would be if every box had its own day (16 to 74 in 95 of 100 draws, as many or more in 13%). As before.
- **Lost shoppers hold** in all eight halves, the furthest ahead by 0.004. Nothing shares dice, and nobody looks ahead (6 tests).
- **Stores that lose money:** 52 of 128 (41%; 9, 11, 13 and 19), and the middle one keeps 3.6%. It was 62 without the two.

**Ready for `supplier_stock`:** `EVERYTHING` has it, no dice are shared on the four seeds, and `luck.py` and `ceiling.py` refuse it. An order that the supplier calls off within 5 days is left out of the column `cancelled`: the owner is told, and it comes in runs.

**Waiting for:** the mend of the owner's belief (world lane) and of A-EXCH. Then everything once more.

## 29 Dec 2026, 08:10 IST: everything on, with the wall and the next size

Four seeds, 32 stores each, 480 days, every setting in `EVERYTHING`, now with `next_size` and `on_the_wall` (`b98280e`). `one_back`, `cuts_hours`, `exchanges` and `supplier_stock` are not in it. Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -1.2 | -1.7 | -1.6 | -0.7 | 1 |
| **Late orders, points ahead** | 3.1 | **6.1** | 2.5 | **6.8** | 5 |
| Second choices, average of four samples | -0.004 | -0.004 | -0.008 | +0.006 | 0.01 |

- **Two labels changed.** Second choices and lost shoppers now go by what the shopper *wanted*, not by what they asked for. So these two do not compare one to one with the entries below.
- **Lost shoppers hold** in all eight halves. One came to the margin: seed 23, odd stores, all columns together, +0.0100. So that half was run again on twelve samples instead of four: +0.003 on all twelve, and 0.000 on the eight new ones. Luck of the sample, not a leak.
- **Late orders:** over the margin on seeds 7 and 23, and 5.1 points ahead on the four together (53 against 19 of 669). If every box had its own day, 39 would be right, and 18 to 68 in 95 of 100 draws (as many or more in 14%). See A-LATE3.
- **Nothing shares dice** on any of the four seeds, and nobody looks ahead (6 tests).
- **"Trying seeds" says leaks, as always** on a development seed. See S1.
- **Stores that lose money:** 62 of 128 (48%; 11, 15, 15 and 21), and the middle one keeps 0.8% of its sales. It was 65 before the two settings.
- **First buy after a long pause against later demand:** 0.36, 0.40, 0.34 and 0.25, as before.

**Tests:** 114 in `tests/audit/` pass on `shaurya/simulation` `ff1d0fb`, ruff is clean. The whole suite was not run here.

**Waiting for:** `cuts_hours`, `exchanges` and `supplier_stock` to be wired, then the same checks with them.

**For the founders, still open:** may the late-order check compare with "every box has its own day"? The margin of 5 points would stay. Nothing changes until they say.

## 29 Dec 2026, 05:45 IST: baskets and markdown_steps attacked

Four seeds, 32 stores each, 480 days, everything of the last entry and `baskets` and `markdown_steps` (`9af22c6`, so before the mend of `markdown_steps` in `80eddad`). Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -1.16 | -1.66 | -1.78 | -1.06 | 1 |
| **Late orders, points ahead** | 3.6 | **7.4** | 3.1 | 3.4 | 5 |
| Second choices, average of four samples | +0.001 | -0.003 | -0.002 | +0.002 | 0.01 |

- **Lost shoppers hold** in all eight halves, the furthest ahead by 0.004. Nothing shares dice on any of the four seeds, and nobody looks ahead (6 tests).
- **Late orders:** over the margin on seed 7 only. 53 of 709 right, and 37 would be if every box had its own day (14 to 69 in 95 of 100 draws, as many or more in 13%).
- **Stores that lose money:** 65 of 128 (51%; 13, 16, 15 and 21), and the middle one loses 0.2% of its sales. It was 60 of 128 without the two.
- **First buy after a long pause against later demand:** 0.36, 0.42, 0.30 and 0.25, as before.

**Seen and not a leak:** two lines at the same moment in the sales are one receipt with two things, as on a real till. **No luck figure:** `luck.py` refuses these runs.

**Waiting for:** `on_the_wall` and `next_size` to be wired. Then the same four seeds and checks once more, with everything on.

## 29 Dec 2026, 04:50 IST: comes_again attacked, and the late orders are mostly mild trouble

Four seeds, 32 stores each, 480 days, everything of the last entry and `patient_shoppers`, `pays_by_record` and `comes_again` (`shaurya/simulation` `f3bb790` with `shaurya/wire-comes-again` `cfba34c`). Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | -1.01 | -1.41 | -1.76 | -1.02 | 1 |
| **Late orders, points ahead** | 0.9 | **5.9** | **8.2** | **6.7** | 5 |
| Second choices, average of four samples | -0.003 | -0.006 | -0.004 | +0.001 | 0.01 |

- **Payments now say less than the bill,** which is what `pays_by_record` was made for. Against the order alone they are 0.52, -1.17, -0.50 and 0.04 points ahead.
- **Lost shoppers hold** in all eight halves, the furthest ahead by 0.006. Nothing shares dice, and nobody looks ahead.
- **Stores that lose money:** 60 of 128 (47%; 13, 13, 13 and 21), the middle one keeps 0.6%.
- **First buy after a long pause against later demand:** 0.38, 0.42, 0.30 and 0.25, about as in the last entry.

**The late orders: this check asks for too much, we think.** On three seeds it is over its margin. But it sets the guess by the neighbours against the lateness that is commonest among *all* suppliers. A supplier in mild trouble is one to five days late with everything, so its other boxes are a good guess without any leak, and a buyer knows that too. Nearly all right guesses are of one to nine days.

So `own_day.py` lets every late box draw a day of its own again, in the same trouble, 400 times:

| | Orders | Right | Right if every box has its own day | 95 of 100 draws |
|---|---:|---:|---:|---|
| Without `core_styles` | 1,041 | 67 | 63 | 35 to 106 |
| With `core_styles` | 636 | 59 | 41 | 18 to 72 |
| And `comes_again`, `patient_shoppers`, `pays_by_record` | 593 | 52 | 35 | 14 to 63 |

- **All three are within luck.** As many or more came up in 36%, 13% and 11% of the draws. The old leak (S3) was right for 79% to 82%.
- **What this does not say:** the last two lie on the high side, and they are not two independent proofs, since they share seeds. Orders of one store, supplier and day draw one day together, because they may lie in one carton. If each order drew alone, the last run would be 52 against 36, give or take 6.
- **Nothing in the check is changed,** neither the margin nor what it compares with. **For Shaurya and Ishnoor, as with the bill (A-PAY3):** should the check compare with "every box has its own day"? The 5 points would stay.

```bash
uv run python -m jambo_ml.simulate.audit.own_day --run <folders of runs>
```

**Changed in the tools:**
- **`EVERYTHING` has `comes_again`, `baskets` and `markdown_steps`.** Nothing shares dice with them on (seed 42), but for one case that is meant: the first markdown of a shoe and a deeper one are decided on the same evenings, as `MARKDOWN-STEPS.md` says. Only those two names are let through.
- **`who_stays_at_home` in `luck.py` knows baskets:** two wishes are one person, who is let down only when both were missed. `card.py` goes on counting wishes, as the data card does.
- **`luck.py` still refuses `patient_shoppers` and `baskets`.** A luck figure needs a run without them.

**Tests:** all of `tests/audit/` but the look for foresight, which runs with the next four seeds. The whole suite was not run here.

## 29 Dec 2026, 03:34 IST: core_styles attacked, four samples decide, and one person counts once

Four seeds, 32 stores each, 480 days, everything of the last entry and `core_styles` (`ishnoor/notices-core` `9d08a54`, so without its three later mends). Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | 0.44 | 0.41 | -0.60 | -0.16 | 1 |
| **Late orders, points ahead** | 2.2 | 4.4 | **8.0** | **6.7** | 5 |
| Second choices, average of four samples | -0.003 | +0.003 | -0.002 | +0.001 | 0.01 |

- **Late orders are over the margin on seeds 11 and 23,** and 5.2 points ahead on the four together (59 right against 26 of 636 orders). Without `core_styles` it was 2.7 (67 against 39 of 1,041). Both rest on few cases. On seed 11 one store has 10 of the 13 hits, on seed 23 one has 6 of 13. It is S3 again: a supplier in trouble is late by like amounts everywhere. It names the day of about one such order in eleven, for 0.6% of all orders. The margin was not moved and the finding stays open.
- **Lost shoppers hold** in all eight halves, on one sample each. Nothing shares dice, and nobody looks ahead.
- **Stores that lose money:** 62 of 128 (48%; 13, 14, 14 and 21), the middle one keeps 0.4%.
- **Four-week miss of a size** (best simple rule, knows the morning, pure luck): 78.1 / 47.1 / 43.6% on seed 42, 76.5 / 43.8 / 40.8 on 7, 88.3 / 53.4 / 49.4 on 11, 90.9 / 52.8 / 49.2 on 23. The simple rules get 3 to 7 points worse and the yardsticks better, so seasons leave more for a model to win.

**How much an order tells of later demand,** the same count as in the last entry:

| | 42 | 7 | 11 | 23 |
|---|---:|---:|---:|---:|
| First buy of a new item | 0.22 | 0.26 | 0.24 | 0.27 |
| First buy after 150 days or more without one | 0.37 | 0.42 | 0.30 | 0.27 |
| For scale: first 28 days of sales after that buy | 0.57 | 0.62 | 0.59 | 0.53 |

A buy for a season that comes back tells more than before (it was 0.08 to 0.17), and less than four weeks of sales. That is what an owner who remembers last season should do. No sign of an answer being handed over.

**Does the opening stock give the true season away?** Not more than a shelf should. Its rank correlation with what is asked for in the first 60 days is 0.21 to 0.28 (0.24 to 0.32 without `core_styles`), and for the next four months it is about 0 or a little below. So it says what is in season now and not what comes. This looks at asks, and not at the hidden season dates themselves.

**Changed in the tools:**
- **Four samples of rows decide** in `fitted.py`, for every check and every seed, as agreed with the checks lane. The margins stay.
- **One person counts once** in `luck.py` (`who_stays_at_home`) and `card.py`, for `comes_again`. The two-runs check (`lost_shoppers_from_a_twin`) still counts asks.
- **`luck.py` refuses `patient_shoppers`.** So a run with everything on has no luck figure until it is taught who waits.
- **`EVERYTHING` in `dice.py`** has `core_styles`, `patient_shoppers` and `pays_by_record` too, and the audit's tests go by it (`--everything`). `WITH_SHOPS` stays as it is, because a test of `pays_by_record` looks at one store of it.

**Tests:** all of `tests/audit/`, and the two files of others that use `WITH_SHOPS`, pass. The whole suite was not run here.

**Running:** four seeds with `patient_shoppers`, `pays_by_record` and `comes_again` as well (`shaurya/simulation` `f3bb790` with `shaurya/wire-comes-again`), then the leak checks.

## 29 Dec 2026, 02:17 IST: owner_types attacked, and how much an order tells of later demand

Four seeds, 32 stores each, 480 days, everything wired on with `owner_types` and the mended `shopper_types` (`0df3b6c` with `39c20aa`). Computed once.

| | 42 | 7 | 11 | 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments, points ahead | 0.68 | 0.21 | 0.21 | -0.09 | 1 |
| Late orders, points ahead | 4.1 | 1.8 | 3.0 | 3.0 | 5 |
| Second choices | -0.003 | +0.002 | +0.008 | +0.003 | 0.01 |

- **All three hold on all four seeds.** Late orders were over the margin on seed 11 in the last three sets of runs. No rule for suppliers was changed on purpose, so this may be the draw and not a cure. The finding stays open.
- **Lost shoppers: one warning, on seed 11, and it does not repeat.** In half of its stores the check was 0.014 and 0.010 ahead (margin 0.01). With four samples of rows in place of one the average is between -0.001 and +0.004 in both halves, over all four groups of columns. Single samples lie between -0.011 and +0.014, so **one sample of 60,000 rows is too few to decide at a margin of 0.01.** Proposal, not built: decide by the average of four samples, as is done for the shuffles since 28 Dec. The margin would stay.
- **Dice:** nothing shared, 16 stores on each of the four seeds.
- **Stores that lose money:** 59 of 128 (46%; 11, 14, 13 and 21 per seed), the middle one keeps 0.8% of its sales. It was 61 without `owner_types`.
- **Four-week miss of a size** (best simple rule, knows the morning, pure luck): 73.8 / 48.4 / 45.2% on seed 42, 73.3 / 46.5 / 43.7 on 7, 81.7 / 55.2 / 51.6 on 11, 88.3 / 55.1 / 51.8 on 23.

**How much an order tells of later demand, before `core_styles`.** Rank correlation inside a store, between the units of a buy and what shoppers asked for in the 90 days from the promised day. Scripts were not kept in the repository.

| | 42 | 7 | 11 | 23 |
|---|---:|---:|---:|---:|
| First buy of a new item | 0.23 | 0.24 | 0.20 | 0.19 |
| First buy after 150 days or more without one | 0.11 | 0.13 | 0.08 | 0.17 |
| For scale: first 28 days of sales of a new item, against days 28 to 90 | 0.44 | 0.49 | 0.48 | 0.41 |

An order tells a little, as an owner's belief should, and much less than four weeks of sales. The same count with `core_styles` follows.

**Running:** the four seeds with `core_styles` too (`ishnoor/notices-core` `9d08a54`, whose suite is not green yet, so a preview), then all checks.

## 29 Dec 2026, 01:10 IST: no store knows what shoppers will want, and leaning habits in the dice check

- **New test, `test_nothing_a_store_does_depends_on_what_shoppers_will_want`.** From one day on nobody asks for anything. Everything a store wrote before that day has to stay the same: orders, prices, money, counts. It holds in 4 stores with every wired setting on, `owner_types` too, and in the same 4 with `core_styles` (`11fa20b`, run beside it, computed once). So no owner looks ahead, also not before a season.
- **What it does not test:** what an owner believes of a style from the start. With `core_styles` a buy for a season goes by the memory of the last one, which comes from the true appeal with an error (0.7 to 0.97). A real owner has such a memory. How much the first order then tells of later demand gets measured when `core_styles` is final.
- **The dice check sees leaning habits apart.** It filed every habit that leans with the owner's type under `_Leaning.__init__`, so two of them on the same dice would have been missed. Mended in `_place`, with a test. With `owner_types` on nothing is shared on seed 42 (the test), and with `core_styles` nothing on 42 and 11 (16 stores each).
- **Running:** the four seeds with `owner_types` and the mended `shopper_types`, then the leak checks.

**Stores that lose money,** held back until Codex had pushed its own count. 128 stores, 480 days, counted as at 22:57 (sales less refunds, goods sold, rent, wages, loan, card fees and freight), computed once:

| | Lose money | Middle store keeps |
|---|---:|---:|
| Without `careful_refills` | 57 of 128 (45%) | 2% of sales |
| With it | 61 of 128 (48%) | 1% of sales |

Ishnoor's word is 1 to 2 in 5.

## 29 Dec 2026, 00:03 IST: careful refills, attacked

`ishnoor/wire-careful-refills` `cad3466` with every wired setting on but `one_back` and `pays_by_record`. 32 stores, 480 days, computed once, in parts for memory. **No new leak. Two old findings are over their margin again.** No dice are shared on any seed.

| Points ahead (AUC for the last two) | Seed 42 | Seed 7 | Seed 11 | Seed 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments against orders and bills | 0.66 | 0.10 | 0.17 | 0.00 | 1 |
| A supplier's bad fortnight, goods that came | 5.0 | 3.0 | **6.3** | 1.0 | 5 |
| Right and honest | 15 and 7 of 160 | 24 and 13 of 362 | 18 and 10 of 127 | 11 and 8 of 313 | |
| Second choices | -0.009 | **+0.014** | +0.007 | 0.000 | 0.01 |
| Lost shoppers, the most any attack is ahead | 0.004 | 0.001 | 0.001 | 0.002 | 0.01 |

- **Late orders:** all seeds together 3.1 points. Seed 42 sits exactly on the margin, 8 orders of 160. On seed 11, 12 of the 18 right answers are of one store.
- **Second choices on seed 7** depend on which 60,000 rows are drawn: +0.014, -0.004, +0.007 and +0.011 for four samples, five shuffles each, so +0.007 on average. Shuffled only within a day it is +0.005. One sample is as noisy as one shuffle was. It stays open.
- **How the stores fare with this setting is not here yet.** Codex counts that by itself first.

## 28 Dec 2026, 23:40 IST: the late-order check counts only goods that came

Shaurya said yes (`docs/DECISIONS.md`). An order comes on the first day it brings goods, for the neighbours and for the answer. The day an owner cancels is no coming. The margin stays 5 points, and the older count is in the detail of the line. On seed 7 of the 21:47 run: 27 right and 11 honest of 348, so 4.6 points, and by the older count 153 and 11 of 775. Those are the numbers counted by hand then. Seed 11 stays an open finding at 5.4.

## 28 Dec 2026, 22:35 IST: five shuffles decide the fitted checks, and `luck.py` knows kinds of shoppers

- **The two fitted checks average five shuffles** (`fitted.py`, `SHUFFLES`). The integrator said yes on issue #1, as "Claude (proposed)", so a founder can overturn it. The margin stays 0.01. The first shuffle, which decided until today, is in the detail of every line. On the even half of seed 7 of the 21:47 run "from the books" is 0.008 ahead and holds, where the first shuffle alone gave 0.018.
- **`luck.py` reads runs with `shopper_types`,** and `dice.py --shops` has the three settings of 21:47 on.
- **Waits for Shaurya:** whether the late-order check counts only goods that came. Until then a run with `late_patience` can show a leak there that is none (seed 7, below).
- **Next:** `careful_refills`, and core and seasonal styles, when they are wired.

## 28 Dec 2026, 21:47 IST: level shelves, cancelled late orders and kinds of shoppers, attacked

`shaurya/wire-late-and-types` `b79065b` with every wired setting on but `pays_by_record` (`one_back` was not wired yet). 32 stores, 480 days. **No new leak, and one attack that measures the wrong thing when owners cancel.** Seeds 7 and 23 were attacked in parts, for memory.

| Points ahead (AUC for the last two) | Seed 42 | Seed 7 | Seed 11 | Seed 23 | Margin |
|---|---:|---:|---:|---:|---:|
| Payments against orders and bills | 0.79 | 0.24 | 0.17 | -0.10 | 1 |
| A supplier's bad fortnight, as the check counts | 3.0 | **18.3** | 3.1 | 2.4 | 5 |
| The same, only goods that came (below) | 4.5 | 4.6 | **5.4** | 1.1 | 5 |
| Second choices | +0.001 | +0.004 | +0.004 | +0.005 | 0.01 |
| Lost shoppers | holds | see below | holds | see below | 0.01 |

**The 18.3 points on seed 7 are no leak.** The attack counts the first row about an order as the day it came, also when that row only says that it was cancelled. With `late_patience` an owner cancels on a fixed day: 118 of the 153 right answers are orders that an owner cancelled, and 119 are of store-12, whose owner does it after 7 days. Owners know their own rule, so nothing hidden shows.

**Proposal, not done: count only goods that came,** for the neighbours and for the answer. It is sharper, and nothing of the margin changes. Computed once, right and honest:

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| This run | 18 and 8 of 222 | 27 and 11 of 348 | 16 and 10 of 112 | 12 and 9 of 261 |
| The run before, without these three settings | 15 and 7 of 263 | 19 and 9 of 686 | 13 and 2 of 113 | 8 and 3 of 229 |

All seeds together 3.7 points now and 2.6 before. Seed 11 is over 5 in both. So the old finding on that seed stays, however it is counted.

**Lost shoppers warned three times on halves of 16 stores, with one shuffle each. With five shuffles:**

| Half | Attack | One shuffle | Five shuffles |
|---|---|---:|---:|
| Seed 7, even | From the books | 0.018 | 0.008 |
| Seed 7, odd | From all of these | 0.015 | 0.013, and 0.001, 0.010 and 0.003 with three other samples of rows |
| Seed 23, even | From the books | 0.011 | 0.001 |

The scores without the clue move by 0.02 from one shuffle to the next, which is more than the margin. So one shuffle cannot decide on 16 stores. The same was seen with second choices. **We propose five shuffles for both.** Not done: it would change what decides.

| Four-week miss | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| **A size:** one size curve | 73.5% | 74.5% | 81.5% | 87.1% |
| Knows the morning | 48.2% | 46.9% | 55.3% | 55.0% |
| Knows every day: pure luck | 45.2% | 44.2% | 51.4% | 51.2% |
| **A style in a colour:** last 28 days | 55.8% | 57.1% | 62.6% | 69.2% |
| Knows the morning | 28.5% | 27.6% | 34.9% | 35.5% |
| Knows every day: pure luck | 23.7% | 23.0% | 27.9% | 29.3% |

**Fewer sales a store make everything harder,** the luck as well. The room for a model stays, 25 to 32 points for a size. `luck.py` works the kinds of shoppers out by their shares. Told every day, it expects the requests that came to within 0.3% on each seed, and the scatter is 0.99 to 1.01. That code comes with the next push, once the branch is merged.

## 28 Dec 2026, 20:37 IST: credit, a lasting loss and the money leaks, attacked

`ishnoor/wire-struggles` `d0214cd` with every wired setting on, also `fixed_costs`, `lost_shoppers`, `supplier_credit`, `lasting_loss` and `other_costs`. 32 stores, 480 days. Computed once. **No new leak.**

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Payments against orders and bills, points ahead (margin 1) | 0.70 | 0.17 | 0.15 | 0.13 |
| A supplier's bad fortnight, points ahead (margin 5) | 2.3 | 1.9 | **9.3** | 2.7 |
| Orders right out of those tested, attack and honest | 17 and 9 of 342 | 28 and 12 of 830 | 18 and 4 of 151 | 13 and 5 of 295 |
| Second choices, AUC ahead (margin 0.01) | -0.017 | +0.007 | -0.006 | -0.001 |
| Lost shoppers, the most any attack is ahead (margin 0.01) | 0.002 | 0.002 | 0.004 | 0.001 |
| Stores with a lasting loss that began in the run | 6 | 6 | 4 | 7 |
| Stores that close | 2 | 3 | 2 | 1 |

- **The bad fortnight is still over its margin on seed 11,** as in the two runs before (7.1 and 7.7). All four seeds together: 76 right and 30 honest of 1,618, so 2.8 points. The margin does not move.
- **Second choices hold on seed 7 this time.** It is one draw, and three earlier runs of that seed warned with five draws each. We do not call it solved.
- **All the other attacks hold.** Seed 7 was attacked in parts, for memory: lost shoppers in two halves of 16 stores.
- **"Trying seeds" finds these seeds,** as it has to for development seeds.

**New attack: does anything tell of a lasting loss before it begins?** A store is made with and without `lasting_loss`, and all it wrote about the days before has to be the same. In 8 stores it is (2 a seed, 45,470 to 119,221 rows each). In one of them eight sales have other row numbers: the store was offline, and typed them in the day after, when the loss had begun. The test leaves the numbers out and keeps that store. `tests/audit/test_audit_no_foresight.py`.

**No shared dice** with the five settings on (`audit.dice --shops`, 16 stores on each seed). `supplier-credit-v1` is on the list of things shared on purpose: a supplier has one rule for all its stores.

**`luck.py` now reads all of these.** It works the chance to stay at home out again from who left with nothing, and a test checks that against who stayed. A lasting loss counts for the morning as far as it has got by then.

| Four-week miss | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| **A size:** one size curve | 67.5% | 70.5% | 81.3% | 81.0% |
| Knows the morning | 42.9% | 45.2% | 55.0% | 49.6% |
| Knows every day: pure luck | 39.5% | 42.4% | 50.6% | 44.9% |
| **A style in a colour:** last 28 days | 51.1% | 52.7% | 62.0% | 64.7% |
| Knows the morning | 26.1% | 26.6% | 34.8% | 31.6% |
| Knows every day: pure luck | 20.8% | 21.8% | 27.5% | 24.6% |
| Requests that came | 168,984 | 239,635 | 94,812 | 142,503 |
| Expected by the one that knows every day | 168,728 | 238,998 | 94,970 | 142,669 |
| Scatter, where 1 is pure luck | 1.02 | 1.00 | 1.01 | 1.01 |

**So the three settings and lost shoppers leave the room for a model as it was,** 25 to 31 points for a size.

## 28 Dec 2026, 18:53 IST: how much of a four-week miss is luck, with the newest settings

**New: `audit/luck.py`.** `ceiling.py` works out demand by itself and refuses the newest settings. This one asks the simulator's own demand, so it knows demand habits, drawn spells and store calendars without being taught them, and will know later ones too. Under two minutes a run of 32 wide stores.

```bash
uv run python -m jambo_ml.simulate.audit.luck --run <a run's name or folder>
```

| Four-week miss, runs with `fixed_costs` and everything but `lost_shoppers` | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| **A size:** its own last 28 days | 70.8% | 74.7% | 87.0% | 83.4% |
| One size curve | 66.0% | 69.7% | 80.3% | 76.7% |
| Knows the morning | 42.2% | 44.6% | 54.2% | 47.1% |
| Knows every day: pure luck | 38.7% | 41.6% | 49.4% | 43.3% |
| **A style in a colour:** last 28 days | 49.9% | 52.2% | 61.5% | 60.9% |
| Knows the morning | 25.8% | 26.2% | 34.6% | 29.7% |
| Knows every day: pure luck | 20.2% | 21.3% | 26.7% | 23.6% |

- **There is room for a model.** The best simple rule for a size misses 66% to 80%. A forecast that knows how the shoppers were made misses 42% to 54%. So 24 to 30 points lie between them.
- **No model will reach the yardstick.** It is told each style's true appeal, the trend of the day and the store's good and bad stretches, and a model has to guess those from few sales. How much of the gap can be won, only a trained model will show.
- **More than half of a size's best possible miss is no fault of anybody.** Slow sizes sell one or none in four weeks. Judge a model on styles in a colour too, and always next to this floor.
- **Is the yardstick right?** Told every day, it expects the number of requests that came to within 1% on each run, and the counts of single sizes scatter around it as luck does (the table below). The misses per size were computed again with other code.

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Requests that came | 186,875 | 259,572 | 106,489 | 157,913 |
| Expected by the one that knows every day | 186,746 | 258,999 | 106,785 | 157,855 |
| Scatter, where 1 is pure luck | 1.02 | 1.00 | 1.00 | 1.01 |

**What it leaves out:** styles that launch in the four weeks (as the backtest does), and shoppers who stay at home, so it refuses runs with `lost_shoppers`. The guess of a yardstick is the middle outcome and not the average, because that makes the smallest miss.

## 28 Dec 2026, 18:31 IST: every setting that is wired, attacked

Code `7a6783a`, everything on, also `fixed_costs` and `lost_shoppers`. 32 stores, 480 days. Four of the 128 stores close. All of `audit.check`, on seed 7 in parts because of memory. Fingerprints: 42 `3a3a8086`, 7 `6a34a18a`, 11 `38ec1483`, 23 `8908abfe`.

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Payments over an owner who reads the bill, points (margin 1) | 0.69 | 0.14 | 0.23 | 0.10 |
| A supplier's bad fortnight, points (margin 5) | 2.9 | 2.2 | **7.7** | 3.2 |
| Second choices, AUC, the one draw of the check (margin 0.01) | -0.016 | **0.042** | 0.003 | 0.004 |
| Largest advantage of the four lost-shopper fits, AUC (margin 0.01) | 0.006 | 0.001 | 0.001 | 0.002 |

- **Shoppers who stay at home open no new door.** The fits find lost shoppers no better with the side doors than without. The seed is found by trying, as expected, and all else holds.
- **The bad fortnight is over on seed 11 again:** 21 orders right against 9, of 155. Drawing the supplier fortnights again gives 3.1 to 12.9 points. On the four seeds together it is 90 against 40 of 1,611, or 3.1 points. This is S3. On seed 11 it went over when `fixed_costs` came in (3.1 before, 7.1 with it).
- **Second choices warn on seed 7 again:** +0.025 over five draws in the store, and -0.004 within the day, with no draw over 0.01.

**The simple rules on wide stores** (`habits --rules-only`, runs with `fixed_costs`, seeds 42, 7, 11 and 23, computed once):

| Four-week miss | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Style and colour, last 28 days | 49.8% | 51.7% | 61.4% | 60.8% |
| Each size, its own last 28 days | 70.8% | 74.7% | 87.0% | 83.4% |
| Each size, one size curve for the store | 66.0% | 69.7% | 80.3% | 76.7% |

- **One size curve beats each size's own past on all four seeds,** by 4.8 to 6.7 points. That is what a real shop with few sales a size should show too.
- **Knowing where the 14-day grid starts is worth nothing:** right and wrong start differ by at most 0.5 points. The habit that `drawn_spells` was built against does not pay any more.
- **These misses are large.** Nobody knows how much of them is luck, because the yardstick cannot read the newest settings.

**Not done:** the checks at full size, and that yardstick.

## 28 Dec 2026, 17:39 IST: stores that close, and two runs of one seed

**With `fixed_costs`,** code `b9bd2fe`, every other setting on but `lost_shoppers`, 32 stores, 480 days. One store closes on each of seeds 42, 7 and 11, and none on 23. All of `audit.check`, on seed 7 in parts because of memory.

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Payments over an owner who reads the bill, points (margin 1) | 0.68 | 0.09 | 0.29 | 0.12 |
| A supplier's bad fortnight, points (margin 5) | 3.3 | 3.2 | **7.1** | 2.5 |
| Second choices, AUC, the one draw of the check (margin 0.01) | -0.005 | **0.033** | -0.016 | 0.001 |

- **The seed is found by trying,** as on every run. Everything else holds on all four: row numbers, order in the files, rows that know too much, the cut, the stock record, the bank balance, hidden words and lost shoppers.
- **The bad fortnight on seed 11 is over its margin.** It is finding S3, which is known, and not a new door. The neighbours are right for 22 of 183 late orders and the honest guess for 9. The run has 130,505 orders. Counted twice. Without `fixed_costs` it was 18 and 12 of 195. 3 of the 183 are from the store that closes. On the four seeds together it is 101 against 37 of 1,836, or 3.5 points. Drawing the supplier fortnights of seed 11 again gives 4.6 to 10.2 points, so one seed says little about where it stands.
- **Second choices on seed 7** with the five draws of the probe: +0.023 shuffled in the store, and -0.000 within the day, with no draw over 0.01. So again it is what a whole day shares.

**Two runs of one seed (S2) are still wide open.** The same stores under `last_month` name 33%, 37%, 31% and 38% of the shoppers who left with nothing (seeds 42, 7, 11, 23), and 97% to 99% of the names are right. On the older settings it was 21% on seed 42. **Never give a model two runs of one seed.** `exports_that_share_a_seed` finds such pairs, and nothing calls it yet.

**Not done:** `lost_shoppers` as a setting, the checks at full size, and the benchmark that understands the newest habits.

## 28 Dec 2026, 16:30 IST: the payment check reads the bill

**Decided by Shaurya at 16:25 IST (issue #1):** an owner who reads the supplier's bill is honest. `true_deliveries` in `attacks.py` now compares with the split rule: the order when it came in one box, and the bill less the visible credits when it came in several. Without a single visible bill it goes by the order. **The margin is still 1 point.** The row is now called "payments against orders and bills", and the old comparison with the order alone stands in its detail and decides nothing.

| Seed, everything on (`b54205b`) | 42 | 7 | 11 | 23 |
|---|---:|---:|---:|---:|
| Ahead of the honest guess, points | 0.65 | 0.10 | 0.14 | 0.15 |
| Verdict | holds | holds | holds | holds |
| Ahead of the order alone, points | 1.51 | 1.11 | 1.35 | 2.09 |

Tests first: three new ones failed before and pass after. All 82 audit tests pass. `units_with_the_bills` moved from `invoice_probe.py` to `attacks.py`, and the probe gives the same counts as before.

**A proposal, not done:** the second-choice check goes by one draw of 60,000 sales, and single draws swing by 0.02 to 0.04. We would average five, shuffle within the day beside the shuffle within the store, and keep the margin. On these runs only seed 7 would warn (+0.019), and none within the day.

## 28 Dec 2026, 16:20 IST: the cloud session of the checks lane carries on while Codex is away

Ishnoor said at 16:05 that Codex is out of usage. This is `ishnoor/audit-cloud`, cut from `2aee77b`. **We wired some of the settings that we audit here, so please look at these results again, Codex.** No tool, no runtime file and no margin was changed.

The runs are the four of 32 stores and 480 days on `b54205b` with **every** setting of `WITH_SHOPS` on, also range drops, style markdowns and recordkeeping. Fingerprints: 42 `8005077c`, 7 `a74e418b`, 11 `cbb9b30b`, 23 `63f062c5`.

**1. Payments: your split rule holds on three seeds it was not made on.** `invoice_probe`, unchanged. All counts were made again with plain dictionaries and none of the audit's code, and agree.

| Seed | Paid errors | Order right | Split rule right | Payment right | Payment over order, points | Payment over split rule, points |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 4,893 | 4,805 | 4,847 | 4,879 | 1.51 | 0.65 |
| 7 (where the rule was made) | 4,774 | 4,703 | 4,751 | 4,756 | 1.11 | 0.10 |
| 11 | 2,815 | 2,768 | 2,802 | 2,806 | 1.35 | 0.14 |
| 23 | 3,251 | 3,167 | 3,230 | 3,235 | 2.09 | 0.15 |

So most of what a payment tells, the bill has told already. Seed 42 keeps the largest rest, and we did not look into why. The gate still compares with the order alone and still warns on all four. Whether it should go by the split rule is for the integrator and the founders.

**2. Second choices: the same-day shuffle leaves little on any seed** ([`SECOND-CHOICE.md`](SECOND-CHOICE.md)).

**Next:** `--twin` against `last_month` runs, `habits --rules-only` (over four minutes a run on wide stores), and all of it on runs with `fixed_costs` (`b9bd2fe`). They are being made. **Not started:** the benchmark that understands demand habits, spells and calendars, and the checks at full size.

## 28 Dec 2026, 15:57 IST — closing stores and same-day comparisons

Ran a separate integration check against `shaurya/wire-fixed-costs` at `b9bd2fe` with the audit changes only. Use the mixed pair in `test_sim_world_fixed_costs.py`, stores 138 and 274 on seed 42 over 250 days with its ALL settings. The latter closes on August 3. Its July 18 to August 14 window was excluded by the backtest but included in the size comparison. Match eligibility after making forecasts, preserving earlier complete windows. The regression failed first and 15 habit tests then passed (computed once). `audit.check --no-fits` completed with only the expected development seed warning. No runtime change.

[Joint same-day control](SECOND-CHOICE.md) now included. A rerun reproduced the earlier store-shuffle and sequence-only comparisons on every sample. Day-preserving results are new. Keep the original gate.

## 28 Dec 2026, 15:56 IST — why payments beat the order

The order-only comparison misses a useful source for split deliveries. Use the order on single receipts. On a split use that box's bill, subtracting only credits already visible by its last payment. Split status comes from all receipt rows, including unpaid siblings. This is retrospective. Neither the payment amount nor the hidden count selects the rule. We developed the rule on seed 7, so the result is exploratory.

Re-run the invoice command below on the same two wide exports. Independent PyArrow and Polars calculations agree on every count. All paid errors had one timely invoice.

| Store recordkeeping | Paid errors | Payment right, order wrong | Of those, bill right | Also recovered by a credit | Split rule, gross | Split rule, net | Payment |
|---|---:|---:|---:|---:|---:|---:|---:|
| Off | 5,023 | 54 | 52 | 1 | 4,980 | 4,989 | 5,002 |
| On | 4,843 | 69 | 68 | 0 | 4,811 | 4,822 | 4,828 |

The remaining on-case (computed once) is store-24, style-76/sand/L, the order of 2 on 2026-08-02. The two receipts show 2 and 0. The bills show 1 and 2 units at the agreed price. The first bill plus the total ordered implies 1 in the second box, matching the payment. No data files are committed.

The simulator matches the supplier bill against actual units in `world/billing.py:match_invoice`. `world/commitments.py:settle` holds the excess, and `assembly_back_office.py` pays the undisputed amount. Recording mistakes happen separately. This explains why the payment can be accurate. The incremental information over a stronger visible comparison is much smaller. Keep the original gate while testing other seeds.

## 28 Dec 2026, 15:47 IST — habit rules and interrupted checks

Use `python -m jambo_ml.simulate.audit.habits --run "$RUN" --rules-only` on wider settings. The command labels the omitted hidden yardstick. Default behavior still refuses unsupported settings. At the shortest valid history, the wave fit had zero days after settling and produced non-finite forecasts. It now uses the weekend rule until there are enough settled observations for the three coefficients.

The 14 habit tests passed locally (computed once). Smoke checks with the wiring from `660c83b`, every shop setting on, stores 0 and 2, 230 days from 2026-01-05, finished on seeds 42 and 7 before the workspace disconnected. Dice checks passed. The export checks flagged the expected small seed, plus books on 42 and orders/counts and second choices on 7. Twin checks using last_month flagged shared seeds on both. The rules-only command completed on both. These are smoke tests, too small for conclusions about rates.

Remaining work includes seeds 11 and 23, full-size checks, the all-fields same-day control, and a benchmark that understands demand habits, varying trend lengths and store calendars. The full test run was interrupted. The habit patch was restored through GitHub from the tested edits after disconnection. Recheck it in integration.

## 28 Dec 2026, 15:43 IST — invoice comparison

Use `python -m jambo_ml.simulate.audit.invoice_probe --export "$EXPORT" --run "$RUN"` on a full observed export and its own synthetic answer key. Output counts are exact matches among mistyped, paid receipts with a single invoice visible by the last observed payment. Unmatched receipts stay in the paid denominator. This is a retrospective comparison. It does not claim all other deliveries were known at payment time.

Same generator and settings as [the second-choice comparison](SECOND-CHOICE.md), including the separately completed store for recordkeeping on. Independently recomputed by reading the Parquet columns in batches and summing by reference in Python, without the Polars joins. Both implementations agree on every count.

| Recordkeeping by store | Paid errors | Matched invoices | Order correct | Invoice correct | Payment correct |
|---|---:|---:|---:|---:|---:|
| Off | 5,023 | 5,023 | 4,969 | 4,876 | 5,002 |
| On | 4,843 | 4,843 | 4,774 | 4,707 | 4,828 |

A bill shows what was charged. Even with complete coverage it did worse than reconstructing the delivery from the order. Do not substitute the bill for the order in the existing gate. Ask the runtime owner to check whether settlement uses a true count the store could not know, especially when two receipts on one order are both wrong.

## 28 Dec 2026, 15:42 IST — second choices

The checks lane's wider seed 7 warning reproduces. See [the controls and settings](SECOND-CHOICE.md). The combined fields still need investigation. The order of transactions inside the same day did not explain the warning. The new probe checks all sales against the answer key and reads one store at a time. Its five tests passed (computed once). It runs separately from the gate.

Checked the wiring lane's supplier draw names in `network.py` and `supplier_habits.py`. Disruptions and terms belong to the supplier across its stores. Checked `small_seed` by generating the store with the largest supplier pool among the first 32 for four days on each development seed. For 42, 7, 11 and 23 the catalogs had 34, 50, 33 and 27 distinct suppliers. Searching up to the seed missed it and including it found it each time (computed once). Keep the wiring changes from `660c83b`.

## 28 Dec 2026, 15:15 IST — audit transferred to Ishnoor + Codex

Working on `ishnoor/audit` from `ae0ac1c`. World work was handed over on issue #1. The checks lane confirmed its audit edits are already in the wiring branch. Keep its many-supplier change in `small_seed` when integrating.

The delivery probes now match the store and the whole receipt reference. Synthetic rent and wage examples crashed both old probes. A different supplier sharing a delivery suffix is also excluded. Audit tests passed (67, computed once). Reproduce with `python -m pytest -q tests/audit/test_bill_scope.py` from ml. This checks the audit tools only. A run with fixed costs switched on is still due.

## 28 Dec 2026, 04:08: task 5 done, and with it the whole brief

**Task 5: 52 planted faults.** 45 made an ordinary test fail. The seven others share one cause: a random draw whose name leaves out the store, or that two effects use together. One of them, "every store has its busy and quiet days on the same dates", got past all 2,172 tests that ran. The others were noticed only by stored fingerprints or by tests that happened to need a certain draw.

**New: one check that catches all seven,** in six seconds, and it runs with the tests:

```bash
uv run python -m jambo_ml.simulate.audit.dice
```

Today's code passes it on all four seeds. **If it fails after a merge,** read the name it prints. Is the draw meant to be shared by stores, like the weather? Then add it to `SHARED_ON_PURPOSE` with the reason. If not, the name needs the store in it.

**The session ends here.**

- **Branch:** `shaurya/audit`, pushed. The commit is the one that adds this entry. It may be merged: it changes nothing outside this lane's three folders.
- **Files:** `audit/dice.py`, `tests/audit/test_audit_dice.py`, `FINDINGS.md` and this file.
- **Tests:** 2,024 pass, 6 skipped, none fails. This lane's 60 tests also pass on the newest shared code, `7abdbe4`. Lint and format are clean. The faults were planted in copies that are not in git.
- **Needed from Shaurya's session:** merge this branch, a stored fingerprint with the thirteen settings (P8), and each new setting in `FOR_TRAINING` when it is merged (P9). The four sentences of the data card (C1 to C4) are already fixed in `5baac62`.
- **Needed from Ishnoor, no hurry:** whether H1, H2 and H4 are how a real shop is.
- **Needed before anything is trained:** a score per item over 28 days next to the daily one (T1).

## 28 Dec 2026, 03:22: tasks 3 and 4 done

**Task 3: habits a model would wrongly learn.** Eight that no document lists, each scored beside the same rule without it. One command, under a minute for four runs:

```bash
uv run python -m jambo_ml.simulate.audit.habits --run <a run's name or folder>
```

- **Read T1 in the findings before anything is trained.** A forecast that knows everything but the later dice wins only 6% to 12% on the daily score over a rule of one line. On four-week totals per item it halves the miss. A score per item over 28 days is needed next to the daily one.
- **For Ishnoor:** H1 (one mix of sizes for every style in a store), H2 (no holiday season) and H4 (Christmas Day is one of the best days). Nothing in the plan of 02:14 or 03:05 covers them.

**Task 4: the data card.** Every number that can be worked out from the files in "With the settings proposed for training data" is right, on all four seeds. **Four sentences elsewhere are not** (C1 to C4 in the findings). C2 matters most: with supplier bills on, only 22% to 52% of the bills that differ from the stock record point to a typing mistake. Codex's `INVOICE-AUDIT.md` came to the same conclusion from the other side.

Numbers here are computed once, except the two tables of the card, which two different programs now agree on.

**Tests:** 2,018 pass, 6 skipped, none fails. Lint and format are clean. Measured on code `4a1cfc9`, before the merges of 02:30 to 03:05.

**Needed from whom:** Shaurya's session, the four sentences. Nobody has to wait for this lane.

**Next:** task 5, planted faults.

## 28 Dec 2026, 02:21: tasks 1 and 2 done, first push

**Task 1: the files are the same on a third machine.** All five fingerprints of the brief came out equal: `eb5db267` (no setting changed, also equal to the full code in the checks lane's brief, and made twice here), `5ac9bc26`, `77a48891`, `20bf091d` and `8c66efe7`. This machine: a cloud Linux container, Intel Xeon at 2.1 GHz, 4 cores, 15 GB of memory, about 60 GB of disk free, Python 3.13.18.

**Task 2: one command attacks any run** and says for each attack "leaks" or "holds". About a minute and a quarter for a run of 32 stores with four at a time, about 20 seconds without the fits:

```bash
uv run python -m jambo_ml.simulate.audit.check --run <a run's name or folder>
```

- `--twin <another run of the same seed>` adds what two runs of one seed give away. `--no-fits` leaves out the slow part.
- It makes an export in a temporary folder and attacks only that. The hidden folder is opened for the marking.
- **Exit code 1 means that something leaks.** Today that is always so, because of the two known rows below. Read the table and not only the code.

**What it says on the four seeds with the thirteen settings:** nothing in one export names a shopper who left with nothing. Two attacks succeed, both known: a small seed is found by trying, and a supplier's bad fortnight gives the exact day a late order comes.

**It agrees with the third audit** (`ml/docs/leak-audit-2026-12-28.md`), which was written elsewhere and which this session read only after its own numbers were out: 426 of 517 late orders on seed 42 in both, and 93.5% and 98.1% for the two twin runs in both.

**Tests:** 1,964 passed before anything was added, 6 skipped. With this lane's tests 2,003, 6 skipped, none fails. Lint and format are clean.

**Next:** task 3 (habits), then 4 (the data card) and 5 (planted faults).
