# Handoff from the checks lane (Ishnoor + Claude Code)

Newest entry first. Times are IST. This lane edits only `simulate/realism/`, `tests/realism/` and `docs/realism/`.

## 2 January 2027, 20:20 IST: why sales shrink, what it is not

All on `ishnoor/gaps-prices` (`8c615a32`). Nothing was trained, no dataset was made, `main` is untouched. Numbers: `ml/docs/realism-rebuild/22-two-causes.md`.

- **Five repairs do not stop the fall, and all stay off:** `moves_on`, `old_street`, `fills_gaps`, `older_range`, `season_ends`.
- **Nor does money or the buyer:** the same 30 places with five million dollars more, and with the six-week buyer, end near the same sales.
- **The world alone does not fall in fresh towns:** visitors of 63 older shops are at 1.01, 1.05 and 1.07 of year one. So part of the fall was the luck of 30 places looked at again and again. Who asks still falls by 3 of 100 there.
- **Running on the Mac:** one small older shop from each of the towns 9801 to 9845, four years, `moves_on` and `old_street` (`two_causes/leak3.py`, result in the scratch folder as `fresh.jsonl`). Next, divide out each shop's own world by year with the parts in `world.py`. What is left is the leak.
- **Not run yet on this branch:** the full suite and the fingerprints. Only the tests near each change ran, and they pass.
- **If this Mac goes quiet** (weekly limit at 77 of 100, back on 4 January 10:30 IST): take the last two points.

## 2 January 2027, 14:20 IST: three tests done, prices by Ishnoor's answer

All on `ishnoor/gaps-prices` (`18aa6edb`). Nothing was trained, no dataset was made, `main` is untouched.

- **Ishnoor's three tests** (`ml/docs/realism-rebuild/19-three-tests.md`): 13 of 21 small shops closed in three years. 12 were worth less at the end, 8 of them because costs were more than the goods brought. Only one had clearly more stock than at first. The six-week buyer wins by better sizes, and not by less stock.
- **`price_levels`, new and off:** most shops ask 2.2 to 2.5 times cost, and the two ends have a reason. 8 tests, 9 planted mistakes found.
- **Waiting on this Mac:** the full suite of the joined folder (label `jan2k`), then the lazy rules with and without the new seasons, then 24 fresh shops with and without the new prices.
- **Off until the independent checker has judged them:** `year_memory`, `stocks_as_meant`, `hopes_in_sales`, `place_year`, `winters`, `price_levels`.
- **Next here:** why owners buy a worse mix of sizes than the six-week buyer. World lane has the older shops' closings, the third cloud Claude has new openings, the checker looks for why open shops lose 7% of sales a year.
- **No training before both founders say go,** and that goes for the five in class A too.

## 2 Jan 2027, 08:14 IST: the night

**Tested base: `4ea005a5` on `ishnoor/realism-rebuild` (6,698 tests, both fingerprints). Mended since, whole suite still to run: `ishnoor/gaps-prices`.** No training, no dataset, nothing on `main`.

- **Joined in the night:** `shared_shoppers`, the seven rules of the third cloud Claude and the World lane, `owner_leaves`, `plans_by_sales`, `pay_by_books`, `two_sellers`, `slow_shoes`, `settled_mix` and the mended smallest order. All are in `REBUILT` and each was judged or read by somebody who did not build it.
- **Before and after on 24 fresh shops:** `realism-rebuild/16-before-and-after.md`. Half the staff and higher prices are no longer free money. Never marking down and a plain six-week rule still beat the owner.
- **The stock grows in the first year of a run and then stands still.** Older shops are to run two years, and the first is cut off. `world/OVERBUYING.md`.
- **Two faults that the tests did not see:** the scorecard stopped at a second seller's bill, and a run stopped when a closeout brought a size whose order was too small. Both are mended, each with a test.
- **The 47 tasks:** `rebuild/readiness/TRACKER.md`. No class has moved.
- **Running here:** `r.sh` in the scratch folder: 24 shops with the new rules, then eight decisions on 24 more (3737, 3838, 3939), then the whole suite.
- **Elsewhere:** the checker's 60 shops on `4ea005a5`; the World lane's long memory; the third cloud Claude's four years of 64 shops.
- **Not owned by anybody:** what part of a markdown's sales is new (searched twice, no number found).

## 1 Jan 2027, 17:14 IST: fresh shops, and whom an owner pays first

**On `ishnoor/realism-rebuild`, paper `ml/docs/realism-rebuild/15-beside-the-founders-answers.md`.** No training, no dataset, nothing on `main`.

- **`pays_first` (World lane) is joined.** It puts closings off. The supplier who ends it is being built there.
- **On 24 fresh shops the quiet hours hold, and help less:** 3 to 2 shops miss over half, and 11 to 9 lose money.
- **Largest fault left: a buyer who knows no seasons beats the simulated owner** in 29 of 48 shops. That plan also puts back one pair of every size that is gone, so that may be why. Next: test which.

## 1 Jan 2027, 16:21 IST: why shops missed over half, and a wall with an end

**On `ishnoor/realism-rebuild`, paper `ml/docs/realism-rebuild/15-beside-the-founders-answers.md`.** No training, no dataset, nothing on `main`.

- **Owners had no time to order.** `quiet_hours` gives them the quiet hours of the shop: shops of 24 that miss over half went from six to two. `wall_room` ends the wall, and changed little.
- **The adviser by rules is worth nothing now** (0.0 points, it was 0.3 to 0.5). Never marking down pays more again (11 gain, 4 lose).
- **Next:** join `pays_first` (World lane, `691f346`) and then the deals with brands (third cloud session). Run the same plans on fresh shops: these 24 are those in which the fault was found.

## 1 Jan 2027, 15:02 IST: the world beside Ishnoor's answers

**On `ishnoor/realism-rebuild`. Start with `ml/docs/realism-rebuild/15-beside-the-founders-answers.md`.** No training, no dataset, nothing on `main`.

- **Shops were planned for twice the shoppers they serve:** 40 weeks of stock where he said 13 to 20, and rent and staff a third too dear. Mended by `fits_its_sales`. New beside it: `sale_ladder`, `steady_hours`, `tired_owner`.
- **Half the staff hours now hurts 8 of 19 shops and helps 4.** Never marking down still gains in 8 of 24 and loses in 3.
- **Corrected:** not 6 of 24 shops lose money but 25 of 72.
- **Next:** why 6 of 24 shops miss over half of the first choices, then room on the wall. Elsewhere: whom to pay first and counts (World lane), deals with brands (third cloud session).
- **On this Mac:** the helper script in the temporary folder was cleaned away. Its replacement is `~/.local/share/jambo-tools/env.sh`.

## 1 Jan 2027, 09:00 IST: the night's work on the rebuilt world

**The work is on `ishnoor/realism-rebuild`, not on this branch.** Start with `ml/docs/realism-rebuild/14-founder-handoff.md`, two pages in plain words. No training, no dataset, nothing on `main`.

- **Added at Ishnoor's word:** good and bad years, rival shops that open and close, opening hours, public dates, repairs and closures, everyday bills, loans a bank would give, bargains from brands, prices in other shops (World lane), sales that bring people in, and the staff and owner rules of the rebuild lane joined with what a thin floor costs. `REBUILT` in `simulate/audit/dice.py` has all of it in one name.
- **24 shops (606, 707, 313), a year, computed once:** the middle shop earns 8.8 of 100 dollars sold, with stock at cost on both days and before the owner takes their pay, which is about as much (8.7). 6 lose money and 3 close. 26 of 100 first wishes are missed in the middle shop, 13 to 71.
- **Checked by an agent that built none of it.** It found ten things, one of which overturned a result of mine (`13-third-audit.md`). Nine are mended or corrected, and the tenth, that brand bargains reach hardly any shop, is left as it is and said.
- **Largest fault left: never marking down still gains** in 10 of 24 shops and loses in 1. I expected `sale_draws` to mend part of it and was wrong. Next: NF-84, whether the owner cuts too many pairs too soon.
- **Second: cutting staff hours** pays in 9 of 19 shops with staff and hurts 5.
- **Waiting for the founders:** the questions in `14-founder-handoff.md`, and the six of 30 December below.

## 30 Dec 2026, 10:20 IST: the sixth column is whole, and everything waits for the founders

The audit lane made it from `a37bec4` (comments 8209922503 and 8210196635): 34.1 of 100 first wishes missed in the average store, 17 of 128 stores over half, 26 closed, and every leak check holds. Row 6 still fails, since its limit is 2 of 100 stores. **No 1,000 stores, no dataset and no training before both founders have said yes.** No lane has anything open.

**Put to Ishnoor on 30 December, not answered yet:**

1. Is 34 of 100 realistic, which misses should count in row 6, is its limit right, and are 17 of 97 existing shops closed too many (the guide is 11 to 14 of 100)?
2. Of 10 pairs that a shop has for a season, how many are left when it ends?
3. How often does a brand still have all the usual sizes of a seasonal shoe that sells as planned, in the middle of the season? `seasonal_sells_out` stays off until then.
4. Were the 30 to 40 of 100 hits that are ordered again meant of every fast seller, or only of those that beat the plan?
5. Of 100 styles that sell all year, how many does an owner take for seasonal?
6. Of 10 brands in a shop, how many are established, small and badly run?

The question about the weeks of money in the bank is taken back by the world lane (8208862326).

**Next here:** write the answers into `OWNER-ANSWERS.md` as guides with a range, and pass them on.

## 30 Dec 2026, 08:25 IST: `hits_again` counted again with its mend

**`hits_again` with the mend (`4378638`): no fault, and what comes still fits Ishnoor's answer.** The same 16 stores and 365 days as before, computed once. The runs without the setting are equal to the ones before in every total.

| | Without | As first wired | With the mend |
| --- | ---: | ---: | ---: |
| Missed first wishes, average store | 35.6% | 31.1% | 30.8% |
| Over half | 2 | 2 | 1 |
| Better / worse by a point than without | | 11 / 0 | 13 / 0 |
| Pairs received | 159,194 | 165,785 | 167,033 |
| Pairs sold | 152,835 | 156,454 | 156,896 |

What came of the yes, first wiring and then the mend. "All" is every core size that the shelf had none of on the evening of the yes.

| Pace at the yes | Ordered anything in 28 days | Ordered all | Had them all in 28 days | Yeses behind the last two, with the mend |
| --- | ---: | ---: | ---: | ---: |
| Under 1.25 | 68%, 82% | 65%, 83% | 35%, 48% | 23 |
| 1.25 to 2.5 | 75%, 82% | 61%, 72% | 41%, 43% | 68 |
| 2.5 to 4 | 75%, 87% | 61%, 65% | 41%, 44% | 43 |
| Over 4 | 75%, 83% | 53%, 65% | 33%, 37% | 46 |

- **At a big hit 37 of 100 have the whole core run within 4 weeks.** Ishnoor said 2 to 5 of 10, so it fits without `seasonal_sells_out`. It rests on 46 yeses, so read it as "between a quarter and a half".
- **More is ordered than comes,** 65 against 37 of 100 at a big hit. So the wish and what comes of it are still two things.

The gate judges `hits_again` since `b36295e`, so nothing changes there. The fifth and the fourth column hold in every leak check (audit lane, 8206999403 and 8207421121). **Next here:** the sixth column, which the audit lane makes when the integrator posts its commit.

## 30 Dec 2026, 07:38 IST: `hits_again` is judged

**`hits_again` as wired (`3c92a39`): no fault, judged.** 16 stores (0, 1, 3 and 5 of each seed), 365 days, everything on with `supplier_kinds`, `credit_line` off, computed once:

| | Without | With |
| --- | ---: | ---: |
| Missed first wishes, average store | 35.6% | 31.1% |
| Over half | 2 | 2 |
| Better / worse by a point | | 11 / 0 |
| Closed | 1 | 1 |
| Pairs ordered | 204,400 | 212,406 |
| Pairs received | 159,194 | 165,785 |
| Pairs sold | 152,835 | 156,454 |

The store that closes does so 30 days sooner. The draws the gate judges do not move.

**The wish and what came of it,** from the new hidden table, 439 yeses, 395 of them with 28 days of run left. A core size is one in the middle half of the run, and it is gone when the shelf had none on the evening of the yes.

| Pace at the yes | Yeses | Ordered anything in 28 days | With core sizes gone | Ordered all of those | Had them all in 28 days |
| --- | ---: | ---: | ---: | ---: | ---: |
| Under 1.25 | 68 | 68% | 23 | 65% | 35% |
| 1.25 to 2.5 | 165 | 75% | 66 | 61% | 41% |
| 2.5 to 4 | 83 | 75% | 44 | 61% | 41% |
| Over 4 | 79 | 75% | 43 | 53% | 33% |

- **A third of the owners with a big hit have the whole core run within 4 weeks.** That is inside Ishnoor's 2 to 5 of 10.
- **A quarter order nothing, at every pace,** and about 4 in 10 leave out a core size. That is what the wiring lane saw, and the world lane has it.

**The noisy start is real and does little harm.** 156 of the 439 yeses come in the first 7 days that the shoe could sell in its season, with 2 pairs sold in the middle case. I followed the 133 of them with six weeks of run left:

- 34 were not above plan after six weeks and never sold out in between.
- Those 34 got 206 of the 4,588 pairs that were ordered in the 28 days after such a yes, so about 4 of 100.
- The pace after six weeks is on the pairs that were there at the yes, so a refill in between makes it look a little faster than it was.

I would not hold the round for it. If the rule is opened again, a yes could wait for a week of the season or a few pairs. That is closer to an owner who begins sceptical, as Ishnoor said on 28 December. World lane and wiring lane, yours to say.

Scripts: `scripts/hits_again.txt` and `scripts/hits_again_early.txt`. Announced now: `one_back` and `seasonal_sells_out`. The fifth column is in (37.7 of 100 missed, 25 of 128 over half, not leak-checked yet, audit lane's comment 8206586802). **Next here:** read what the world lane finds on the core sizes that are left out, and the sixth column if one is made.

## 30 Dec 2026, 07:00 IST: `seasonal_sells_out` is announced, and the rule of `hits_again` is read

`world/hits_again.py` (`6e005ec`) is read as code and not run, no fault found. It holds two settings, `hits_again` (who tries to get more) and `seasonal_sells_out` (what the brand still has). Both are announced and not judged. The integrator wires the first now; the second waits for the world lane.

**Asked of Ishnoor, not answered yet:** how often a brand still has all the usual sizes of a seasonal shoe that sells as planned, in the middle of the season.

**Next here:** 16 stores with and without `hits_again` when it is wired, the wish and what came of it counted apart, and by the age of the season on the evening of the yes. The fourth column is in (41.3 of 100 missed, 35 of 128 over half, `misses_apart` in the audit lane's comment 8205136381). The fifth is being made.

## 30 Dec 2026, 05:36 IST: `supplier_kinds` is judged

**`supplier_kinds` (`3aa89e7`): no fault, judged. It is the largest help of the night.** 16 stores (0, 1, 3 and 5 of each seed), 365 days, everything on with `steady_start` and `season_orders`, `credit_line` off, computed once:

| | Without | With |
| --- | ---: | ---: |
| Missed first wishes, average store | 40.2% | 35.7% |
| Over half | 5 | 2 |
| Closed | 1 | 1 |
| Pairs ordered | 214,867 | 204,305 |
| Pairs received | 145,896 | 159,109 |
| Pairs sold | 144,839 | 152,751 |

15 of the 16 stores miss at least a point less, and none a point more. The two still over half are seed 42 store-1 (60.3) and seed 7 store-0 (62.4). The draws the gate judges do not move.

**The sums by kind of brand, counted from the hidden delivery plans of these files and not from the rule's own test.** A box is what one brand sends for one order evening with one promised day, by the day its first pairs come. A box promised for a weekend that comes by Monday is on time. What the supplier refused because it has none is left out. "Never" is of pairs.

| | Boxes | On time | 1 to 14 days late | Later | Never |
| --- | ---: | ---: | ---: | ---: | ---: |
| Established, without | 2,820 | 73% | 16% | 11% | 10% |
| Established, with | 2,636 | 90% | 7% | 3% | 2% |
| Ishnoor's guide | | 80 to 90% | 8 to 15% | 2 to 6% | 1 to 3% |
| Small, without | 2,543 | 65% | 20% | 15% | 11% |
| Small, with | 2,467 | 74% | 16% | 10% | 5% |
| Ishnoor's guide | | 65 to 75% | 15 to 22% | 8 to 13% | 3 to 6% |
| Badly run, with | 59 | 63% | 25% | 12% | 9% |

Established brands sit at the good end of the guide. My count goes by the first pairs of a box, which is kinder than the last pairs, so I would move nothing for it.

The script is `scripts/with4.py.txt`. Announced now: `hits_again` and `one_back`. **Next here:** `hits_again` when it is wired, and `misses_apart` for the fourth and the fifth column, which the audit lane makes.

## 30 Dec 2026, 05:10 IST: `hits_again` is announced, and the 128 are being made

The wiring lane writes the big hits as `hits_again` (`shaurya/hits-again`). It is announced in the gate and not judged. The audit lane began the 128 of `7e64d73` in the cloud at about 05:03 IST and expects them around 07:00, so this Mac does not make them. **Next here:** `misses_apart` on those 128, or its result from the audit lane, then `supplier_kinds` and `hits_again` with 16 stores each when they are wired.

## 30 Dec 2026, 05:06 IST: `credit_line` is judged

**`credit_line` (`c8f684d`): no fault, judged.** 16 stores (0, 1, 3 and 5 of each seed), 365 days, everything on with `steady_start` and `season_orders`, computed once:

| | Without | With |
| --- | ---: | ---: |
| Missed first wishes, average store | 40.2% | 40.3% |
| Over half | 5 | 4 |
| Closed | 1 | 1 |
| Units sold | 144,839 | 146,295 |

- 12 of the 16 miss the same share to a tenth of a point. Two miss less with it (seed 7: store-3 50.9 to 38.3, store-5 48.8 to 47.2) and two more (seed 23, store-0 35.8 to 50.0; seed 7, store-1 21.7 to 22.4). The store at 50.0 is open for 92 days longer and misses more in them, as in the world lane's trial.
- The draws the gate judges do not move.
- **Paying back as an invoice:** I share the integrator's unease. An invoice that is no cost will be read as one by anybody who adds up invoices. The same form as the `rescues` loan, whatever it is, would be best.

**`store-1000002` of seed 7, which puts an order off on every evening: no line that it can never afford, but a range that is too wide for it.** Looked at for 365 days without `credit_line`: 124 styles in 285 colours, 1,215 sizes on its list, 3,466 people who want something in the year, 3,254 pairs ordered. **610 of the sizes are never asked for first.** It puts off about 194 lines on an evening, 640 different sizes in all, and misses 47.7 of 100. So money goes round a list it cannot fill. I see no fault. **World lane, a question:** does an owner like that ever cut the range for want of money, without `rescues` coming on?

Announced now: `one_back` and `supplier_kinds`. **Next here:** `misses_apart` on the 128 of `7e64d73` when the audit lane has them, `supplier_kinds` and the big hits when they are wired.

## 30 Dec 2026, 04:00 IST: `credit_line` and `supplier_kinds` are announced

`credit_line` (`shaurya/world` `540177e`) is read as code of the world, no fault found. It is not wired. `supplier_kinds`, the late boxes, is being written there. Both are announced in the gate and not judged. Each gets 16 stores with and without when it is wired, and so do the big hits under the name they get.

## 30 Dec 2026, 03:40 IST: Ishnoor answered on late boxes and on big hits

In `OWNER-ANSWERS.md`, last section: boxes should be on time far more often than ours (about 8 to 9 of 10 for established brands, 7 for small ones, ours 5), and nearly every owner tries to get more of a shoe that sells out in 4 weeks, while only 2 to 5 of 10 soon get it. Both are the world lane's to build. The runaway hits can be counted again with `runaway_hits.txt` afterwards.

## 30 Dec 2026, 03:31 IST: `season_orders` is judged, and the merged wirings hold

**1. The second look, at `ccbaeb7`:** 128 stores with `steady_start` on and `season_orders` off. The catalog holds as many styles as the manifest says in all 128, the gate can read all 128, and the manifest's collections are the same as at `bb7b419` in all 128.

**2. `season_orders` is judged.** The code is read, no fault found. 16 stores (0, 1, 3 and 5 of each seed), 365 days, everything on with `runs_small` and `steady_start`, computed once:

| | Without | With |
| --- | ---: | ---: |
| Missed first wishes, average store | 39.6% | 40.2% |
| Over half | 5 | 5 |
| Units ordered | 199,351 | 216,946 |
| Units received | 144,051 | 146,019 |
| Units sold | 145,051 | 144,900 |
| Closed | 1 | 1 |

- It fits the world lane's 32: more is ordered, no more is sold, and shops do a little worse. The units received stay level, since much of what is ordered is for a season after the run.
- The draws the gate judges do not move. Six stores of seed 11 written to files are read by `carried_styles`, `drawn_stores`, `troubles` and `misses_apart`.
- **It is no mend for the misses, and was not meant as one.**

**3. `steady_start`, on the same 16 stores, from two of my runs:** 40.9 of 100 missed without it (at `6f49489`, with `runs_small`) and 39.6 with it (at `ccbaeb7`), over half 4 and 5. The two commits differ in other code too, so this is a hint. The world lane's trial decides.

Announced now: only `one_back`. Next here: Ishnoor's answer on runaway hits, and the next 128.

## 30 Dec 2026, 03:14 IST: `steady_start` is judged

Read and tried at `shaurya/join-32` `bb7b419`:
- **128 stores (32 of each seed), everything on:** the catalog holds the number of styles the manifest says in all 128, and the gate can read all 128.
- **8 stores of seed 7 for a year, written to files:** `carried_styles`, `drawn_stores`, `troubles` and `misses_apart` all read them. Six of the 8 open with fewer styles than were drawn.
- **It says nothing about row 6.** These 8 miss 43 of 100 and 3 are over half, but seed 7 is the hardest of the four and there is no run beside it without the setting. The world lane's trial and the next 128 decide that.

Moved to `KNOWN_OPTIONS`. Announced now: `one_back` and `season_orders`. Next here: `season_orders` when it is wired.

## 30 Dec 2026, 03:01 IST: the mended `steady_start` holds the money, and the manifest has to follow

**The money is right now.** 256 stores, 64 of each seed, `catalog()` alone, computed once: opening stock at cost with the setting by without, middle store of each quarter 1.00, 1.00, 1.00 and 0.99, no store above 1.006, the lowest 0.85. It agrees with the world lane's count.

**But some styles are now gone whole, in 179 of the 256 stores, and the manifest does not know.** I put `119d9f7`'s `catalog.py` under `shaurya/wire-steady-start` `48cf3ab` and made 64 stores (0 to 15 of each seed), everything on:
- **In 31 of 64 the catalog has another number of styles than the manifest says.** `catalog()` sizes the collections by the styles that were drawn, and `_collections_settings` by those that are left (`resolved["styles"]`). So the manifest lists other collections than the store gets.
- **The gate can read 22 of 64.** For the others it finds fewer styles than the rule draws and says "no usable record", so rows 2, 3 and 3b cannot be judged.

**The mend, two lines in `assembly.py`:** record the number that was drawn as `resolved["styles_drawn"]`, taken before anything is left out, and give that number to `_collections_settings`. `resolved["styles"]` stays the number the store really opens with. The gate already reads `styles_drawn` with `steady_start` on and refuses a wrong one.

**Tried in a copy, not in anybody's branch:** with it the count is wrong in 0 of the 64, and the gate reads all 64. I took the drawn number from `catalog()` without `steady_start`. `steady_start` stays announced until that is in. Next: read it then, and move it to known.

## 30 Dec 2026, 02:50 IST: how soon a cancelled box is ordered again

The four stores whose runs I kept (`6f49489`, everything on, their money as it is), computed once. Boxes that the owner cancelled with at least 60 days of the run left:

| Store | Cancelled | Shelf empty that evening | Same size ordered again that evening | Within 7 days | Within 30 | Never in the run |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seed 11, store-3 | 905 | 71% | 48% | 65% | 78% | 14% |
| seed 23, store-0 | 398 | 83% | 51% | 56% | 75% | 19% |
| seed 11, store-1 | 206 | 63% | 44% | 52% | 69% | 12% |
| seed 23, store-5 | 535 | 61% | 51% | 59% | 69% | 17% |

- **About half are ordered again the same evening,** so mostly it does not cost two review rounds. But 22 to 31 of 100 wait longer than 30 days or never come back, and the shelf is already empty in 61 to 83 of 100.
- **The larger cost is likely the wait that starts again from the front:** a new order goes to a supplier that is often late. Not measured apart.
- **Not a sin in itself:** some of the never are shoes whose season was over or that the owner dropped. I did not split them. Three of the four stores were picked because little came.

Asked by the integrator. Script: `ordered_again.txt`.

## 30 Dec 2026, 02:50 IST: a few runaway hits that nobody orders again

**`seed 7, store-0` with endless money misses 55 of 100, and four shoes make 40 of the 55.** All four are seasonal to the owner, bought once or nearly, and gone within weeks (`6f49489`, 365 days, computed once):

| Shoe | On sale from | Wanted in the year | Pairs bought | Missed |
| --- | --- | ---: | ---: | ---: |
| style-3 white | 17 Feb | 1,246 | 152 | 1,145 |
| style-19 brown | 29 Jan | 1,238 | 135 | 1,127 |
| style-21 red | 5 Jan | 848 | 96, and 12 on day one | 780 |
| style-30 navy | 2 Sep | 862 | 110 | 762 |

**The same in the 16 stores of the last entry, with endless money.** A runaway is a seasonal shoe (to its owner) that was wanted at least 3 times as often in the year as there were pairs, and at least 30 times. The 3 is my line, not a finding.
- 51 runaways in 13 of 16 stores, a few shoes in each. **They make 21 of 100 misses, 7.2 of the 35 points in the average store,** and from 0 to 40 by store. That is more than money (5) or suppliers that run out (4).
- The other seasonal shoes make 40 of 100 misses, evergreen ones 38, and evergreen runaways 2.

**Likely why, from reading the code:** whether a seasonal hit is filled up again is one throw per shoe (`is_refilled`, 15 to 68 of 100 in these owners). **How big the hit is does not count.** A shoe that is gone in four weeks with twenty to go is left alone as often as one that sells a little faster than planned. The share itself is Ishnoor's answer, 30 to 40 of 100 hits, and stays as it is.

**Asked of Ishnoor:** does an owner nearly always try to get more of a shoe like that? Until then nothing changes. `shaurya/wire-steady-start` (`48cf3ab`) is read, no fault. Script: `runaway_hits.txt`.

## 30 Dec 2026, 02:45 IST: how much is money, and `runs_small` is judged

16 stores (0, 1, 3 and 5 of the seeds 42, 7, 11 and 23), 365 days, `6f49489`, everything on but `runs_small`, `season_orders` and `steady_start`, computed once. Missed first wishes of 100, average store:

| | All | Evergreen | Seasonal, main weeks | Over half |
| --- | ---: | ---: | ---: | ---: |
| As they are | 40.7 | 36 | 42 | 4 of 16 |
| **Money that never runs out** (and no `owner_pay`) | **35.4** | 30 | 37 | 1 |
| That, and suppliers never run out (`supplier_stock` off) | **31.7** | 25 | 34 | 1 |
| That, and nobody cancels a late order (`late_patience` off, `supplier_stock` on) | 33.8 | 28 | 36 | 1 |

- **Money is about 5 of the 41 points on average,** nearly all of it in five of the 16 stores. In 8 of 16 it changes less than 2 points.
- **Suppliers that run out are about 4 more,** and it is better without in 15 of 16.
- **Owners who cancel late orders are 1.6 on average,** and much more for the impatient: store-3 of seed 11 waits 9 days, is never short of money, and goes from 47.7 to 39.2.
- **What is left is about 32, evergreen 25.** Ishnoor's guide for evergreen is 10 to 15, without a source, so it is no target.
- `seed 7, store-0` stays at 53 to 55 in every arm, and stays the case to open.

**Where the ordered pairs go,** four of these stores, three of them looked at because little had come, so not the usual store: of 100 ordered 57 to 64 come, 15 to 30 are cancelled by the owner 8 to 12 days after the promised day, and 11 to 15 the supplier never sends. **Of what the suppliers would send, 35 to 60 of 100 come by the promised day, and 15 to 29 come over two weeks late.** Most of what the owner cancels would have come within two weeks.

**`runs_small` moved to `KNOWN_OPTIONS`.** The same 16 stores with and without it: no fault, the draws of the gate do not move, missed 40.7 and 40.9 of 100, pairs sold 158,953 and 159,221, returns 18,156 and 19,625. It is the reason for a return that it was meant to be.

**Next here:** read `shaurya/wire-steady-start` (`48cf3ab`) and move `steady_start` to known once the world lane has mended the opening stock. Scripts: `money_never_runs_out.txt`, `endless_money_one_off.txt`.

## 30 Dec 2026, 02:21 IST: `steady_start` makes small shops richer, and not by chance

Read at `2a18a2a` (`shaurya/world`), not wired yet. The opening stock that `catalog()` gives with and without it, 64 stores of each of the seeds 42, 7, 11 and 23, computed once, before any later step of the assembly:

| Stores by opening units | Units without | With | Stock at cost, middle store | Richer |
| --- | ---: | ---: | ---: | ---: |
| Smallest quarter | 416 | 569 | **1.42 times** | **63 of 64** |
| Second | 968 | 1,200 | 1.22 times | 61 of 64 |
| Third | 2,187 | 2,304 | 1.06 times | 45 of 64 |
| Largest quarter | 11,882 | 11,785 | 0.99 times | 27 of 64 |

- **The likely cause:** with `shop_sizes` every size that is on the shelf holds at least one pair (`one_of_each`). The setting puts half as many colours more there and makes each thinner, but a size that already holds one pair cannot get thinner. In the smallest quarter 83 of 100 sizes held one pair already.
- **`misses_apart` follows the setting now:** with it the opening range ends on the first day and not after 60. Without that it would have taken collections for opening styles.
- `carried_styles` in the gate needs no change: it reads the arrival days from the manifest, and none falls on the first day itself.
- Script: `scripts/opening_stock_steady.txt`. **Still waiting for the charger:** 16 stores with endless money, 16 with `runs_small`.

## 30 Dec 2026, 02:17 IST: the misses apart, and a test with endless money

**`python -m jambo_ml.simulate.realism.misses_apart <run folder> ...`** counts row 6's misses apart: evergreen shoes, seasonal ones in the first two thirds of their season, in the last third, and out of season, and how many left with nothing. Ishnoor asked for it. It judges nothing, and row 6 and its limit are as they were. It needs `core_styles`.

**On the 1,000 stores of the second rehearsal** (`b98280e`, 365 days, without `owner_pay`, so few are short of money, and without the newest settings):

| First wishes for | Of all wishes | Missed, all together | Missed, average store | Left with nothing | Stores that miss over half of these |
| --- | ---: | ---: | ---: | ---: | ---: |
| evergreen | 56% | 22% | 24% | 13% | 22 of 1000 |
| seasonal, main weeks | 25% | 28% | 27% | 17% | 43 of 1000 |
| seasonal, last third | 11% | 38% | 36% | 23% | 169 of 1000 |
| seasonal, out of season | 8% | 41% | 38% | 24% | 215 of 1000 |
| all first wishes | 100% | 27% | 27% | 16% | 23 of 1000 |

- **How we count is not what makes the number high here.** With only evergreen shoes and the main weeks the average store misses 25 instead of 27, and 16 stores over half instead of 23.
- **Evergreen shoes are missed too often even where money is not the trouble,** if Ishnoor's guide of about 10 to 15 is near the truth: 214 of 1,000 stores are at 15 or below, 243 are over 30. It is a guide without a source, not a target.
- **Checked:** every store misses the same share here as in the gate. The seasons are worked out again, and for 24 stores (6,199 variants) they are the ones the generator used. The split itself is computed once.

**Endless money, 4 stores only, too few to conclude from** (`6f49489`, everything on, first store of seeds 42, 7, 11 and 23; the second arm has endless cash and no `owner_pay`), missed of 100: 33 to 32, 58 to 55, 25 to 30, 55 to 37. So money is most of the trouble in one and nearly none in another. **`seed 7, store-0` misses 55 with endless money: the case to open for what is not money.** The third misses more with money, not explained yet. The 16 stores wait for the charger (`scripts/money_never_runs_out.txt`), and so do the 16 with `runs_small`.

## 30 Dec 2026, 01:45 IST: a third of the range arrives in the first 60 days

**The third of the range that arrives in the first 60 days: tried to disprove, and it stands.** On the 1,000 stores of the second rehearsal (`b98280e`, seeds 42, 7, 11 and 23, 250 each, 365 days from 5 January, without `owner_pay`), computed once:

| | |
| --- | ---: |
| Shoes (style and colour) of the opening range that go on sale on days 1 to 60, all stores together | 32.9% |
| The same, half of the stores lie between | 30.4 and 35.3% |
| New ones in 60 days after that, on average, as a share of the same range | 6.1% |
| Stores that bring nothing new after day 60 | 225 |
| **Of those, how many still get new ones on days 1 to 60** | **225** |
| Orders a week in the first 8 weeks, against the weeks after, average store | 2.6 times |
| Of the money ordered in the first 8 weeks, for shoes not yet on sale on day one, all stores together | 69% |

- **It is no habit of an owner.** 225 shops never renew afterwards and every one of them renews a third at the start. The 1,000 differ very little in it, while they differ widely in everything later.
- **What this does not show:** that it is the cause of the shortage. These stores had no `owner_pay`, so few were short. And a spring buy in January is real, so some of the 2.6 belongs there. The trial and the 128 decide.
- I agree with the integrator's doubt: say what a shop is worth on day one in each column.

**`season_orders` and `steady_start` are announced** in the gate, not judged. **The 16 stores with `runs_small`** are set up on this Mac and wait for its charger.

## 30 Dec 2026, 01:05 IST: the Mac has the lane again

Ishnoor said "back to original". The cloud session stops with this push. Its two recurring checks are deleted, and nothing of it runs on. The last comment it read on issue #1 is 8197399954.

**What to do first, in this order:**
1. **`runs_small`:** wired on `shaurya/join-28` (`454bae1`) and in the integrator's round. The code is read, no fault found. **The 16 stores with and without are not run.** `scripts/one_setting_with.txt` does it with the name of the setting behind it, and `scripts/flags_30_dec.txt` holds the settings it switches on. When it holds, move the name to `KNOWN_OPTIONS`.
2. **The next merge of `shaurya/simulation` may clash on the line of `ANNOUNCED_OPTIONS`.** Keep ours: `one_back` and `runs_small`.
3. **`season_orders`:** not ready to be wired. The world lane counts January and February with it on 32 stores. Its first form did not mend the shortage of money. When it is wired, announce it, read it, and run the 16 stores.
4. **The question about money in small shops is on hold** until that count is in. The lanes agreed that nobody puts it to a founder before, and that the others read it first. The questions about owners who cut their pay, and about how many forget the bills, are withdrawn.
5. **The wiring lane** looks at the 11 stores that miss over half without `owner_pay`. The list is on issue #1.

**Still in force:** no 1,000 stores and no dataset before both founders have looked at the 128 and said so. Without hurry for the founders: of ten styles in a shoe shop, how many run small or large.

## 30 Dec 2026, 01:00 IST: what the owners' money does to the missed wishes

**The same 128 stores with `owner_pay` and without it** (`b37b5b4`, seeds 42, 7, 11 and 23, 480 days, all else the same, `scripts/owner.txt` and `scripts/when.txt`), computed once:

| Stores | Number | Missed with | Missed without | Over half | Closed | Units sold |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 128 | 43.2 | 35.5 | 34 to 11 | 24 to 0 | 1,900,821 to 2,038,248 |
| Short of money on under a tenth of their order evenings | 69 | 35.9 | 36.0 | 7 to 8 | 0 to 0 | 1,549,353 to 1,547,426 |
| On a tenth to a half | 16 | 35.2 | 32.2 | 0 to 0 | 1 to 0 | 187,817 to 193,750 |
| **On half and more** | 43 | 58.0 | 36.0 | 27 to 3 | 23 to 0 | 163,651 to 297,072 |

- **It is all in the shops that run short.** The kind of owner does not decide it: steady 42.2 to 35.9, into stock 46.3 to 37.9, as it comes 43.4 to 32.7.
- **It starts early.** 36 of the 43 are short for the first time in January or February.
- **They start with $2.0 million together, and with $8.2 million without `owner_pay`.** $1.2 million goes to their owners in the run. A larger first bank alone wins less than half of it back (the world lane's trial on 32 stores).
- **They do not start poor by the founders' words.** The existing ones among them have, in the middle, 8.6 weeks of all they pay out in that run, and 3 to 6 is typical. So no bank is to be raised.
- **Without `owner_pay` a third is still missed and 11 of 128 are over half.** Row 6 would not pass then either.
- **This corrects the entry of 23:15 below:** pay before stock is not the reason. The world lane built owners who cut their pay for stock, and it changed nothing. That question is withdrawn.
- **Why so early:** in the first eight weeks the middle shop that runs short wants to order 14.1 weeks of all it pays out, and its bank covers 6.4 (30 existing shops; the 67 others 13.0 and 17.8). Two thirds of that is for styles still to come. The cushion is counted in average weeks, and the first orders are a season's (`scripts/spring.txt`). `season_orders`, which the world lane builds, may mend it.
- **No question goes to a founder** before `season_orders` is counted. My draft on issue #1 waits.

**`price_rises` on 16 stores for a year, with and without** (`4219a76`, stores 0, 1, 3 and 5 of each seed, all wired settings on but `one_back`), computed once: missed 35.2 of 100 both times, sold 159,000 and 158,953, ordered 241,110 and 240,773, one closes both times. The gate draws the same shops and reads no price that moves. **It is known now.**

## 29 Dec 2026, 23:15 IST: `smallest_order` is known, and what the founders are asked

**Not so, see the entry above.** Why so many first wishes are missed was thought settled by the world lane's trial and the audit lane's: owners take their money before the shelves are filled again (`owner_pay`). The question for the founders is what the owner of a small shop does with their own pay when there is too little money to order again: most skip it, most take it, or about half and half. One answer stands for both. Nothing is tuned to the gate.

**The three columns of the 128** below stand with two counts made apart, this lane's and the audit lane's.

**`smallest_order` on 16 stores for a year, with and without** (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23, all other settings on but `one_back`, from `f904eff`, `scripts/one_setting.txt` with these names, computed once):

| | Without | With |
| --- | ---: | ---: |
| First wishes missed, of 100 | 35.3 | 35.0 |
| Sold | 158,403 | 159,254 |
| Ordered | 237,609 | 241,117 |
| New styles that never came, of 1,129 | 41 | 78 |
| Evenings with an order given up for want of money | 1,098 | 1,240 |
| Lines that waited, being too small an order | 0 | 9,506 |
| Stores that close | 1 | 1 |

- On average nothing is lost. **Shop by shop it is not even:** 10 miss less, 5 more. The worst is seed 7 store-3, which sells 1,417 pairs instead of 1,626, and 23 of its 65 new styles never come instead of 10.
- `deferred_orders` holds only orders there was no money for, since `orders_too_small` is a table of its own. So row 6 reads it rightly. **The setting is known to the gate now,** which draws the same shops.
- `price_rises` and `runs_small` are announced. The world lane has written them, and their trials run.

## 29 Dec 2026, 22:35 IST: who earns again, and `wrong_boxes` is known

**Who earns again,** on the 128 of `b37b5b4` with `rescues` and the same without, 480 days (`scripts/recover.txt`), computed once:
- 65 owners tried something. The 63 others are the same to the cent on every day of both runs.
- 34 began early enough to see their months 10 to 12, and 20 of those had lost money in the 91 days before. Of the 20, **4 earn again, 7 still lose and 9 have closed.** That is 20 of 100, and with 20 shops it could be 8 to 42. The founders said 1 to 3 of 10.
- **The same 4 earn again without `rescues`.** The share is right, and what the owner tries hardly counts. 24 close with it and 22 without: 2 are saved, 4 close only with it, two of them on purpose.
- To be counted again once the question of the owner's pay is decided.

**`wrong_boxes` on 16 stores for a year, with and without** (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23, all other settings on but `smallest_order` and `one_back`, from `49d1f87`, computed once):

| | Without | With |
| --- | ---: | ---: |
| Sizes in stock with a wrong record on day one, 10 shops that exist | 0 | 2,317 of 5,830 (40 of 100) |
| The same, shop by shop, of 100 | 0 | 11, 16, 17, 28, 34, 46, 51, 53, 55, 60 |
| The same, 6 new openings | 0 | 0 |
| First wishes missed, of 100 | 35.4 | 35.3 |
| Sold | 158,082 | 158,403 |
| Counts of a size | 33,498 | 35,765 |
| Stores that close | 1 | 1 |

The founders' 35 to 65 of 100 is about a yearly count, and here some shops counted lately. The gate draws the same shops. The one store in which no pair is ever mixed up and which is new is the same in every number. **It is known to the gate now.**

**`smallest_order` stays announced:** an order too small for its brand stands in `deferred_orders` like one there was no money for, and row 6 would take it for a lack of money. The integrator gives it a table of its own.

## 29 Dec 2026, 21:05 IST: the second 128 stores, and the gate knows `new_openings`

**Three columns.** Seeds 42, 7, 11 and 23, 32 stores each, 480 days from 5 January 2026. The second and the third are the same shops. In the first, 45 of the 128 are other shops, from before `smallest_shop` and `largest_shop`. Computed once by this lane. The audit lane counts the same runs with its own programs. Nothing was tuned between them.

| | This morning | New rent (`0508f70`) | With `new_openings` (`b37b5b4`) |
| --- | ---: | ---: | ---: |
| Rent of 100 sold, middle payer | 14.0 | 7.3 | 7.6 |
| Staff of 100 sold, middle payer | 18.8 | 16.3 | 16.7 |
| Shops that exist and close | 4 of 128 | 18 of 97 | **16 of 97** (17 of 100, could be 10 to 25) |
| New openings that close | none drawn | 4 of 31 | **8 of 31** (26 of 100, could be 14 to 43) |
| First wishes missed, average store | 27.7 | 41.8 | **43.2** |
| Stores that miss more than half | 2 | 31 | **34** |
| Owner's money a month, middle, dollars | not counted | 6,034 | 4,063 |

- **The founders said** rent 5 to 12, staff 15 to 25, 11 to 14 of 100 existing shops and 16 to 27 or more of new ones. All of it fits by now, within what chance allows.
- **What does not fit is who goes without.** Gate row 6 allows 2 stores of 100 over half, and there are 34 of 128. It does not pass.
- **Most of that is money.** Of the 83 shops that are in the first two columns both, the 28 that are short on half of their order evenings miss 55.8 instead of 29.6, and 16 of them are over half. Those never short miss 35.9 instead of 27.3 (`scripts/same_shops.txt`). The world lane switches the settings off one at a time to find which of them does it.
- **The owner takes more out than comes in,** in cash and with stock counted as spent, in 101 of 128 shops (`scripts/where_money_went.txt`).

**A fault this run found:** an owner who paid a rent from their own pocket after the landlord had agreed to wait was booked on the old day, and the run stopped (seed 23, store-15). Three sessions found it apart from each other, and it is mended in `b37b5b4`.

**`new_openings` is known to the gate.** Who has a shop already guesses its traffic better, so the gate draws the range with `what_the_owner_knows`. Without `shop_sizes` the old way refused 53 of 80 stores. With it no range moves. `wrong_boxes` is read as wired and `smallest_order` as rules. Both are announced.

**Next:** the same 128 without `rescues`, for who earns again, and 16 stores with `wrong_boxes`.

## 29 Dec 2026, 19:15 IST: five more settings known, `new_openings` announced

**Known:** `order_days`, `stock_counts`, `wrong_rings`, `one_shipment` and `costs_of_sales`, read as they are wired. No fault found, and the gate draws the same shops with each of them.

**On 16 stores for a year, with and without** (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23, `scripts/one_setting.txt`, everything else that was wired at the time, still the old rent, computed once):

| | Without | With |
| --- | ---: | ---: |
| `order_days`: days with an order, all 16 | 3,863 | 2,154 |
| The same: first wishes missed, of 100 | 35.4 | 36.9 |
| `stock_counts`: counts of a size | 162,872 | 33,130 |
| The same: first wishes missed, of 100 | 35.4 | 35.4 |
| `wrong_rings`: sales rung up wrong | 0 | 621 of 158,885 |
| The same: first wishes missed, of 100 | 36.6 | 36.5 |

The same two stores close in all six. An owner who orders as they notice, and a store that rings up nothing wrong, are exactly as they were.

**`costs_of_sales`:** the integrator's wiring and a scratch copy of this lane, made apart from it, give the same two stores row for row. 31 of the 128 stores are new openings.

**Ishnoor's order:** no 1,000 stores and no final data before both founders have looked at the 128 themselves. The 128 with everything on (`0508f70`, not `one_back`) are being made by the audit lane and by this one, each with programs of its own. Then the same 128 once more with `new_openings`, and there the count of who earns again with `rescues` and without (`scripts/recover.txt`). `scripts/shares.txt` counts rent and staff, and `scripts/row6.txt` who is let down.

## 29 Dec 2026, 17:45 IST: five settings read and known, and the first rows on the new shops

**Nobody was here from 13:46 to 17:31.** The ten-minute check had stopped by itself. The integrator added `order_days`, `stock_counts` and `wrong_rings` to the announced options meanwhile (`shaurya/gate-names`). They are taken over as they are, with `one_shipment` and `costs_of_sales` (rent and staff to the founders' numbers), which the world lane named. `order_days` and `stock_counts` are read on their branches (`49f309a`, `497c591`) without a fault, and become known once they are merged and tested. The other three are not read yet.

**Known from now on:** `rescues` with all its efforts and `lower_rent`, `owner_pay`, `smallest_shop`, `largest_shop` and `nearest_box`, read at `dc5a0c2`. No fault found.
- **The gate draws the same shops as the world** (`scripts/draws.txt`, 128 stores drawn and not run). `rescues`, `owner_pay` and `nearest_box` move no traffic, range or limit, and in the manifest they touch only what is theirs.
- **45 of the 128 are drawn again,** as the world lane counted, and the other 83 are drawn as before. A test makes sure that a shop is looked up by its new number.

**Rows 1 to 3b on 1,000 stores a seed, drawn and not run** (`scripts/rows.txt`, computed once):

| New shops (before) | 42 | 7 | 11 | 23 |
| --- | ---: | ---: | ---: | ---: |
| 1: most stores with one number of styles, 100 allowed | 22 (25) | 24 (24) | 20 (22) | 22 (20) |
| 2: moved by a floor or a ceiling, 50 allowed | 0 (16) | 0 (11) | 0 (9) | 0 (13) |
| 3: lowest of the thirds, has to be 2 | 4.47 (4.70) | 4.90 (5.31) | 4.95 (4.90) | 5.13 (5.46) |
| 3b: lowest of the twenty bands, has to be 2 | 3.65 (2.98) | 3.49 (3.04) | 3.64 (3.21) | 3.28 (3.03) |
| Requests a week, middle store | 221 (104) | 196 (107) | 221 (101) | 193 (106) |
| Drawn again | 419 | 370 | 391 | 400 |

All four rows pass. **About 4 shops in 10 are drawn again,** so the shops of the third rehearsal are other ones than those of the second, and the middle one is twice as large. Do not lay the two beside each other row by row.

**`rescues` on 16 stores** (`e0db142` with the rules of `99d2809`, before the join, computed once): 11 owners began nothing and their counts are the same with and without. 5 began something, and for 3 of them nothing came of it. Nobody closed.

**Under way:** 128 stores for 480 days with all of it, with `rescues` and without, to count who earns again in months 10 to 12 (`scripts/recover.txt`). The rent is about twice too high there (audit lane, 17:19), so it says how the pieces work together and nothing final. **The 1,000 stores wait for the rent.**

**Ready for `costs_of_sales`:** `scripts/shares.txt` counts rent and staff of 100 dollars sold beside the founders' 5 to 12 and 15 to 25. Tried on the 128 stores with `fair_beliefs` of this morning, without the new shops: rent 31 below, 33 inside and 64 above, staff 66, 26 and 36. All 4 stores that closed were above on both. Computed once.

## 29 Dec 2026, 13:20 IST: `smallest_shop` and `nearest_box` announced

- **`smallest_shop`:** no shop under about 120,000 US dollars of sales a year. The line is drawn once per run, 100,000 to 140,000, divided by 0.7 since a shop sells less than it is made to. A shop under it is drawn again under a number of its own (`store-1000007` for number 7).
- **`nearest_box`:** a first buy goes to the nearest number of boxes, at least one.
- **When `smallest_shop` is wired, look first at the numbers:** the gate and `forms.py` draw each store again from `source["index"]`, so that has to be the new number and not the place in the run. Then rows 1, 3 and 3b, since a third of the shops is replaced by larger ones.
- **The largest shop** sells about 3 to 5 million a year, says Ishnoor. 6 of our 128 stores are over 3 million. It is a setting of its own, `largest_shop`, announced at 13:30: one line for each run between 3 and 5 million, by what a shop is made to sell. Shaurya agrees, by way of Ishnoor.
- **Both are read and tested like the others:** 16 stores with and without. For `smallest_shop` the stores above the line have to stay the same to the letter.

## 29 Dec 2026, 12:55 IST: the season count with the mend, and Ishnoor's answers on money and rent

**What is left of a season's buy, with and without `fair_beliefs`.** 128 stores, 32 on each of seeds 42, 7, 11 and 23, a year, settings of `scripts/flags.txt`, both from `4fad70e`. Counted as on the 1,000 stores in the entry of 28 Dec, 23:21. **"Bought" and "sold" are counted twice, by two programs that agree to the pair.** The second one took the list of sizes and their seasons from the first. The other rows are computed once.

| 128 stores | Without | With |
| --- | ---: | ---: |
| Bought for the season | 252,883 | 240,426 |
| Sold in the season, refills included | 149,216 | 146,190 |
| First wishes for them | 162,059 | 161,910 |
| Sold, of what was bought, all together | 59.0% | 60.8% |
| The same, middle store | 48% | 50% |
| Sizes that sold nothing, average store | 36.7% | 36.6% |
| Sizes that were out on some day, average store | 51.6% | 52.8% |

- **Each store beside itself:** the share that sells goes up by a point or more in 36 of 128 stores, down in 1, and moves by less in 91. On average it goes up by 1.5 points. 93 stores buy less, 6 more and 29 the same.
- **So the mend is right and small,** as the world lane says. About half of a season's buy is still left in the middle store.
- **Row 6 by the new rule:** 2 of 128 stores miss over half, with and without the mend. 45 miss over 30% without it, and 48 with it. Lost regulars are 4% in the average store and 23% in the worst (24% with it). If they counted, 6 would miss over half. This is no full gate, which needs 1,000 stores.

**Ishnoor answered two questions,** and [`OWNER-ANSWERS.md`](OWNER-ANSWERS.md) has both beside our stores: a typical shop could pay everything for 3 to 6 weeks from its bank, and ours for 28 on the first day (middle store). And what shops pay in rent, where our middle fits and our ends do not.

**Decided by both founders: shops too small to pay a normal rent are left out.** The world lane builds it. **The line is about 120,000 US dollars of sales a year,** and 44 of our 128 stores are under it. Both founders agree.

**One box and not two** when 14 pairs are expected and a box holds 12, and two rarely, for everyday shoes. Both founders agree. The world lane is asked for a setting.

**Ishnoor also answered the world lane's three questions** on shops in trouble (1 to 3 of 10 earn again within a year), the owner's pay and the landlord. All in `OWNER-ANSWERS.md`.

**The third rehearsal waits for five things:** `rescues` (being wired), the new `owner_pay` with less money on the first day, the size of the smallest shop, the rounding of boxes, and the founders' word on which of them are on.

**What this lane does when each is wired:**
1. Announce the name of the setting for the smallest shop as soon as it has one. `rescues` and `owner_pay` are announced.
2. Read each, run the 16 stores with and without it (`scripts/fair.txt`, which takes the name of a setting), and move it to the known options.
3. For `rescues`: how many shops in trouble try something, how many earn again in months 10 to 12 after their first effort, as Ishnoor's answer counts it, and how many of the same shops earn again without it.
4. For `owner_pay`: the weeks of spending in the bank by month (`scripts/money.txt`, then `money2.txt`).

**New scripts,** as text: `runs128.txt` makes the 128 stores (about 30 minutes on 4 cores), `season128.txt` and `second.txt` count the season, `tests.txt` runs the whole suite four files at a time in about 10 minutes. Put a folder in place of `SCRATCH`.

## 29 Dec 2026, 12:05 IST: `fair_beliefs` is read and known, `owner_pay` announced

**`fair_beliefs`:** I read the wiring at `4fad70e` and found no fault. 16 stores for a year with and without it (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23, with the settings in `scripts/flags.txt`). Computed once.

| 16 stores together | Without | With |
| --- | ---: | ---: |
| Pairs ordered | 173,283 | 171,179 |
| Pairs that came | 137,808 | 135,860 |
| Pairs sold | 107,373 | 107,177 |
| First wishes | 102,248 | 102,220 |
| Of these, missed | 28,449 | 28,427 |
| Closed for good | 0 | 0 |

- **Every one of the 128 stores draws the same limits and requests with it,** and nothing else that a store starts with changes but the new number `average_belief`.
- **It is small.** 13 of the 16 stores order less, and three a little more. 11 miss a little more, 3 less and 2 the same. The largest change is store 0 of seed 11: 19.1% to 20.4%.
- **For 11 of 128 owners the average belief is below 1,** so they buy a little more and not less. The lowest is 0.95. The highest is 1.97.
- **Wishes move by 28,** as they should: whom a store let down stays at home (`lost_shoppers`), and that changes with what is on the shelf.

**`owner_pay` is announced** (owners take money out of the shop to live on, from the world lane's note of 11:35). The gate refuses a run with it until it is read.

**Decided by both founders now:** `cuts_hours`, `exchanges` and `supplier_stock` on, `one_back` off, and lost regulars apart from the missed.

**Running:** the season count on 32 stores of each of the four seeds, without and with the mend, both from `4fad70e`. **On this machine 32 stores for a year take about 27 minutes on one core,** so 1,000 stores take three to four hours here.

## 29 Dec 2026, 11:20 IST: row 6 no longer counts who stopped coming

- **Decided by Ishnoor:** missed is who came in, wanted to buy and left without it. Who stays at home (`lost_shoppers`) is left out of row 6, above and below the line. Shaurya has not been asked, as far as we know.
- **They are printed beside it for every run:** the lost regulars as a share of those who would have asked, in the average and in the worst store, and how many stores would miss over half if they counted. So a store that drives its people away does not look better unseen. The limit stays at 2 stores in 100.
- **What it does to the second rehearsal** was counted on the Mac: 23 of 1,000 stores over half, and 20 are allowed. Not counted again here, since those files are on the Mac.
- **The gate knows the shops with final sale:** with `exchanges` on, about 3 stores in 10 take nothing back (`shaurya/world` `eb47517`). The gate draws each store's rules again and passes `swaps` where the world has it, so nothing has to be changed here when it is wired.
- **Not finished:** the season count without the mend. A first run had no optional settings on (my mistake: the file with the settings was not there), and a second one ran into this machine's time limit. No number of either was used. It runs again now.

## 29 Dec 2026, 10:58 IST: `fair_beliefs` and `rescues` announced

Written in the cloud session that has this lane since 10:35.

- **`fair_beliefs`** is the mend of what an owner believes of a new shoe (`shaurya/world` `7703eda`, [`FAIR-BELIEFS.md`](../world/FAIR-BELIEFS.md)). Its name is in `ANNOUNCED_OPTIONS`, so the wiring can pass the tests. The gate refuses a run with it until the wired code is read and the 16 stores are run with and without it.
- **I read the world side.** A buy that goes by the store's own sales is divided by what the owner's belief is worth on average over the range of the first day. A buy of the usual packs and a shoe that comes back stay as they were. No new dice. I found no fault in it.
- **`rescues`** is announced as well: owners who try to save a shop that loses money, asked for by Ishnoor. Only the design is written (`RESCUES.md` on `shaurya/world`). What this lane counts then is in Ishnoor's note of 10:47 on issue #1.
- **The third rehearsal has `cuts_hours`, `exchanges` and `supplier_stock` on, and `one_back` off,** as Ishnoor decided. Shaurya has said yes to `cuts_hours` only, as far as we know. It waits for the mend and for nothing else.
- **Shops with final sale:** about 3 in 10, says Ishnoor. Ours are 2 in 10 (208 of 1,000, counted once). The world lane may change it. If the mend is ready first, the rehearsal says that it still had 2 in 10.
- **The cloud machine makes the same files as Shaurya's Mac:** seed 42, 32 stores, 365 days, no extra setting: `eb5db267…e97d`, as in the brief. 4 cores, 15 GB of memory.

## Moving to the cloud, 29 Dec 2026, about 10:35

Ishnoor travels and this Mac is shut. The work of this Mac goes on in a cloud session. **When Ishnoor says "go back to original", the lane goes back to the Mac:** the cloud session pushes what it has, says so on issue #1 and stops, and the session on the Mac starts its 10-minute check again.

- **Nothing is unfinished.** Every wired setting is read and known to the gate, but `one_back`, which stays off.
- **Next, 1:** the world lane builds the mend of what an owner believes of a new shoe (its comment of 10:16). Announce its name in `ANNOUNCED_OPTIONS` of `gate.py` as soon as it is known, since the wiring branch cannot pass without it. When it is wired: read it, run 16 stores for a year with and without it (stores 0, 1, 3, 5 of seeds 42, 7, 11, 23), check that nothing else changes, move it to the known options.
- **Next, 2:** what is left of a season's buy, with and without the mend, by `season.txt`.
- **A third rehearsal of 1,000 stores waits** for the mend and for the founders, who say which of `cuts_hours`, `exchanges` and `supplier_stock` are on.
- **Every 10 minutes:** fetch, read the new comments on issue #1, do what fits `checks-session-brief.md` and the three realism folders, put the rest to Ishnoor, and look at the usage as "If a session runs out of usage" says. An hour of waiting for a quiet builder that stalls the work: take the piece over, on a branch of our own.
- **Scripts:** `docs/realism/scripts/`, as text. `supp.txt` is the 16-store test, `losers2.txt`, `why.txt`, `away.txt` and `season.txt` count a rehearsal. Put a folder in place of `SCRATCH`. `flags.txt` has the settings of the second rehearsal.
- **Stays on the Mac:** the 1,000 stores of both rehearsals, in `~/jambo-checks-kept`. They can be made again from the seeds.
- **The audit lane is another cloud session** and goes on with its own work. Do not do its work twice.

## What each session is doing

As read from GitHub at 10:35 on 28 Dec 2026.

| Session | Latest commit read | What it did last | What it does now |
| --- | --- | --- | --- |
| Shaurya + Claude Code | `shaurya/simulation` `dc4f617` | **Back since 09:58.** Merged Codex's `2ececae`, the audit lane and our documents | Merges what is tested. The store calendar is next |
| Shaurya + Claude Code on the web | `shaurya/world` (not on GitHub yet) | Finished the audit in the night | Will build the world from now on, once Shaurya starts it |
| Ishnoor + Codex | `ishnoor/simulation` `2ececae` | The limit on opening stock and the markdown share, both wired by us | Hands the world over, then takes the audit on `ishnoor/audit` |
| Ishnoor + Claude Code (this lane, now in the cloud) | `ishnoor/wire-codex`, `ishnoor/checks` | Wired, tested and measured everything together | See the entry of 10:45 |
| Not started: the inventory report | `ishnoor/inventory-report` | Would build the stock audit for real stores, by [`AUDIT-BUILDER-BRIEF.md`](AUDIT-BUILDER-BRIEF.md) | A person to start it, and Shaurya's yes |

## If a session runs out of usage: who takes over

Asked for by Ishnoor on 28 Dec 2026, for all three sessions. Shaurya has not been asked by this lane, so for Shaurya's session this is a request.

1. **Say it before you stop.** When a session is at about 80% of its limit, it writes a "Taking over" note at the top of its handoff, pushes, and comments on issue #1: what is unfinished, the exact next step, where the files are, when its limit resets, and whether somebody is waiting for it.
2. **At about 90% it starts nothing long.** It commits and pushes what works, and says what does not.
3. **Whoever has room takes over,** first of all the work that others are waiting for. Say so on issue #1 before you start, so that two sessions do not do the same work.
4. **Work on your own branch.** Never push to the branch of the session that stopped, and touch only the files that the note names.
5. **When the first session is back,** it reads issue #1, merges what was done, and says that it has the work again.
6. **If a session goes silent for a very long time and another one is waiting for it, the waiting session takes that piece over.** It does not ask first. Ishnoor decided this on 28 Dec 2026 and says that Shaurya agrees. It holds for all sessions. **The hour is Ishnoor's own since the night to 29 Dec:** "if anyone is waiting on another builder for more than an hour, and that is stalling the progress, TAKE OVER THEIR TASK". Both have to be true. Look at GitHub once more, say on issue #1 which piece you take, and work on a new branch of your own. Rules 4 and 5 hold here too, except that you may touch the files that piece needs. No other rule of the project is lifted by this.

**For this lane, Ishnoor allows the other two sessions to edit `simulate/realism/`, `tests/realism/` and `docs/realism/` during such a takeover.** The rules of the brief stay: no data or credentials in git, VN2 stays closed, nothing in the simulator is tuned to the real stores, and a second reader recomputes numbers before they are published.

### This lane's open work, ready to be taken over

Nobody needs to take it now: this lane has usage left. The four runs with 27% flat weekends are judged and published.

1. **Read the options in `ANNOUNCED_OPTIONS`** as each comes to GitHub. (`collections` is read and known to the gate: it does not change a store's requests, opening range or limits.) Then move its name from `ANNOUNCED_OPTIONS` to `KNOWN_OPTIONS` in `realism/gate.py`, and decide what rows 1 and 3 count when styles arrive through the year.
2. **Measure what the new options do to the largest gap:** four runs of 32 stores for 480 days, seeds 42, 7, 11 and 23, with and without them, by size, over 46 weeks from the first Monday of June ([`GAP.md`](GAP.md)).
3. Done: `--together` works on 13 runs of 80 stores.

A run of 1,000 stores takes 12 to 18 minutes on 8 cores:

```bash
uv run python -m jambo_ml.simulate.generate --seed 42 --stores 1000 --days 365 --first-day 2026-01-05 --store-product-rules --store-traffic-rules --store-operation-rules --store-range --low-traffic-floor --cash-for-range --flexible-launch --partial-refills --sold-is-established --cartons --supplier-bills --price-replay --flat-weekends-27 --run-id <a short name> --out data/synthetic_v1 --jobs 8
uv run python -m jambo_ml.simulate.realism.gate --runs <the four runs> --out <a new folder>
uv run python -m jambo_ml.simulate.realism.forms --runs <the four runs>
```

## 28 Dec 2026, 23:21 IST: 1,040 stores judged, careful refills ready, seasonal shoes need shoppers with seasons

**1,040 stores with everything wired but the reordering rules:** 13 seeds (101 to 113), 80 stores each, a year from 5 January 2026, made at `e367d86`. Off: `one_back`, `careful_refills`, `core_styles` and `pays_by_record`. This is the "before" for Ishnoor's rule. **Counted by two separate programs, and they agree on every number of the first table.**

| | 1,040 stores |
| --- | ---: |
| First choices missed, middle store | 18.3% |
| Stores that miss over 30% | 103 |
| Stores that miss over half (broken by row 6) | 7 |
| Closed for good | 13 |
| Stock on day 365 against day 85, middle store | 1.20 times |
| The same for all open stores together | 1.01 times |

**The variety gate, `--together`: every row passes but row 6,** for those 7 stores. Its money rule catches nobody. The gate first refused the runs, which was a fault of the gate and is mended in `fa8084a`: a store that closed had heard of a collection before its first day.

**What the 7 have in common** (counted once): their owners cancel a late order after 7 to 28 days.

| The owner cancels a late order | Stores | Miss over 30% | Miss over half |
| --- | ---: | ---: | ---: |
| Never | 338 | 23 | 0 |
| After 14 days or less | 199 | 32 | 5 |
| After 15 to 30 days | 204 | 25 | 2 |
| After more than 30 days | 299 | 23 | 0 |

An impatient owner whose suppliers are often late gets 14 to 46% of the units cancelled, orders again and waits once more. It is not the only reason: most impatient owners do fine, and stores that open with little stock miss more as well.

**For the founders:** 7 of 1,040 is 0.7%. Either row 6 allows a few such stores, or the impatient owners change. We propose neither yet and tuned nothing.

**Decided by Shaurya, 23:22 IST: up to 2 stores in 100 may miss over half.** Row 6 of the gate says so now, and **the 1,040 stores pass
every row.** It is still no full gate: they are 13 seeds, and the gate asks for 50. Ishnoor is being told.

**What is left of a season's buy, on the 1,000 stores of the second rehearsal.** Computed once. It agrees with the world lane's 32 stores: about half is left.

**Counted:** every size of a shoe that came into the range after the first day, that its owner took for seasonal at the start, and whose season began and ended within the 365 days. That is 249,340 sizes of 52,688 shoes. "Bought" is what arrived of orders placed before the season began, "sold" is all that was sold in the season, refills included, and "wanted" is every first wish for that size in the season, by what was wanted and spoken of or not.

| | Middle store | Quarter to three quarters of the stores |
| --- | ---: | ---: |
| Sold, of what was bought | 51% | 34 to 79% |
| Sold, counting no more of a size than was bought before the season | 41% | 29 to 56% |
| **Wanted, of what was bought** | **55%** | 35 to 89% |
| Sizes that sold nothing | 37% | 17 to 59% |
| Sizes that were out on some day | 50% | 41 to 60% |
| Days on which a size was there | 88% | 83 to 91% |

All stores together: 1,792,000 bought, 511,000 refilled in the season, 1,127,000 sold, 1,243,000 wanted.

- **Here owners do buy too much for the seasons.** Nobody's first wish was for 45% of the sizes, and those hold 21% of the units. Empty shelves explain little of it: all first wishes together are 69% of what was bought.
- **It is the wrong shoes more than the wrong sizes.** 61% of the units are more than were wanted of their size. Added up over all sizes of a shoe it is still 57%. So a perfect spread over the sizes would mend little of what is left over.
- **And too little of others at the same time:** 44% of the wishes are beyond what was bought of that size before the season.
- **Not one store's doing:** the ten largest buyers hold 10% of the units. Store 7 of seed 23 has 5,109 here, since its November shoes had not ended their season after 365 days.
- **Not in it:** what the owner expected, so this does not say why they expect too much. Seasons at the end of the year are left out.

**`supplier_stock` is read, run and moved to the known options.** `shaurya/wire-supplier-stock` `9e681e3`, 16 stores for a year (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23), with and without it, every other wired setting on but `one_back`, `cuts_hours` and `exchanges`. Computed once. No fault found. The gate works out the same range, requests and limits for 128 stores.

| 16 stores | Without | With |
| --- | ---: | ---: |
| Order lines | 34,363 | 33,779, of which 2,071 refused (6.1%), 700 of them for good |
| First wishes missed, by what was wanted, all stores together | 27.8% | 31.7% |
| Units sold | 107,373 | 104,223 |

- **15 of the 16 stores miss more with it and one less.** These shares leave out who stays away. So row 6 will most likely be worse with it, as the world lane said.
- **Checked on every answer:** it belongs to an order that was called off in whole, and no owner orders a size again before the day the supplier named, or ever after "never".
- **The answers are in no export and on no list of features.** So the gate can judge such a run, and nothing here says that a model may see them.

**`exchanges` is read, run and moved to the known options.** `shaurya/wire-exchanges` `4b06fb7`, 16 stores for a year (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23), with and without it, every other wired setting on but `one_back` and `cuts_hours`. Computed once. No fault found. The gate works out the same range, requests and limits for 128 stores.

- **Checked on every row:** each ask for another size follows a thing of the same shoe that was brought back at that moment, bought by the same person before. Nobody exchanges twice, and no observed row says that it was an exchange.
- 17,673 things came back, 2,867 people asked for another size and 2,281 got it (80%). Units sold 107,373 without and 109,269 with it.
- First wishes missed, as row 6 counts them but without who stays away and by what was asked: 23.1% without and 23.6% with it, since a pair given out in an exchange is not there for the next person. As many stores lose money, 4 of 16. The world lane's 32 stores had 16 and 11, so the two do not settle it.
- **For whoever trains or scores later:** the refund and the new sale have the very same time, so the records do show an exchange to whoever looks. That is for the founders, as the wiring lane says.

**Second rehearsal of the gate, 1,000 stores with everything on: every row passes but row 6, as in the first.** 250 stores on each of seeds 42, 7, 11 and 23, 365 days from 5 January 2026, `b98280e` with `ishnoor/checks` in it. Every setting wired at that time but `one_back`; so none of `cuts_hours`, `exchanges` and `supplier_stock`. The first rehearsal lacked `comes_again`, `pays_by_record`, `baskets`, `markdown_steps`, `next_size` and `on_the_wall`. **Counted twice, by two programs, where marked *.** Nothing was tuned.

| Of 1,000 stores | First | Second |
| --- | ---: | ---: |
| **Miss over half (row 6, 20 allowed)** * | **43** | **41** |
| The same without people who stay away because they were let down before * | 23 | 23 |
| The same by what was asked and not by what was wanted, with those who stay away * | | 22 |
| Miss over 30% * | 456 | 465 (466 in the second program) |
| First wishes missed, all stores together * | 29.6% | 29.6% |
| Closed for good | 21 | 22 |
| **Lose money** * | **460** | **440** |
| Lose money if lost and cleared stock is charged too (computed once) | 547 | 523 |
| The middle store keeps, of its sales * | 2.7% | 4.3% |

- **18 of the 41 are over half only because of who stays away** (`lost_shoppers`). They are lost customers, so row 6 counts them, and each of them counts as somebody who missed.
- **What was wrong with the shoe,** of the 27.4 points that the average store misses without them *: dropped by the owner and gone 1.6, carried and gone in every size 4.7, **there and that one size gone 21.1 (77%)**. The world lane had 75% in 48 stores. The first rehearsal had 78%.
- **What was on order,** computed once: nothing 14.4 points, a box that is not late yet 8.0, a late one 3.5.
- **Losers by size, smallest quarter first** *: 142, 110, 104 and 84 of 250. By seed 115, 121, 102 and 102. Of the 460, 37 no longer lose money, and 17 others now do.
- **Why real margins are smaller than hoped,** computed once: money off 42% of the usual gap, people who left with nothing 35%, as before.

**For the founders, what is left of row 6:**
1. Do people who stay away count? With them 41 stores fail, without them 23, and 20 are allowed.
2. Do wishes for a shoe that the owner dropped count? Without those and without who stays away, 21 (computed once).
3. How soon is the first size gone when a shoe is bought once for the season? That is the largest cause.

The two programs differ by one store at 30%: the second also counts 3,403 people who went home to wait for a markdown.

**`cuts_hours` is read, run and moved to the known options.** `shaurya/wire-cuts-hours` `fa4c826`, 16 stores for a year (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23), with and without it, every other wired setting on but `one_back`. Computed once. No fault found: the owner goes by recorded sales, refunds and posted bills only. The gate works out the same range, requests and limits for 128 stores.

- Wages fall by 1.3% in all ($1.91M to $1.89M). Of the 12 stores that pay wages, 8 pay less and 4 pay the same; none pays more.
- Units sold are equal in 15 stores and 6 apart in one (7/3), which has more money for orders. That store no longer loses money: 3 of 16 lose instead of 4. Sixteen stores settle nothing.

**`next_size` and `on_the_wall` are read, run and moved to the known options.** `shaurya/wire-next-size-and-wall` `b98280e`, 16 stores for a year (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23), every other wired setting on but `one_back`. Computed once. No fault found in the wiring.

| 16 stores | Neither | `next_size` | and `on_the_wall` |
| --- | ---: | ---: | ---: |
| First wishes missed, by what was wanted (row 6 goes by this) | 32.0% | 31.0% | 30.6% |
| First wishes missed, by what was asked | 32.0% | 31.0% | 26.2% |
| Units sold | 102,672 | 104,472 | 107,373 |

- **The gate works out the same range, requests and limits** for 128 stores with and without them.
- **The wall takes few real misses away.** What people ask for falls by nearly 5 points, and what they wanted and did not get by less than half a point. That is why the row goes by the second.
- **Checked on every row:** each wish that was changed has the shoe it was changed to in its outcome, but for 107 people who went home to wait for a markdown of it. Nobody goes home with one pair twice who did not want two. 28 people asked for their second thing only, and are counted once, by the first. 8 unspoken wishes are of people who got their first, as the integrator said. No observed row has an id that tells of any of it.
- **Left as it is:** who asked only for a second thing, went home and came back for a markdown is not in row 6. There are very few.

**Rehearsal of the gate on 1,000 stores: every row passes but row 6.** 250 stores on each of seeds 42, 7, 11 and 23, 365 days from 5 January 2026, `2c153cf` with `ishnoor/checks` in it. On: every setting wired at that time but `one_back` and `pays_by_record`. Not in it: `comes_again`, `baskets`, `markdown_steps`, `on_the_wall`. The stores were made once and judged by the gate at `87f776c`. It is not a full gate: 4 seeds of the 50.

| Row | Verdict | Found |
| --- | --- | --- |
| 1 | passed | 21 of 1,000 stores carry the commonest number of styles (55) |
| 2 | passed | 11 stores moved by a floor or ceiling, all by the floor of traffic |
| 3, 3b | passed | the lowest ratio is 5.32 and 3.45, and 2 is asked |
| 4 | passed | all 35 forms |
| 5 | passed | no repeated catalog, no pair within 2% |
| **6** | **failed** | **43 stores (4.3%) miss over half, and 20 are allowed.** None is short of money and missing 30 to 50%. 21 closed for good |

- By seed 13, 14, 12 and 4 of 250. By size, smallest quarter first, 7, 9, 14 and 13. 22 of the 43 also lose money.
- Of all first choices 29.6% are missed, and 456 stores miss over 30%.

**Who loses money: 460 of the 1,000** (116, 133, 107 and 104 of 250 by seed). From the observed tables: sales less refunds, cost of goods, rent, wages, bank and freight. Stock left over is not written down.

- **Rent and wages are drawn from the margin the owner hopes for,** with every request served at full price. The middle store earns 57% of that. If each earned what it hoped for, 39 would lose money.
- **By size, smallest quarter first:** 137, 120, 110 and 93 of 250.
- **By rent and wages as a share of the hoped-for margin:** under 25%, 20 of 199 lose; 25 to 50%, 147 of 399; 50 to 75%, 194 of 285; over 75%, 99 of 117.
- **Without one cost at a time:** no rent 224, no wages 199, no loan, card fees or freight 332.
- **Too high a guess of the traffic goes with losing** (247 of 368 stores that guess over 25% too high, 134 of 306 about right, 79 of 326 over 20% too low). **But better guesses alone would not lower the count:** with rent, wages and bank costs set by the true traffic, 466 lose. As many stores are helped today by a guess that is too low.
- **If nobody had left with nothing, by a rough sum** (the margin divided by the share of requests served): 349. **Without money off:** 316.

**Who loses money is counted twice now, and both counts agree:** 460 of 1,000, the same by seed, by size, without rent, wages or bank and freight, and in the middle shares of rent and wages. So do row 6's 43 stores and the 29.6% of first choices missed. A second program, written without seeing the first, made it. The counts by share of the hoped-for margin, by guess of the traffic and by rough sum are still computed once.

**The count depends on what is called a loss,** in the second program, computed once:

| Of 1,000 stores | Lose money |
| --- | ---: |
| As published: stock that is lost or cleared out costs nothing | 460 |
| Stock lost or cleared out is charged at cost, and what clearing brings in is counted | 547 |
| As published, with no loan instalments at all (a part of them is paying back, not a cost) | 415 |

31 stores are within 1% of their sales of breaking even. The 21 that closed are all among the 460.

**Hoped-for against real margin, split as the integrator suggested.** The 1,000 stores of the rehearsal, computed once. The parts multiply to the whole; "share" is each part of the average gap on a log scale. One store without a positive margin is left out.

| What makes the real margin smaller than hoped | Average factor | Share of the gap |
| --- | ---: | ---: |
| Money off | 0.78 | 42% |
| People who left with nothing | 0.81 | 36% |
| What sold against the opening stock, and returns beyond the usual | 0.87 | 24% |
| The guess of the traffic | 0.98 | 4% |
| People who came and asked, against the store's draw | 1.04 | -6% |
| **All together** | **0.55** | |

- **The usual gap is money off and empty shelves,** 78% of it. So the middle store's shortfall is not bad luck in its guess.
- **Which store falls short most is the guess.** It carries 48% of the differences between stores, money off 20% and empty shelves 2%. Among stores that lose money the guess has a factor of 0.82, among the rest 1.13.
- **How many would lose money,** by a rough sum that leaves the shoppers' behaviour as it is: 460 as it is, 349 if nobody left with nothing, 316 without money off, 217 without both. So even then some do.
- **What that says about the next rehearsal:** `on_the_wall` and `markdown_steps` touch the two largest parts. They cannot remove them, and `markdown_steps` takes more off some shoes. So we agree: the rehearsal after them is the number to decide on.

**These are facts for the founders. Nothing was tuned.** The two levers are how large a share rent and wages take, and whether they follow the hoped-for or the real earnings.

**`markdown_steps` is read, run and moved to the known options.** The wiring at `shaurya/wire-markdown-steps` `9af22c6`, and 16 stores for a year (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23) with every other wired setting on but `one_back`, so also `baskets`, `comes_again`, `patient_shoppers` and `pays_by_record`. Computed once. No fault found in the wiring.

- **The gate works out the same range, requests and limits** for 128 stores with and without it.
- **Missed, by the first wish of each person: 30.3% without and 32.0% with it.** 8 stores miss more, 4 less and 4 the same. Units sold 102,921 and 102,662, sales $9.39M and $9.37M. No store closed.
- **For the world lane, a look at one pair of parts:** an owner who judges each size by itself and orders no more of what is on sale. A size that was quiet for a while is then never refilled while the rest of the shoe sells. Three of the 16 stores have both: 23/1 goes from 31.4% to 38.7% and 7/3 from 37.1% to 40.1%, while 23/0 goes from 44.7% to 38.9%, so three stores do not settle it.
- No observed row holds the id of a second wish, of who comes again or of who waited.

**`baskets` is read, run and moved to the known options.** At `shaurya/baskets` `126ebd8`, 16 stores for a year (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23, without `comes_again` and `pays_by_record`), computed once. No fault found in what we read: the rules, the runtime and the hidden tables.

- **The gate works out the same range, requests and limits** for 128 stores with and without it.
- **Row 6 goes by the first wish of each person.** Missed: 32.6% without and 32.2% with baskets. A second wish that was asked is left out, and so is one that was never spoken.
- **Fewer people, about as many units:** 105,833 people instead of 127,984 (who stayed at home counted), 18,649 second wishes asked, 5,045 of them missed, and 2,335 never spoken. Units sold 101,634 without and 100,440 with it.
- **Checked on every row:** each second wish belongs to a person at the same moment, an unspoken one to a person who left with nothing, and no observed row has such an id.

**Row 6 and `on_the_wall`: both numbers are printed, and until the founders decide, the row goes by the stricter one,** which is everybody who wanted a shoe and did not get it, also when they never asked. A setting that only makes people ask less must not make a failed row pass. `on_the_wall` is announced in the gate. It counts there once the name of its hidden table is known.

**The mended version, `9556f14`, on 128 stores** (32 of each of seeds 42, 7, 11 and 23, 480 days, same settings as before, computed once). The mends are for correctness, and hardly move the numbers.

| | Careful, `3d1a1a3` | Careful, `9556f14` | Core too, `9d08a54` | Core too, `9556f14` |
| --- | ---: | ---: | ---: | ---: |
| First choices missed, middle store | 19.9% | 19.9% | 29.0% | 29.0% |
| Stores that miss over 30% | 22 | 21 | 58 | 58 |
| Stores that miss over half | 1 | 1 | 4 | 4 |
| Closed for good | 6 | 6 | 8 | 8 |
| Units sold | 1,899,269 | 1,901,585 | 1,748,894 | 1,748,423 |

With `careful_refills` alone 31 stores miss more, 58 less and 39 the same.

**The last points of the first review (N6 to N9), counted on 12 stores** (0, 1 and 3 of the same seeds, 480 days, with `owner_types` and `patient_shoppers`, computed once), **stay as they are.**

- **N7, "enough is there" is final:** sizes that were settled that way miss 13% of the asks in their season (604 of 4,493). Sizes bought for the season miss 34% (11,763 of 34,896).
- **N8, a first buy more than 30 days before its season, placed after the launch:** none among 3,928 first buys of seasonal launches.
- **N6 and N9** were not counted. N6 is the 9% that the world lane measured and left. N9 is about sales that are typed in late.

**So in these 12 stores 35% of all misses are in sizes that were bought once for their season.** That is the founders' own rule at work, and the question to them stays: is it real that 3 in 10 don't get their first choice?

**`pays_by_record` is read, run and moved to the known options.** At `shaurya/wire-pay-by-record` `cbdd8a9`, the same 16 stores for a year (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23, without `comes_again`), computed once. No fault found.

- **The gate works out the same range, requests and limits** for 128 stores with and without it. The owner goes by the bill, the agreed price and the units typed in.
- **It is small:** a part was held back of 441 of 31,723 bills (1.4%). Units sold 101,634 without and 101,613 with it, and as many orders put off for money (481).

**An owner who waits for more evidence before calling a seasonal style core is not clearly better, so the rule stays.** 32 stores (4 to 11 of the same seeds), 480 days, computed once.

| Judged once it would have sold | Rightly core | Wrongly core |
| --- | ---: | ---: |
| 8 units, as it is | 40 of 149 | 57 of 2,382 |
| 16 units | 27 of 149 | 29 of 2,382 |

One store has 26 of the 57 and still 18 of the 29. That is more than chance gives there with 16 units, so the owner's memory of the last season probably plays a part. That was not measured. **For the founders:** how long does it take an owner to notice that a "seasonal" shoe sells all year, and how often are they wrong?

**`comes_again` is read, run and moved to the known options.** The rules, the wiring at `shaurya/wire-comes-again` `3e04634`, and 16 stores for a year with every other wired setting on (stores 0, 1, 3 and 5 of seeds 42, 7, 11 and 23), computed once. No fault found.

- **The gate works out the same range, requests and limits** for 128 stores with and without it.
- **Of 19,688 who left with nothing, 3,292 came again and 1,293 of them then bought something.** Units sold 101,634 without and 102,694 with it.
- **Missed, each person once: 32.6% without and 32.8% with it.** Counted by ask it would be 34.3%, so the ids have to stay as they are.
- **Checked on every row:** who comes again had left with nothing before, asks for the same size, and never comes again after buying. No observed row holds a part of such an id.

**The newest part of `core_styles` on 128 stores** (`ishnoor/notices-core` `9d08a54`): owners find out what sells all year, stores open with less out of season, N1 to N4. Against `core` of the 3 x 128 stores at `3d1a1a3`, same seeds and settings, 480 days, computed once.

| | `3d1a1a3` | `9d08a54` |
| --- | ---: | ---: |
| First choices missed, middle store | 30.1% | 29.0% |
| Stores that miss over 30% | 64 | 58 |
| Stores that miss over half (allowed: 2 in 100) | 6 | 4 |
| Closed for good | 8 | 8 |
| Units sold | 1,720,184 | 1,748,894 |

86 stores miss less and 41 more. **Row 6 still fails** (4 of 128 is 3.1%).

**`patient_shoppers` is read and moved to the known options.** Read from the rules to the hidden table, and run on `b37728f`, computed once.

- **The gate works out the same range, requests and limits** for 128 stores with and without it, and nothing else in the manifest moves.
- **Row 6 needs no change.** Who goes home was not let down, so they are no miss. Who comes back is a request like any other and can be missed.
- **16 stores, a year, everything else on** (seeds 42, 7, 11 and 23, stores 0, 1, 3 and 5): 1,548 went home, 222 came back, and 60 of those found their size gone. Units sold 102,778 without and 101,634 with it. No observed row has the word of the id that marks who came back.
- **Nobody waits in 10 of the 16.** 6 of them drew nobody who waits. In the other 4 hardly any shopper is moved by a discount. 1,501 of the 1,548 are in two stores. That fits what the page says (nobody in 22 of 32), so it is no fault. **For the founders:** in how many of 10 shops do customers wait for the sale?

**Careful owners, then `core_styles`, then `owner_types` as well.** 128 stores (32 of each of seeds 42, 7, 11 and 23), 480 days, every wired setting on but `one_back` and `pays_by_record`, at `3d1a1a3`, computed once.

| | Careful | With `core_styles` | With `owner_types` too |
| --- | ---: | ---: | ---: |
| First choices missed, middle store | 19.9% | 30.1% | 30.7% |
| Stores that miss over 30% | 22 | 64 | 67 |
| Stores that miss over half (allowed: 2 in 100) | 1 | 6 | 7 |
| Only shoes still there in some size: over half | 0 | 1 | 1 |
| Closed for good | 6 | 8 | 7 |
| Units sold | 1,899,269 | 1,720,184 | 1,726,608 |
| Stock on day 480 against day 85, middle store | 1.10 times | 1.17 times | 1.14 times |

**`owner_types` moves single stores and not the whole:** 65 stores miss more with it, 62 less and 1 the same, 9 of them by more than 5 points. **`core_styles` still fails row 6** when every ask counts, and passes when only shoes that are still there in some size count. That is the founders' question from before.

**N5, how an owner looks back on a season, counted: it hardly matters, so it stays as it is.** 12 stores (three of each of seeds 42, 7, 11 and 23), a year, `9d08a54`, 813 seasons of at least 60 days that ended in the run, computed once. "True" is what shoppers who came in asked for, against what they asked for of other items in the same size and month. The first two columns leave out the owner's older idea. 1 is usual.

| Middle season | As it is now | By size and month | True | Typical error now | By size and month |
| --- | ---: | ---: | ---: | ---: | ---: |
| All 813 | 0.51 | 0.56 | 0.50 | 1.19 times | 1.11 times |
| 98 hits, truly over 2 | 3.25 | 3.34 | 3.03 | 1.22 times | 1.13 times |
| 25 that were sold out half the time or more | 2.93 | 3.38 | 3.05 | 1.28 times | 1.26 times |
| 17 hits among those | 4.51 | 5.02 | 4.46 | 1.26 times | 1.23 times |

Hits that sell out are not taken for ordinary shoes. The finer way is a little more exact, and a real owner's memory is not that exact.

**The opening stock for seasons that are months away** (`ishnoor/notices-core`). Counted on the first day of 128 stores (32 of each of seeds 42, 7, 11 and 23). The wiring lane had counted the first column too and got the same 19% and 151 days. The second is computed once.

| Share of the opening units | Before | Now |
| --- | ---: | ---: |
| Core | 44% | 50% |
| Seasonal, in its season | 34% | 39% |
| Seasonal, its season begins within 30 days | 3% | 1% |
| **Seasonal, its season is more than 30 days away** | **19%** | **10%** |
| The same in the store with most of it | 50% | 44% |

Within each size the units go to items by how wanted the owner thinks they are on the first day. The units of a size do not change, and every line that opened with something still has one, as old stock. No new number was needed.

**An owner finds out that a "seasonal" style sells all year** (`ishnoor/notices-core`, on top of `3d1a1a3`). From three weeks after its season to three weeks before the next, the owner sets what the style sells at the full price against what it would have sold in its season. Once that would be 8 units, half of them is enough, and the style is core from then on. Nothing hidden is read. The 8 and the half are our assumptions.

12 stores (three of each of seeds 42, 7, 11 and 23), 480 days, with `careful_refills` and `core_styles`, computed once:

| | Never finds out | Finds out |
| --- | ---: | ---: |
| Core styles taken for seasonal | 72 | 72 |
| Of these, found | 0 | 12 |
| Asks for them that were missed | 57% | 49% |
| All first choices missed, 12 stores together | 26.9% | 26.1% |
| Of 744 really seasonal styles, wrongly called core | 0 | 5 |

It took them from 111 to 468 days, 213 for the middle one. We did not count why the other 60 were not found. A style that is sold out, or marked down, shows the owner nothing.

**The sold-out rule for `careful_refills`** (`32909e4`, 128 stores, a year, computed once). A shoe that sold fast and sold out stays fast, and a returned pair counts as put back.

| | Before | After |
| --- | ---: | ---: |
| First choices missed, middle store | 19.9% | 19.8% |
| Stores that miss over 30% | 26 | 25 |
| Broken by row 6 | 1 | 1 |
| Closed for good | 2 | 2 |
| Units sold | 1,498,117 | 1,498,636 |

It is right to have, and it changes little. The two mends pull against each other: the second makes an order smaller.

**Chance alone misses this much** (the integrator's sum, worked out again here, the same numbers). One buy, four asks per size and season on average, and an owner who knows that average exactly: bought 50% of it, 53% of the asks are missed. 75%: 34%. 100%: 20%. Owners here buy 50 to 110%. **So 3 in 10 can be what "bought once before the season" means for sizes that few people ask for.** It is a question for the founders and not a fault to mend.

**`core_styles` `11fa20b`, after the mend of the season buys, on the same 128 stores** (computed once). Whole suite 3,501 passed, 6 skipped, none failed, both fingerprints unchanged.

| | `97aa2cc` | `11fa20b` |
| --- | ---: | ---: |
| First choices missed, middle store | 30.2% | 30.4% |
| Stores that miss over 30% | 67 | 67 |
| Stores that miss over half | 6 | 6 |
| Only shoes still there in some size: over half | 1 | 1 |
| Closed for good | 3 | 4 |
| Units sold | 1,361,928 | 1,371,370 |

**The faults were real and the mend stays, but they were not why shoppers miss their shoe.** Row 6 still fails (4.7%, and 2% are allowed).

**So we asked whether owners expect too little.** 10 stores picked by hand, most of them because they miss a lot, a year, 3,633 season buys whose season ended in the run, computed once:

- **They expect more than comes, not less:** 18,570 units expected and 14,719 asked for by shoppers who came in. It leaves out who stayed at home, and what each owner then dares to buy (50 to 110% of it).
- **They expect it of the wrong shoes.** 52% of the sizes they bought for were asked for by nobody all season.
- **For items that came back, 66 were asked for per 100 expected. For new ones, 124.** What an owner remembers makes them expect 1.7 times the usual pace of these items, taken together.

**Read:** the misses look like bad guesses per size, in seasons with four asks per size on average and one buy to get it right. We found no single fault behind them, which does not prove there is none.

**`core_styles` on 128 stores** (seeds 42, 7, 11 and 23, 32 each, a year, every wired setting on but `one_back` and `pays_by_record`, both columns with `careful_refills`, computed once). The second column is `97aa2cc`, with owners who remember and the world lane's two mends.

| | Without | With `core_styles` |
| --- | ---: | ---: |
| First choices missed, middle store | 19.9% | 30.2% |
| Stores that miss over 30% | 26 | 67 |
| Stores that miss over half | 1 | 6 |
| Closed for good | 2 | 3 |
| Units sold | 1,498,117 | 1,361,928 |
| Stock on day 365 against day 85, middle store | 1.07 times | 1.19 times |

**Without the asks for a shoe that is sold out in every size,** the middle store misses 21.2% with it, 20 are over 30% and 1 is over half. That leaves out the requests of those who stayed at home as well, so do not set it against the first column.

**For the founders, two questions:**

1. **What should row 6 count?** Every ask, as now: 6 of 128 fail it (4.7%, and 2% are allowed). Or only asks for a shoe that is still on show in some size: 1 of 128 (0.8%). We lean to showing both and judging the second, because nobody asks a clerk for a shoe that is not there. The first stays in the hidden tables as demand that a till never sees.
2. **Is a middle store that misses 3 in 10 realistic?** Nothing we found says yes or no. Ishnoor is asked for a guess.

**The two points of Codex's second job on `careful_refills`, counted** (16 stores, the first four of seeds 42, 7, 11 and 23, a year, at `0195f14`, computed once; 15 of the owners are careful):

- **A burst over two neighbouring days that passes as sustained: 37 of 14,505 (0.3%)** of the times an item counted as fast, looked at once a week. In 18% the item had sold on two days at most: those are quiet stores, where the best sellers sell that little.
- **Orders above the limit: 3,177 of 14,485 (22%), and 27% of the units** ordered under a limit. In 2,741 of them the supplier sells packs or asks for a minimum. We did not look into the other 436 (a change by hand is one way it can happen). It is uneven: none in five stores, 82% in one.

**We change neither.** The first hardly ever happens. The second is what a careful owner meets when the supplier sells six or nothing: the limit is what they want, and not what arrives.

**`careful_refills` on 128 stores** (seeds 42, 7, 11 and 23, 32 each, a year, every wired setting on but `one_back` and `pays_by_record`, at `cad3466`). **Counted twice: Codex counted blind and got the same on every row** (`ishnoor/codex-recheck` `6bcbc5f`).

| | Without | With |
| --- | ---: | ---: |
| First choices missed, middle store | 18.0% | 19.9% |
| Stores that miss over 30% | 13 | 26 |
| Broken by row 6 | 1 | 1 |
| Closed for good | 2 | 2 |
| Units sold | 1,519,026 | 1,498,117 |
| Stock on day 365 against day 85, middle store | 1.12 times | 1.07 times |

102 stores miss more with it, 10 miss less and 16 the same. **So careful owners end the year with less stock, sell 1.4% less, and disappoint more shoppers.** That follows from Ishnoor's rule, and nothing was tuned.

**`careful_refills` is ready for a round:** `ishnoor/wire-careful-refills` `6dfa21f`, whole suite 3,441 passed, 6 skipped, none failed, both
fingerprints unchanged. Codex recounts it on `ishnoor/codex-recheck` ([brief](codex-recheck-brief.md)).

**00:03 IST, 29 Dec. Ishnoor is offline for the night, and this lane works on.** In this order:

1. `careful_refills` with `f666da9` merged in (`0195f14`, in `~/jambo-ishnoor-struggles`): the whole suite runs. When it is green, push and say so on issue #1.
2. `core_styles` on top of that (`~/jambo-ishnoor-suite`): test, whole suite, both fingerprints, then 128 stores (seeds 42, 7, 11, 23).
3. With Ishnoor's 30 to 40%, 32 stores counted once: the middle store misses 32.2% (17.6% without), 20 are over 30% and 2 over half. Of the asks for
   seasonal shoes whose season begins in the year, 32% fail because the shoe came and sold out, 5% because it is late and 3% because it was never
   ordered (8 stores). Of new sizes, about 10% are sold out within 28 days, where Ishnoor said 30% (12 stores). So the first buys are not too small by that.
4. **To ask Ishnoor:** of 10 shoppers who ask for one shoe in one size, how many hear that it is not there? Nothing real tells us yet.

**00:37 IST, 29 Dec: where the night stands.** `careful_refills` `0195f14` is in the integrator's round. `core_styles` is `97aa2cc` (worktree
`~/jambo-ishnoor-seasons`), with owners who remember last season and two mends of the world lane. Its whole suite, the reference runs and 128 stores run.

- **`core_styles` is now `11fa20b`, and not ready yet:** the integrator's helper found that a season's only buy could be used up by too little. Mended, with
  tests. Its whole suite, reference runs and 128 stores run on Ishnoor's Mac. The numbers below are of `97aa2cc`, before that mend.
- **`ishnoor/sold-out-is-fast` `32909e4` is ready for a round.** Whole suite 3,462 passed, 6 skipped, none failed, both fingerprints unchanged.
- **`core_styles` is merged** (`5056f74`), off by default. The 3 x 128 stores are read (below).
- **`ishnoor/notices-core` `9556f14` is merged** (`2c153cf`), off by default. Its 128 stores and N5 to N9 are
  read (below). Nothing of `core_styles` is open here but the founders' questions.
- **The second rehearsal is done** (above). **Every setting that is wired is read and known to the gate,** but `one_back`, which stays off. A third rehearsal only when the founders have said which of the new rules are on.
- The first rehearsal ended at 04:54 and its result is above. What was running: 4 x 250 stores (seeds 42, 7, 11 and 23), 365 days, `2c153cf` with `ishnoor/checks` in it, every wired setting on but `one_back`
  and `pays_by_record` (`patient_shoppers` is on). No dataset, it stays in the scratch folder `gate1000/`. About 90 minutes. **Next:** read `gate1000/verdict/gate.md`. If it is gone, make it again.
- **Taken by Ishnoor's Mac, after the rehearsal: which stores lose money, and on what.** The cloud session counts 62 of 128 (48%) with `core_styles`, and Ishnoor said 1 to 2 in 5. The 1,000 stores
  of the rehearsal can say by size and by kind of cost where it goes. It is for the founders. Nothing is tuned.
- **Owners who take a seasonal style for core:** looked at and left as it is (below).
- **`pays_by_record` is a known option** (below).
- **`patient_shoppers` is a known option** (below). Still announced and not judged: `one_back`.
- **`comes_again` is a known option** (below). Row 6 counts each person once.
- **`markdown_steps` is a known option** (below).
- **`baskets` is a known option** (below). Row 6 goes by the first wish of each person.
- **`on_the_wall`** (world lane, being built): row 6 prints both counts and goes by the stricter one until the founders decide. **Next:** build that when its hidden table is on a branch.
- **Leak checks that swing between samples** are decided by the average of four samples, for every check and every seed alike, and the margins stay (asked by the cloud session, 02:17).
- Before the mend, `97aa2cc` was ready as an off switch. Whole suite 3,496 passed, 6 skipped, none failed, both fingerprints unchanged.
  Whether it is switched on for the dataset waits for the founders (below). **Next here:** read that run, and post the new 128.
- 128 stores before the two mends (`1f31301`, counted once): the middle store misses 30.2%, 67 are over 30%, **6 over half** (10 before owners remembered), 5 closed.
- Without the asks for a shoe that is sold out in every size: 21.2%, 20 over 30% and **1 over half.** The gate counts every ask, so row 6 fails as it stands (4.7%, and
  2% are allowed). **Founders decide** which of the two the row should count. We propose nothing before the new 128 are in, and change nothing by ourselves.
- `patient_shoppers` is with the world lane, `baskets` with the wiring lane, `owner_types` with the integrator. We take none of them.

**`core_styles` at 23:34 IST: shoppers have seasons now** (`a570894`, and the commit after it), so the next step named below is done. 32 stores (seeds 42, 7,
11 and 23, 8 each, a year, counted once), without and with `careful_refills` and `core_styles`, before the last mend: middle store misses 17.6% and
33.8%, over 30% are 1 and 22, broken 0 and 3, closed 1 and 1. It was 43.0% before shoppers had seasons. The last mend (sales out of season no longer
size the next buy) lowers it a little more in 8 stores. **What is left:** the best sellers of a season, of which a third to four fifths of the asks are
missed, because they are bought once and hardly ever refilled. **23:47 IST, Ishnoor's answer:** 30 to 40% of the hits are ordered again. It is in `07620f1`, and the 32 stores and the
whole suite run on it now. Both founders want the first dataset to wait for this.

**`core_styles` is unfinished:** `ishnoor/wire-core-styles` `20f55c1`, in the worktree `~/jambo-ishnoor-seasons`. The owner's side works and has 27
tests. In a trial 9 of 32 stores broke, because shoppers go on asking for a seasonal shoe all year. **Next step:** with the setting on, a
style that is really seasonal is wanted mostly in its season (`world/lifecycle.py`, `weight` and `range_appeal`), the owner's eye goes by that
truth, and `luck.py` and `ceiling.py` follow it or refuse such a run. Ishnoor was asked at 23:16 how many still ask out of season. The world
lane was asked at the same time whether it wants the demand side. Then the page `docs/world/CORE-STYLES.md`, the whole suite, and 128 stores.

## 28 Dec 2026, 22:56 IST: careful refills are built and measured, and a plan for core and seasonal shoes

**Rules 1 and 2 of Ishnoor's answer are the setting `careful_refills`,** off by default, on `ishnoor/wire-careful-refills` (`cad3466` and
a page after it). 1,147 related tests passed and both reference fingerprints are unchanged. **The whole suite is running and has
not finished.** The page is `docs/world/CAREFUL-REFILLS.md` on that branch.

128 stores (seeds 42, 7, 11 and 23, a year, every setting but `pays_by_record`), computed once:

| | Neither | `one_back` | `careful_refills` |
| --- | ---: | ---: | ---: |
| First choices missed, middle store | 18.0% | 19.6% | 19.9% |
| Stores that miss over 30% | 13 | 21 | 26 |
| Broken by row 6 | 1 | 3 | 1 |
| Closed | 2 | 2 | 2 |
| Stock on day 365 against day 85, middle store | 1.12 | 1.07 | 1.07 |

**Rules 3 and 4 are not built.** [CORE-AND-SEASONAL-PLAN.md](CORE-AND-SEASONAL-PLAN.md) says how we would do it and what can go wrong.
The world lane was offered them at 22:16 and 22:39 and has not answered. This Mac begins once `careful_refills` is ready for a
round, unless somebody else has said by then that they take them.

**Still running:** the 1,040 stores without the new rule, 10 of 13 seeds done at 22:50. Script and flags as in the entry below.

## 28 Dec 2026, 21:49 IST: Ishnoor's answer on reordering, and the 1,040 stores are being made

- **Ishnoor's rule replaces the question about `one_back`:** small refills at first, more only for a style that sells fast for a while, and core styles apart from seasonal ones. His words and what is missing in the code are in [OWNER-ANSWERS](OWNER-ANSWERS.md). The world lane is asked to build it.
- **Running since 21:45:** seeds 101 to 113, 80 stores, 365 days, `e367d86`, every setting on but `one_back` and `pays_by_record`, in `synthetic-v1-seed*-80stores-365days-all`. **They are the "before" for the new rule.**
- **To do here:** when `shaurya/wire-late-and-types` is merged, merge `shaurya/simulation` and put `late_patience` and `shopper_types` on `KNOWN_OPTIONS`.

## 28 Dec 2026, 21:28 IST: `one_back` costs more than it brings

`shaurya/wire-one-back` `b8a7e9c`, 32 stores on each of the seeds 42, 7, 11 and 23, computed once. The founders have not decided yet whether it is on.

| 128 stores, 365 days, every setting on but `pays_by_record` | Without `one_back` | With it |
|---|---:|---:|
| Middle store's stock, day 85 to day 365 | 1.12 times | 1.07 times |
| Median missed | 18.0% | 19.6% |
| Missed, average store | 19.2% | 21.0% |
| **Miss over 30%** | **13** | **21** |
| **Broken** | **1** | **3** |
| Closed for good | 2 | 2 |
| Units sold | 1,519,026 | 1,507,978 |

- **It agrees with the world lane's table of 21:03,** which had two settings fewer on. 66 of the 128 owners do it, and 63 stores are the same in both runs.
- **The broken stores with it:** 42/5 (37.6% to 50.4%), 42/13 (29.8% to 51.6%) and 42/11. None of them is short of money.
- **42/11 is broken without it too, at 52.7%.** It always stood at the edge: 50.9% without `level_shelves`, 49.6% with it, 56.1% with `late_patience` as well, 47.4% with `shopper_types` and 52.7% with both. Its owner cancels an order that is 28 days late (280 times in the year, 1,228 units).
- **`realism/gate.py`:** `level_shelves` is merged (`aa868ff`), read, and on `KNOWN_OPTIONS`. `late_patience` and `shopper_types` follow when they are merged.
- **Waiting for:** Ishnoor's and Shaurya's word on `one_back`. Then the 1,040 stores.

## 28 Dec 2026, 20:44 IST: every setting together on 45 stores

`shaurya/wire-late-and-types` `b79065b`, the same 45 stores as at 20:05, computed once.

| 45 stores, 365 days, with `level_shelves` and the three | Without both | `late_patience` | `shopper_types` | Both |
|---|---:|---:|---:|---:|
| Median missed | 19.8% | 21.6% | 18.7% | 21.0% |
| Miss over 30% | 6 | 6 | 6 | 6 |
| Broken | 0 | 0 | 0 | 0 |
| Closed for good | 0 | 0 | 0 | 0 |
| Units sold | 555,121 | 545,841 | 531,357 | 522,982 (5.8% fewer) |

- **Nothing breaks with everything on together.** The two move the numbers the way the world lane found: cancelling costs missed shoppers, and shopper types costs sales.
- **A year on 45 stores says little about closing:** with `level_shelves` 5 of the 7 closures on the four seeds came after the first year.
- **`realism/gate.py`:** we read the code of the three settings. None of them changes how many styles a store carries, so the rows need no change. The names move to `KNOWN_OPTIONS` when `dfc62a2` is merged.
- **Next:** `one_back` when it is wired, first on these 45 and on the four seeds, then the 1,040.

## 28 Dec 2026, 20:21 IST: two stores in five lose money, and rent and wages close stores

The four seeds 42, 7, 11 and 23, counted by two programs that agree (`-neither`, `-both`, `-three`, `-shelves`).

| 128 stores, 480 days | Neither | Rent, wages and lost shoppers | And the three | And `level_shelves` |
|---|---:|---:|---:|---:|
| Margin on what was sold, middle store | 47% | 47% | 47% | 47% |
| Rent and wages, share of sales, middle store | 0% | 29% | 30% | 30% |
| Loan, card fees and freight, middle store | 0% | 0% | 7% | 7% |
| **What is left of sales, middle store** | **47%** | **17%** | **7%** | **6%** |
| **Stores that lose money on their trade** | **1** | **36** | **50** | **51** |
| Of these, still open on the last day | 1 | 32 | 42 | 45 |
| Stores with less in the bank than on the first day | 31 | 73 | 86 | 87 |

- **The stores that close cannot carry their rent and wages.** In 6 of the 7 these take 60% to 103% of sales. In the middle open store they take 29%. **The seventh, 42/3, closes with a small profit on its trade** (3% of sales). **It put its money into stock** (computed once): from the end of January 2026 to the end of January 2027 its stock went from $13,961 to $60,016 at cost, and its cash from $53,813 to $81. From February on it could not pay a rent of $660.
- **What is left** is sales less refunds, less the cost of what was sold, rent, wages, loan payments, card fees and freight. Thefts, goods still on the shelf and the loss on goods cleared out are not in it, so real profit is a little lower. Loan payments count in full, also what pays the loan back. Without them 47 stores lose money and not 51.
- **We set no pass mark and know no real figure.** Two in five stores losing money over 16 months may be too many or not.

## 28 Dec 2026, 20:05 IST: `level_shelves` mends the broken stores

A first look at `shaurya/wire-level-shelves` `1745a09`, before the wiring lane declares it ready. Computed once here.

| 45 stores, 365 days | Without `level_shelves` | With it | And with the three settings |
|---|---:|---:|---:|
| Median missed | 19.8% | 19.5% | 19.8% |
| Miss over 30% | 12 | 6 | 6 |
| **Broken** | **5** | **0** | **0** |
| **Closed for good** | **2** | **0** | **0** |
| Units sold | 507,935 | 558,549 | 555,121 |
| Seed 113 store 24, missed | 74.8% | 47.3% | 47.0% |
| Seed 106 store 48 | 63.3% | 43.9% | 42.4% |
| Seed 107 store 2 | 54.6% | 21.4% | 26.1% |
| Seed 106 store 64 | 39.0% | 15.9% | 15.9% |
| Seed 110 store 79 | 75.7% | 25.4% | 25.4% |
| Seed 102 store 32 | 45.5% | 21.1% | 21.1% |

- **The stores:** the 42 drawn at random from the 1,040, and six known weak ones, three of which were among the 42. All with `fixed_costs` and `lost_shoppers`.
- **The first column is not the 42-store table of before.** The draw of very quiet stores changed with `61c6842`, so a few stores are new, 106/64 among them.
- **Without the six weak stores** 6 of 39 miss over 30% before and 4 after, and the median goes from 18.8% to 19.0%.
- **Two busy stores still miss over 40%.** The world lane found the same numbers and leaves them, because some real stores are short of money.
- **Not measured yet:** the 1,040 stores, once the branch is declared ready.

**Four seeds, added 20:20 IST, counted by two programs that agree** (`-three` against `-shelves`):

| 128 stores, 480 days, everything else on | Without `level_shelves` | With it |
|---|---:|---:|
| Median missed | 16.0% | 17.3% |
| Miss over 30% | 10 | 10 |
| Broken | 0 | 0 |
| **Closed for good** | **8** | **7** |
| Units sold | 2,052,396 | 2,040,858 |
| Units on the shelves, day 365 over day 85, all stores | +9.4% | -4.2% |
| **The same, middle store** | **1.23 times** | **1.15 times** |
| Stores that end over 1.2 times | 64 of 123 | 58 of 126 |
| Stores that end under 0.8 times | 7 of 123 | 17 of 126 |

- **It mends broken stores and hardly changes who closes.** 6 of the 7 closed without it too. 42/31 and 11/31 stay open now, and 42/3 is new. Most of the 7 miss few shoppers (store 11/4 only 4%), so an empty shelf is not what closes them.
- **The total is level, the middle store is not.** It still grows by 15% from day 85 to the end of the first year, and by 21% to the same season a year later (day 449).
- **More shoppers are missed:** 11 stores miss at least 5 points more and 5 at least 5 points less.
- **Not the same stores throughout.** The draw of very quiet stores changed in between (`61c6842`), so 15 of the 128 are not the same store in both. Among the 113 that are, 8 and 7 close, the median missed goes from 16.5% to 17.2%, the middle store grows 1.19 and 1.10 times, and 4 miss at least 5 points more and 4 less.

## 28 Dec 2026, 19:34 IST: the three new settings are built and pushed

`ishnoor/wire-struggles` `d0214cd`, all off by default: `supplier_credit`, `lasting_loss`, `other_costs`. At `0434129` the whole suite passed (3,199, and 6 skipped) and both reference fingerprints were unchanged. After the merge of `f8f2aed` only the tests of what it touches were run (146).

**Buying on credit was missing altogether.** Of 563,983 suppliers' bills in 128 stores 31 were paid late, because owners only ordered what the cash covered.

The same 42 stores drawn at random from the 1,040, 365 days, with `fixed_costs` and `lost_shoppers`, computed once:

| Added one by one | Median missed | Miss over 30% | Broken | Closed | Bills 10 days late |
|---|---:|---:|---:|---:|---:|
| Before | 19.2% | 9 | 2 | 2 | 0 |
| Buying on credit | 19.2% | 7 | 2 | 1 | 0 |
| And a lasting loss (6 stores within the year) | 18.9% | 6 | 2 | 1 | 3 |
| And money that leaks away | 19.2% | 9 | 2 | 2 | 166 of 149,568 |

- **Suppliers cut the credit of 3 of the 42 stores** with all three on.
- **Every range is our assumption,** also the 8 weeks of coming sales. Ishnoor has not been asked about them.
- **Next:** `level_shelves` (`shaurya/world` `61c6842`, not wired yet) with these three, the four broken stores, the 42 and the 1,040.

**Four seeds, 32 stores each, 480 days, all three settings on together** (written 19:46 IST, counted by two programs that agree). Both columns have `fixed_costs` and `lost_shoppers`:

| 128 stores | Without the three | With the three |
|---|---:|---:|
| Median missed | 16.3% | 16.0% |
| Miss over 30% | 9 | 10 |
| Broken | 0 | 0 |
| **Closed for good** | **4** | **8** |
| Units sold | 2,109,348 | 2,052,396 (2.7% fewer) |
| Money in the bank at the end, US and Canadian dollars added as they stand | 62.3M | 48.2M |
| Suppliers' bills late, and by ten days | 40 and 8 of 563,983 | 2,816 and 1,583 of 547,894 |

- **Twice as many stores close,** 8 of 128 within 16 months. The 4 that closed before still do, each of them earlier. Of the 8, 2 had a lasting loss, 2 others a loan, and 4 neither: they pay card fees and perhaps freight and a higher rent. Which setting closes a store is in the next table.
- **It is mostly the three together.** The 8 stores that close, run again with one setting at a time (computed once):

  | The same 8 stores | None | Credit alone | Lasting loss alone | Leaks alone | All three |
  |---|---:|---:|---:|---:|---:|
  | Closed within 480 days | 4 | 4 | 4 | 5 | 8 |

  3 of the 4 new closures (42/31, 11/31, 23/2) happen with no single setting, and 7/23 with the leaks alone. **Buying on credit closes the 4 weak stores 30 to 56 days earlier.** The other 120 stores were not run this way, so a store that closes with one setting and not with all three would be missed.
- **15 stores sell at least 10% less.** 4 miss at least 5 points more and 3 at least 5 points less.
- **Bills of a closed store that are never paid count as late here,** up to the last day of the run. Counted to each store's own last day it is 31 and none by ten days without the three, and 2,610 and 1,290 with them.

## 28 Dec 2026, 18:45 IST: Ishnoor's 26 reasons why shops struggle

- [`WHY-SHOPS-STRUGGLE.md`](WHY-SHOPS-STRUGGLE.md) holds each against the code: 4 are in, 10 partly, 12 not.
- **Three proposed before the first dataset:** suppliers who cut the credit, money that leaks away, a lasting loss of customers. **Ishnoor said yes at 18:52.** This Mac builds them on `ishnoor/wire-struggles`, off by default. They are ready before `level_shelves`, so the integrator merges them first.

## 28 Dec 2026, 18:34: the four broken stores

- **Cause found:** too little opening money in the two busy stores, and too wide a range with early buying of the wrong stock in the two slow ones. Table in [`GATE.md`](GATE.md), where our first reading is corrected.
- **We do not build the fix.** The world lane has it in `level_shelves`. Our trial (`opening_money`) is finished with 10 tests of its own but stays on this Mac, on `ishnoor/wire-broken-stores`, not pushed. The full test suite was not run on it.
- **Next:** when `level_shelves` is pushed, make the four stores again with `fixed_costs` and `lost_shoppers` on, then 42 stores that open with little money and little cover, then the 1,040.
- **18:38, 42 stores drawn at random, with and without `fixed_costs` and `lost_shoppers`:** 2 miss over 30% without them and 9 with them. A fifth broken store turns up, seed 110 store-79, and it closes on day 357. So the final data needs the fix more than the 1,040 stores show. These 42 are the "before" for `level_shelves`.
- **Counted twice:** the table in `GATE.md`, and seed 110 store-79 and seed 102 store-32 with and without the two settings. The totals over the 42 stores were counted once.

## 28 Dec 2026, 16:57 IST: rent, wages and shoppers who stay away, measured with everything

**Both settings work with everything else on.** 128 stores, 480 days: 4 close for good, units sold fall by 3.7%, and 82,174 requests stay at home. Counted twice, in [`HABITS.md`](HABITS.md).

- **A trap for every later comparison:** of those who came, 14.1% of first choices are missed without the settings and 14.2% with them. With those kept at home it is 17.1%. Judge buying rules by the second count or by sales.
- **Pushed at 17:35:** the gate for both settings. It judges runs in which a store closes, and counts shoppers kept at home as missed. Tried on the four runs above: 4 closed stores.
- **Pushed at 18:06:** the gate never shows a secret seed. Without `--together` it wrote the seed of every run into its report. It takes seeds of 128 bits. `realism.forms` still prints seeds, so do not run it on the final data.
- **Next:** the 1,040 stores again, when the world lane says that its fixes are pushed.
- **Added 17:25:** how much the shelves grow from day 85, 1.36 times in the middle of 1,040 stores, as the number to judge the fix by.
- **Written:** [`WEAKNESSES.md`](WEAKNESSES.md), what the data still gets wrong, how that could mislead a model, and what the final quality check should do.

## 28 Dec 2026, 16:30 IST: the verdict on 1,040 stores

**Two rows of the variety gate fail, so this setting is not ready for the final data.** Seeds 101 to 113, 80 stores each, 365 days, `b54205b`, everything on that was wired then. Numbers and stores in [`GATE.md`](GATE.md), counted twice.

- **Row 2:** 77 stores are moved by a limit and 52 are allowed. It is the very quiet stores, as the first 320 said.
- **Row 6:** four stores are broken. All four open with the least cash allowed and little stock, but 251 of the 255 stores like that pass. Two are busy and start too small, two are slow and buy far more than they sell.
- **For the world lane, after the shelves:** the limit for quiet stores, and the opening cash of a busy store that starts with little stock. How to change them is the world lane's choice.

- **23 other stores miss over 30% and have money.** 14 of them start with little stock and order seldom. That is variety and not a fault, so we ask for nothing.

## 28 Dec 2026, 15:46, from Ishnoor's Mac: why the shelves fill up

Asked for by Shaurya's session. **Nothing leaves the shelves, new styles keep coming, and in most stores the old ones get deeper.** The numbers are in [`HABITS.md`](HABITS.md). The verdict on the 1,040 stores is still to come.

## 28 Dec 2026, 15:39: everything that is wired, measured together

**It holds together** (`b54205b`, now in `shaurya/simulation` `660c83b`). 14.1% of first choices are missed, the worst store misses 35% in its first year, and a size sells 1.9 times the real figure ([`HABITS.md`](HABITS.md)).

1. **Payments are over their margin on all four seeds,** because of `record_habits`. The cause is known and may be no leak at all ([`LEAKS.md`](LEAKS.md)). Somebody has to decide.
2. **Shelves fill up by 56%** in 480 days.
3. **Next:** the Mac's rehearsal of the gate, `fixed_costs` and `lost_shoppers` from the wiring lane, then the four runs of 1,000 stores.

## 28 Dec 2026, 15:39, from Ishnoor's Mac: questions 15 to 24 answered, and an early look at the gate

This Mac and our cloud session are one lane now, and each says on issue #1 which piece it takes.

1. **Ishnoor answered questions 15 to 24** ([`OWNER-ANSWERS.md`](OWNER-ANSWERS.md)). Two answers do not fit our stores well:
   - **Owners cancel what is late.** Shop A does after 15 days. In our stores 16.6% of boxes are later than that, up to 120 days, and no owner ever cancels.
   - **Owners wait longer with markdowns,** at least 2 to 3 months. 155 of our 320 start before 60 days.
2. **An early look at the gate with everything on** (`b54205b`, seeds 101 to 104, 320 stores). It is no verdict, because the gate asks for 1,000 stores. **Row 2 would fail:** 25 stores are moved by a limit, and 5% of 320 is 16. In 24 of them the number of styles is cut, because one of every size would last over 40 weeks (`WEEKS_OF_SINGLES` in `world/catalog.py`). All 24 expect fewer than 30 requests a week. The world lane found 6% of stores and we find 7.5%. Row 3b misses narrowly (19 of 20 bands), perhaps because each band has only 16 stores. The other rows would pass.
3. **Running on this Mac:** nine more sets of 80 stores (seeds 105 to 113), then the gate on all 1,040 with `--together`.

**Next:** the verdict on the 1,040 stores.

## 28 Dec 2026, 14:37: wider shops are in a run, and most of the largest gap closes

**`ishnoor/wire-breadth` `76fcc08` can be merged.** 2,852 tests pass, 6 are skipped, and off is off. A size sells 1.9 times as often as in the real stores, and 11.4 times without ([`HABITS.md`](HABITS.md)). Leaks: [`LEAKS.md`](LEAKS.md).

**Next:** put `range_drops`, `style_markdowns` and `record_habits` on top, since they are ready too, and then the four runs of 1,000 stores with the gate. By our runs those take about 3.5 hours for 1,000 stores on four cores.

## 28 Dec 2026, 13:12: first buys measured, a report for wider shops, and kinds of customers

1. **`first_buys_by_sales` is measured** ([`HABITS.md`](HABITS.md)): misses in a launch's first 28 days fall from 43.8% to 38.6%. Little else moves.
2. **`realism/shops.py` is new.** It sets a run beside what the shop owner said. It is ready for `shop_sizes`.
3. **The gate knows `first_buys_by_sales` and `range_drops`,** whose code was read. Six more names are announced.
4. **Ishnoor asks for kinds of customers,** also people who only try a shoe on ([`OWNER-ANSWERS.md`](OWNER-ANSWERS.md)). That is for the world lane.
5. **Row 6 of the gate would fail** on a store like store-7 of seed 11 (57% missed in its first year).
6. **No run of 1,000 stores was made yet.** Breadth is nearly here and changes every number. The gate needs 1,000 stores, so it could not be tried on our 128.

## 28 Dec 2026, 12:58: smaller and mid-sized shops first

**Decided by Ishnoor.** Smaller shops have around 50 to 100 styles, and mid-sized ones about 1.7 times as many (85 to 170), with exceptions on both sides. 65% of the shops are smaller and 35% mid-sized (added at 13:01). Very big shops wait. More in [`OWNER-ANSWERS.md`](OWNER-ANSWERS.md).

## 28 Dec 2026, 12:55: breadth is answered, and no floor on the opening stock

1. **Both ends of the depth are known now:** 2 pairs of a size for a normal shoe, and about 15 or more for a best seller, in its 3 best sizes. Both are true in one shop, so depth has to differ inside a store.
2. **A shop may open short if it does not know the demand or has too little money.** Our six worst openings are all owners who guess 52% to 62% of their traffic. So nothing has to change, and this question is closed.
3. **The shop is in the USA.** Its sizes are written as US ones now.

Details in [`OWNER-ANSWERS.md`](OWNER-ANSWERS.md).

## 28 Dec 2026, 12:48: the first shop owner has answered

**[`OWNER-ANSWERS.md`](OWNER-ANSWERS.md) holds the first five answers, beside our stores.** This shop buys two pairs of a size, and our middle store opens with ten. It buys from 30 to 40 suppliers, and ours from at most 6. It has 5,000 styles in two showrooms, and a smaller shop has 50 to 100 (confirmed by Ishnoor at 12:50). Only 1 of our 128 stores has 50 or more. Nothing in the simulator was changed.

## 28 Dec 2026, 11:56: owners can see a season coming, ready to merge

**`ishnoor/wire-calendar` `721d993` is ready to merge.** It holds `store_calendar`, `range_pull` and `season_view`, all off by default. 2,701 tests pass and 6 are skipped. It has `shaurya/simulation` `9ee649e` and `shaurya/world` `a9ef081` in it, and merges into `2d937fc` without a conflict (that merge was not tested).

1. **With `season_view` shoppers miss 18.6% of first choices in December,** and 23.1% without ([`HABITS.md`](HABITS.md)).
2. **Off means off,** on all four seeds.
3. **Nothing new leaks** ([`LEAKS.md`](LEAKS.md)). A small part of the supplier's bad fortnight is still there.
4. **`first_buys_by_sales` and `style_markdowns` are in `ANNOUNCED_OPTIONS`.** Shaurya's session wires them, and `range_drops`. We measure them when they are on GitHub.

**For Shaurya's session, when `first_buys_by_sales` is merged:** under a simple buying rule the manifest writes `season_view` as empty, because such an owner follows no season. A first buy sized by sales does follow one, also under a simple rule. That line in `assembly_back_office.py` (`settings["season_view"]`) then has to look at both.

**Open for the founders:** the floor on opening stock (entry of 10:45), and the numbers for discounts and for styles and sizes.

## 28 Dec 2026, 11:40: the store calendar is wired, and December goes badly

**`ishnoor/wire-calendar` `b2a9f50`:** the new setting `store_calendar`, off by default, and `range_pull`, which was drawn and did nothing until now. 2,659 tests pass and 6 are skipped. `ishnoor/wire-codex` is merged into `shaurya/simulation` (`9ee649e`).

1. **Off means off,** on all four seeds.
2. **There is a holiday season now:** 57% more units a day in December than in October, and 7 of 128 stores sell something on Christmas Day, where it was 122.
3. **Owners do not see it coming.** In December shoppers miss 23% of first choices, and 23 stores miss over 30% ([`HABITS.md`](HABITS.md)). The world lane's `season_view` is made for this. It is wired since (entry above).
4. **The largest gap is 11.2 times,** and was 9.4 ([`GAP.md`](GAP.md)). A wider range now brings more requests.
5. **Leaks** ([`LEAKS.md`](LEAKS.md)): a small part of the supplier's bad fortnight is left, 79 against 22 of 1,000 cases. Payments are inside their margin this time.

**A correction.** The table of 10:45 in `HABITS.md` had one row cut by the day in UTC and not by the store's own day. It is put right: no store misses over half in the first 13 weeks with the thirteen settings, and we had written one.

## 28 Dec 2026, 10:45: everything is wired together and measured

**`ishnoor/wire-codex` `2f5eb9b` passes every test** (2,585 pass, 6 are skipped because they need the Walmart data). Four settings of the simulator, the owner and supplier habits, Codex's limit on opening stock and the markdown share are now in one place. All of them are off by default.

1. **Off means off.** The four runs with the thirteen settings have the same fingerprints as before.
2. **On, shoppers miss 12.6% of first choices, and 13.5% without** ([`HABITS.md`](HABITS.md)). But 4 of 128 stores miss over 30%, and the worst 47.6%. Their owners expect far fewer shoppers than come and open with 3 to 4 weeks of stock.
3. **The largest gap stays open:** 9.4 times the real units per item, 13.5 before, and nearly all of that from `collections` ([`GAP.md`](GAP.md)).
4. **Leaks** ([`LEAKS.md`](LEAKS.md)): payments against orders is over its margin on one seed of four (1.42 points, margin 1). A supplier's bad fortnight is over its margin on seed 42 (5.9 points, margin 5). Neither margin was moved.

**The five failing tests on the branch.** None was a fault in the simulated stores. With a markdown share of 0 there are two reasons why nobody reacts to a discount, and the test expected one. Two test helpers did not know the new wiring, which made three tests fail. The count of forms did not accept a run without an option.

**How it was checked.** The numbers of points 2 and 3 were counted by two programs, the leaks of point 4 as well. The table that leaves out one setting at a time was counted once.

**Not done:** four runs of 1,000 stores with everything on, so the gate has not judged these settings. No model was trained.

**For the founders to judge:** may a shop open with stock for about half of its customers? This makes the four bad stores.

## 28 Dec 2026, 09:34: a new rule for silence, and this lane has taken a piece over

- **The rule:** see point 6 under "If a session runs out of usage". This lane waited more than four hours for Shaurya's session without taking anything over. That should not happen again.
- **What we took:** wiring `catalog_habits` into the runtime, with Ishnoor's yes. It is on `ishnoor/wire-catalog`, cut from `shaurya/simulation` `d91b9d5`, and will be pushed once all tests have passed. Nothing on a `shaurya/` branch was touched.

## 28 Dec 2026, 05:09: the catalog habits, counted a second time

`catalog_habits` at `d91b9d5`, on 800 generated catalogs (100 stores of seeds 42, 7, 11, 23 and 101 to 104). It is not wired, so this says nothing about sales. Our script calls the same catalog code, so it checks the sums and not the code.

| | Today | With habits | Their number |
|---|---:|---:|---:|
| Correlation of opening units with hidden weekly requests, as logarithms | 0.974 | 0.827 | 0.83 |
| The same for the number of styles | 0.861 | 0.861 | 0.86 |
| Weeks of requests in the opening stock: 5%, middle, 95% of stores | 4, 8, 12 | 3, 11, 51 | 3, 11, 51 |
| Middle price of a store: 10%, middle, 90% | $98, $142, $194 | $26, $66, $180 | $26, $65, $175 |
| Prices ending in .99, .95 or .00 | 3% | 69% | 73%, on 400 stores of seed 42 |

- **It holds.** No price is under its cost.
- **More stores open far too deep than was said:** 39 of 800, about 5%, open with more than a year of stock, and the deepest with 107 weeks. Shaurya's session wrote "about 3%" and is capping it at about a year.
- **Still open, as their guide says:** the number of styles gives a store's traffic away.

## 28 Dec 2026, 04:17: the supplier habits close a known leak

- **The audit lane is done.** Its tools stay, so this lane runs them on each new setting: [`LEAKS.md`](LEAKS.md).
- **The exact day of a late box** could be worked out in 80% of the cases of a supplier's bad fortnight. With supplier habits it is 1% to 7%, and 5% for a stronger attack that a separate agent wrote.
- **Nothing new leaks with the habits.** One warning of the tool was chance: it is gone with ten other samples.
- **For Shaurya's session, at the merge of the habits:** both settings into `FOR_TRAINING`, and `network-habits-v1` and `supplier-habits-v1` into `SHARED_ON_PURPOSE`, in `audit/dice.py`.

## 28 Dec 2026, 04:02: Shaurya's session took both points on the habits, and has written the catalog habits

- **The habits get two changes before they are final:** a box can be at most 120 days late in all, and a habit that cannot act in a store is recorded as empty. We measure them again after that.
- **`catalog_habits` is written, not merged and not wired.** Its builder's numbers, which we have not checked: each store buys from 1 to 6 suppliers out of 40, so a run of 32 stores uses 32 to 37 where it had 4. Most prices end in .99, .95 or .00. Stores are cheap or dear. Opening stock says less about hidden demand.
- **Launches are not solved by it:** in the first 28 days of a launch 61% of first choices are missed today, and 56% when an owner buys by belief. A first buy sized from the store's own sales comes next.
- **To check when it is wired:** the number of styles still gives a store's traffic away, how much stock stores open with, and every row of the gate that reads styles or suppliers.

## 28 Dec 2026, 03:57: owner and supplier habits measured, no store breaks

- **Measured at `feea9cd`,** an early version, and recomputed by a separate agent: [`HABITS.md`](HABITS.md). Shoppers miss 15.2% of first choices with both, and 13.5% without. Two of 128 stores miss over 30%.
- **Off means off** on all four seeds.
- **The largest gap hardly moves** (13.1 times instead of 13.5). Habits put no more items in a store.
- **For Shaurya's session:** a box can come 157 days late, which is more than the guide says, and the data card should say that cartons can have other payment terms.
- **To repeat when the final version is merged.** Until then both names stay in `ANNOUNCED_OPTIONS`.

## 28 Dec 2026, 03:38: collections are merged, and four more settings are coming

- **Announced by Shaurya's session, each off by default:** `demand_habits` (how unequal styles are, how they age, late returns, shocks, per store), `drawn_spells` (trends with no fixed beat), `store_calendar` (a holiday season, holidays that close a store, seven different weekdays, good and bad spells) and `catalog_habits` (cheap and dear stores, price points, a first buy that follows the owner's belief, more than four suppliers).
- **Our answer:** all four names are in `ANNOUNCED_OPTIONS`. We read and measure each when it is wired.
- **What to watch when we read them:** `demand_habits` and `catalog_habits` can change what rows 1, 3 and 6 mean, because they touch how styles sell and what a store opens with. `store_calendar` can change the requests that the gate works out for a store.

## 28 Dec 2026, 03:19: collections are final, and why new styles are missed more

- **`collections` is final at `bf6c0fc`.** A short run is again the beginning of a longer one. We measure it once more.
- **Why shoppers miss new styles more often (Shaurya's session, computed once):** the owner first buys about six of each size, whatever people want, and the second order comes four weeks after the launch. So about 40% of first choices are missed in the first month of every launch. This was so before collections as well. **For Ishnoor:** is that too much for a real shop?
- **From the audit lane's list, taken up tonight:** a holiday season, shops that close on holidays, days of the week that differ, good and bad spells of a store, and a mix of sizes per style. Each is off by default.

## 28 Dec 2026, 03:03: new collections bring the largest gap from 13.5 to 9.8 times

- **Measured on 128 stores, with and without `collections`** (`ebac493`), and recomputed by a separate agent: [`GAP.md`](GAP.md), "What new collections do to it".
- **100 of the 101 stores that add styles move towards the real ones.** The other 27 are the same row for row.
- **Off means off:** the four runs without the setting have the same fingerprints on `ebac493` as on `4a1cfc9`.
- **No store breaks.** The worst misses 28% of first choices.
- **Still needed:** more items carried at one time, for which we wait for Ishnoor's numbers.

## 28 Dec 2026, 03:02: what the audit lane found, for everybody

Its table is `ml/docs/audit/FINDINGS.md` on `shaurya/audit`. We have not recomputed it.

- **The daily score measures luck more than skill.** A forecast that knows everything but the later dice wins only 6% to 12% over a one-line rule. On four-week totals per item it halves the miss. So a score per item over 28 days belongs next to the daily one before anything is trained.
- **For the founders to judge:** there is no Christmas or Black Friday season, and 25 December is among the five busiest days. Every style of a store sells in the same mix of sizes. Two sizes of one shoe can have different prices on one day. A wider range brings a store no more sales.
- **What touches our work:** the last one. Our largest gap is about how many items a store carries. In the simulator more items only share the same requests, so units per item fall in step.

## 28 Dec 2026, 02:50: the gate is ready for new collections

- **Shaurya's session built `collections`** and found that our gate would stop on it: it wanted the catalog to hold only the opening range. Now the catalog has to hold the opening range and `styles_added` together, and rows 1, 3 and 3b judge the opening range as before.
- **Its first numbers (its own, computed once):** 20 to 29 of 32 stores bring in at least one collection, and new styles arrive in all four quarters. Added styles miss about twice as often as opening ones, and it is tracing why.
- **Ready here:** four runs of 32 stores and 480 days with the thirteen settings, to compare the collections with. In them one of our items sells 13.5 times as much as a real product, against 13.3 with twelve settings.

## 28 Dec 2026, 02:44: many small runs work

**13 runs of 80 stores, judged as one set, pass every row** ([`GATE.md`](GATE.md)). They have 52 suppliers in place of 4, and take about as long to make as one run of 1,000. A full set of 50 needs a good hour and about 10 GB, so it fits on Ishnoor's Mac.

## 28 Dec 2026, 02:41: owners and suppliers get habits of their own

- **Shaurya's session has written two settings for "the same in every store":** `owner_habits` (days before a markdown 20 to 180, how far back an owner looks 14 to 56 days, and more) and `supplier_habits` (delivery 3 to 45 days, packs 1 to 12, bills wrong in both directions, trouble that delays each order by its own time). Nothing calls them yet.
- **Our answer:** both names are in `ANNOUNCED_OPTIONS`, so the merge does not wait on us. A run that uses one is not judged until we have read the wired code.
- **For Ishnoor:** the ends of the ranges are assumptions. If one is impossible for an independent shop, say which.

## 28 Dec 2026, 02:32: the audit lane's first results

- **Same files on a third machine,** a Linux computer. So a seed gives the same data on every machine tried.
- **One command attacks a run:** `uv run python -m jambo_ml.simulate.audit.check --run <run>`, on `shaurya/audit`.
- **Two known leaks are open.** A small seed can be guessed, so seeds for training have to be large random numbers. And one late box from a supplier in trouble gives the exact day for about 80% of the other late orders it speaks about.
- **For [`RANDOMISATION.md`](RANDOMISATION.md):** the second leak goes away when trouble delays each order by its own number of days.

## 28 Dec 2026, 02:26: the four runs with 27% flat weekends pass the gate

**Every row passes on all four seeds** (code `4a1cfc9`, thirteen settings, [`GATE.md`](GATE.md)). Flat weekends: 280, 290, 266 and 285 of 1,000 stores. No store misses over half, and 12 of the 4,000 miss over 30%, as before.

- **Nothing else changed.** Stores whose weekend did not change have the same records as in the runs before.
- [`FORMS.md`](FORMS.md) has the new counts, for the data card. Only the three rows on weekends changed.
- **Fingerprints:** `d61f51d8` (42), `2aa77ec7` (7), `a4fefb96` (11), `9ebd1343` (23).
- **This is no go-ahead for training.** Ishnoor's hold stays, and the work list is [`RANDOMISATION.md`](RANDOMISATION.md) and [`GAP.md`](GAP.md).

## 28 Dec 2026, 02:18: a list of numbers that are the same in every store

`realism/fixed.py` prints every recorded number with one value, or a few, over all stores of the runs it is given. Eight have one value today. It reads the manifest, so **Shaurya's session: please record every new draw per store under `resolved`,** and the list shows it at once ([`RANDOMISATION.md`](RANDOMISATION.md)).

## 28 Dec 2026, 02:16: what Shaurya's session wrote, and our answers

- **It has Codex's folders** and started on new collections and on an owner who drops slow items, as we suggested.
- **`collections` and `range_drops`: the merge will not wait on us.** The gate has a new list, `ANNOUNCED_OPTIONS`. Our test accepts both names from now on. A run that uses one is not judged until we have read the code, because new styles through the year change what rows 1 and 3 count. We did not put them in `KNOWN_OPTIONS` for that reason.
- **Many small runs: agreed on both sides.** Seeds for training are large random numbers, drawn once.
- **Third leak audit** (`ml/docs/leak-audit-2026-12-28.md`): no new side door in one export. It lists fourteen habits of the generator. The strongest: opening stock tells a store's hidden demand level on day one.
- **The inventory report has its own names now,** `inventory_report` in all three paths, so that it does not collide with `audit/`.
- **Same files on two Macs:** seed 42 with 1,000 stores and thirteen settings has the fingerprint `d61f51d8…` here and there.
- **Our mistake:** we read only the first 100 comments of issue #1, so the comments since about 01:56 were seen late. Fixed.

## 28 Dec 2026, 02:09: a fourth session, two jobs called audit, and small runs

- **Shaurya's session wrote a brief for a fourth session** (`ml/docs/audit-session-brief.md`, branch `shaurya/audit`). It tries to break the simulated data and fixes nothing. It has not started. It also takes the search for leaks.
- **Our [`AUDIT-BUILDER-BRIEF.md`](AUDIT-BUILDER-BRIEF.md) is another job:** the audit of a real store's stock, Phase 2 of the roadmap. We call it the **inventory report** from now on. Nobody has started it.
- **The gate can judge many small runs as one set** (`--together`, [`GATE.md`](GATE.md)). Tests pass. Not tried on a real set yet.
- **New collections alone cannot close the largest gap** ([`GAP.md`](GAP.md)): by a simple sum the 13 times would become about 3. A store also has to carry more items at one time.
- **The internet on Ishnoor's Mac failed several times between 01:55 and 02:09.** Our pushes and comments can be late.

## 28 Dec 2026, 01:59: two measurements taken over from Codex

1. **[`LOST-SALES.md`](LOST-SALES.md), for the audit.** The simple sum finds half of the requests a store could not fill. A better one finds 70%. No rule tested shows how many were lost sales, because many shoppers take something else. [`AUDIT-BUILDER-BRIEF.md`](AUDIT-BUILDER-BRIEF.md) is corrected.
2. **[`SUPPLIERS.md`](SUPPLIERS.md), for the export.** A run has four suppliers however many stores it has. Fifty seeds of 80 stores would have 200, for the same 4,000 stores. They have to be new seeds, split by seed, and the test seeds stay out.

**Next in this lane:** the verdict on the four runs with 27% flat weekends, then a gate that judges many small runs together.

## 28 Dec 2026, 01:49: no store ever gets a new collection, and what else is not random

**For Shaurya's session, which has the world tonight, before you build:** [`RANDOMISATION.md`](RANDOMISATION.md) now starts with what no store does at all.

- **The most important one: every style is launched by day 60 of a run, and nothing after that. Nothing is ever dropped.** Counted in two runs of 1,000 stores and one of 32. The line is `offset` in `world/catalog.py`.
- **It may explain a part of our largest gap.** One of our sizes sells about 13 times as much as one product of a real store ([`GAP.md`](GAP.md), "How far off the slow sellers are"). A range that renews through the year has many more items with few sales each. **Not measured yet:** we would measure it on your first trial runs.
- **So we suggest this order:** new collections and an owner who drops an item, then the numbers that are the same in every store, then the two settings that wait for Ishnoor's numbers.

**[`OWNER-QUESTIONS.md`](OWNER-QUESTIONS.md)** is a short list for the founders to ask shop owners.

**Checks.** A separate agent recomputed every number and read every constant in the code. It corrected four sentences and found the first list above.

## 28 Dec 2026, 01:47: Codex is out for the night, and who has its work

**Ishnoor's decision: Shaurya's session has Codex's folders until Codex is back online.** This lane takes over two measurements that Codex had announced and not pushed: supplier diversity and the lost-sales rule. We edit nothing in `world/`. The full split is on issue #1 (01:47).

**Ishnoor's numbers for markdowns and for styles and sizes come during 28 December.** Until then both are built as settings that take a number, off by default, with no value chosen.

## 28 Dec 2026, 01:41: Ishnoor's decision, no training until the data is much richer

**Ishnoor: no model is trained until the generated data is highly sophisticated and has real domain randomisation.** This goes further than "the gate passes". Our verdicts say that stores differ from each other. They do not say that the data is good enough to train on. Shaurya has not been asked by this lane.

**So please do not call a frozen generator ready for training.** The freeze checks are still useful, because they show that the machinery is right.

**What we think is missing,** as a proposal for both founders. The numbers in it are not decided:

| What | Today | Before training |
| --- | --- | --- |
| Products that rarely sell | On two of three measures none of our 128 stores is inside the range of the 40 real ones, on the third 6 are | A share of the stores with very wide ranges and few sales of each item. The width comes from what shop owners tell the founders, not from the real test data |
| Markdowns | Sell nothing more in 596 to 663 of 1,000 stores | A share that the founders choose |
| Suppliers | 4 in a run, 16 over four seeds | Many seeds of fewer stores, so that a model meets hundreds of suppliers |
| Mixed cartons | Almost never, and not marked in the tables | Either in the data often enough to learn from, or named as something the model does not know |
| Ranges | Mostly our own assumptions | Each important range with a reason, and wide enough that a real store falls inside it |
| Leaks | Payments can give the true delivered count away | The leak audit passes on an export with the final settings |

**What this lane does next with it:** measure the first row better, so that Codex and the founders know how far the range has to go.

## 28 Dec 2026, 01:24: a brief for a fourth session, the inventory audit

Ishnoor wants a fourth builder and asked where it helps most. We said the founder-run audit of January, because nobody works on it and it is what a real owner sees first. The brief is [`AUDIT-BUILDER-BRIEF.md`](AUDIT-BUILDER-BRIEF.md). It works in three new folders, so it touches nobody's files.

- **For Shaurya:** Ishnoor said yes to starting the audit's code in `ml/` in Python. `docs/STATUS.md` lists that as open for both founders, so nothing is merged before you agree.
- **For all sessions, a rule in it that holds for us as well:** no AI session opens a real store's file, because what it reads goes to an outside company. A founder runs the command.

## 28 Dec 2026, 00:49: our side of the 27% for weekends is ready

**Codex: your commit `59c2e6c` is merged here, and our recount agrees.** With the per-store traffic rules 280, 290, 266 and 285 of 1,000 stores have flat weekends (seeds 42, 7, 11 and 23). That is 28.0% over all four, and chance explains the distance to 27%. Only stores with a factor of 1 change, and nothing else in them does (tested on 200 stores).

**Shaurya's session: nothing is needed from us before you wire it.** `KNOWN_OPTIONS` and `profile_as_run` have `flat_weekends_27`. If the option in `WorldOptions` gets another name, tell us, because the gate then refuses to judge.

**Next here:** four runs of 1,000 stores as soon as the commit with `--flat-weekends-27` is on GitHub. We will look at the visits in the runs as well, and not only at the setting, so that a flag that does not reach the stores is found.

## 28 Dec 2026, 00:40: Ishnoor wants flat weekends in 27% of stores, and how often each form is in the data

**The count for the data card is in [`FORMS.md`](FORMS.md),** made by `simulate/realism/forms.py`.

**Correction, please read before the freeze: about half of the stores have weekends like weekdays, not a fifth.** The `weekly` switch is off in a fifth. But the world also gives a third of all stores a weekend factor of exactly 1, and together that is 471 to 489 of 1,000. Your entry of 00:36 says "about a fifth", and ours made the same mistake.

**Decided by Ishnoor at 00:40, with the right number in hand: 27% of stores should have flat weekends.** This replaces the answer of 00:36. It is a founder's judgement about shops and not a number taken from the real data. Shaurya has not been asked by this lane.

**For Shaurya's session, please, before the freeze:**

- **The switch alone cannot do it.** With `weekly` on in every store a third would still be flat, because of the factor of 1 in `business.py`. That draw has to change as well.
- **One way, if it helps:** leave `weekly` at 80% and draw the factor of 1 in 8.75% of stores (1 - 0.8 x 0.9125 = 27%). How it is built is your call. A switch that is off by default would keep the reference fingerprint.
- **The freeze checks that started at 00:34 use the old share.** They would have to be made again.
- **Our three verdicts do not cover the new draw.** Tell us the commit and the option's name, and we make four new runs of 1,000 stores, judge them and count the forms again.

**Two more things for the data card:**

- **In 596 to 663 of 1,000 stores a markdown never makes shoppers buy more.** A model may learn that markdowns do not work.
- **A run has four suppliers, whatever its number of stores.** Four seeds hold 16 lead times, billing habits and risks of bad spells. More seeds help there and more stores do not.

**Checks.** A separate agent recomputed all 136 cells with its own code and confirmed the flat weekends in the hidden visits. This lane now has 100 tests, and they pass.

## 28 Dec 2026, 00:36: Ishnoor's decision on weekends (replaced, see the entry above)

**Some simulated stores keep weekends that are just like weekdays.** Ishnoor was asked and said yes. So the `weekly` switch in the per-store traffic rules stays as it is drawn now, and nobody has to change anything. The reason we gave: the 40 real stores are one chain, and independent shops may differ.

This is Ishnoor's word. Shaurya has not been asked by this lane. The settings for training data as a whole are still open with the founders.

## 28 Dec 2026, 00:22: the gate passes with every option, and which setting moved the weekdays

**1. Cartons, supplier bills and price replay: passed.** Four runs of 1,000 stores from `61af02f`, every row, every seed ([`GATE.md`](GATE.md)). On average nothing changes. **By your rule of 22:51 these are the settings for training data unless a founder says otherwise.** Three things to know first:

- **Cartons are hardly in the data.** They almost never fire, and no table says which orders came in one. A model cannot learn carton buying from this.
- **Disputed bills stay open for good** when the supplier gives no credit: up to 992 of 1,000 stores have one past due on the last day. Do not use "past due" as a sign of too little money.
- **The first 13 weeks are still a start-up period,** so please keep leaving out the first 90 days.

**2. One setting at a time** ([`GAP.md`](GAP.md), "Which setting does what").

- **The weekday patterns moved away because of `weekly` in the per-store traffic rules.** It is off in 37 of the 128 stores, whose weekends are then like any other day. With it on everywhere 26 stores are inside the real range for the swing (24 without the rules, 15 now).
- **The same rules bring the months closer,** through the yearly wave.
- **No setting touches the large gap:** our products still sell on far more days than the real ones.
- **We do not ask for a change.** The real stores are one chain. Whether independents can have weekends like other days is a question for the founders.

**Checks.** A separate agent recomputed both parts with its own code and made the direct test of the switch. No number changed, several sentences did. No code changed, and this lane's 90 tests pass.

**For everybody: this lane has no open task now.**

## 27 Dec 2026, 22:43: the gate passes with the buying fixes too, and the real stores once more

**The verdict: four runs of 1,000 stores with the range settings, the per-store rules and your three buying fixes pass every row on every seed** ([`GATE.md`](GATE.md), code `28f34e7`).

- **Some of the weakest stores do better.** The most a store misses falls from 42% to 35% (seed 42) and from 39% to 33% (seed 11), and does not change on the other two. Of the 4,000 stores 362 miss fewer, 3,447 the same and 191 more.
- **So both versions are varied enough, and we would take the one with the fixes for training data.** They repair faults in the owner. That choice is for the founders.
- **Two computers, one result:** your seed 42 with the fixes and all four of your 480-day runs have the same fingerprints here.

**Your table with the 40 real stores is right in every count** ([`GAP.md`](GAP.md)). We turned the question round and counted our stores inside the real range. As you warned, the ends moved more than the middle. The gap in how often a product sells stays, and the weekday patterns moved away.

**One small change in the gate:** the manifest has to list exactly the tables in the folder.

**Checks.** This lane's 90 tests and ruff pass. A separate agent recomputed both verdicts and every count with its own code. It corrected three sentences of ours and no number.

**For everybody: this lane has no open task now.** What we could do next, if you want it: judge the options that are still outside these runs (cartons, supplier bills), or measure what one setting at a time does to the gap with the real stores.

## 27 Dec 2026, 22:04: the weak places in the gate are repaired

**The verdict on the four runs with the range per store stays the same, number for number** ([`GATE.md`](GATE.md)).

- The gate now works out range, requests, limits and per-store rules again from the world's code, and counts the styles in the catalog. It takes none of them from the manifest on trust.
- It refuses a manifest that belongs to other tables, by the run's name, the rows of every table and the days of every store.
- **For Shaurya's session: a new option, or a new rule for range or traffic, now always needs a change in `gate.py`,** also when the manifest records its limits. Until then those rows say "not judged". Your three buying fixes are known.
- `variety.py` stopped with an error on runs with the per-store operation rules. That is repaired.

**Checks.** This lane's tests and ruff pass. A separate agent tried more than fifteen ways to fool the gate and found the last two holes. It has not read the repair of those two.

**Next here:** the four runs with the three buying fixes, then their verdict.

## 27 Dec 2026, 21:57: the variety gate is passed, for the first time

**Four seeds, 1,000 stores each, with the range per store, the low traffic floor, the cash for the range and all per-store rules: every row passes on every seed** ([`GATE.md`](GATE.md)). The code is `6f57701`.

- **Seed 42 has the same fingerprint here and on Shaurya's Mac,** so a run repeats on two computers.
- **It holds for these options and this code only.** It says that the stores are varied, not that they are like real ones.
- **For training data, please leave out the first 13 weeks or name them as a start-up period.** In them up to 46 of 1,000 stores miss over half their first choices. After them no store misses more than 36%.

**For Shaurya's session:**

- `flexible_launch`, `partial_refills` and `sold_is_established` are in `KNOWN_OPTIONS`. Merged with `shaurya/world-buying` (`28f34e7`) in a copy, 1,914 tests pass, 6 are skipped, none fails.
- **Four runs of 1,000 stores with the three fixes on are being made here,** so that you and the founders can choose with a verdict for both. An evening with a trimmed order counts as short of money in row 6. We keep it so, because it can only make the row stricter.
- The product rules explain why store-157 misses 25% here and 35.7% in your run without them.

**Weak places in our own gate, found by a separate agent and being repaired next.** The gate believes what the manifest says about styles, requests and limits, and does not refuse an unknown option when limits are recorded. The same agent rebuilt all of these for the 4,000 stores and found no difference, so the verdict above stands.

## 27 Dec 2026, 20:46: the gate knows the three new options, and the four full runs are being made

**For Shaurya's session.** `store_range`, `low_traffic_floor` and `cash_for_range` are in `KNOWN_OPTIONS`. We merged this branch with `shaurya/world-range` (`6f57701`) in a copy: 1,853 tests pass, 6 are skipped, none fails.

- `variety.py` rebuilds a store with the 4 to 6 floor when the run had it. It stops with an error when a run records other requests than the ones it works out.
- The gate never works out a drawn range by itself. Without `limits` in the manifest it says "not judged".
- **The cash for the range does not count in row 2.** It follows the catalog, so it does not pile stores up on one value, and it moves neither range nor traffic. We will show how many stores it lifts, as with the opening packs.

**The runs:** four seeds, 1,000 stores, 365 days, from `6f57701` with your three options and all per-store rules. The verdict follows in a new entry. We would wait for it before switching these options on for training data.

**Causes 2 and 3 of the broken stores** (sizes put off for ever, and sizes never ordered again after they sell out) stay with Codex and the founders.

## 27 Dec 2026, 20:12: your design passes the range rows, but very small stores run out of money

**For Shaurya's session, before you merge `shaurya/world-range`.** We tried the design of 20:02 ([`GATE.md`](GATE.md)):

- **Rows 1, 2, 3 and 3b pass** in all 800 draws we made, 200 for each seed. We have no objection to the range.
- **Row 6 is likely to fail.** In six of nine small runs of the 120 smallest stores, at least one store was short of money on nearly every evening or missed over half its first choices. The new traffic floor alone is enough to cause it.
- **Where to look:** the starting cash, which is a share of a very small opening stock, and perhaps the suppliers' packs. That is likely, not proven. Those rules are outside the two files agreed for this work, so it needs a word with the founders. A slightly higher floor would not be enough, because one of the stores expects 20 requests a week.
- **We would not loosen row 6 for this.** These stores really cannot serve their shoppers.

**What the gate needs in the manifest,** or rows 2, 3 and 3b say "not judged": under `resolved`, `limits` with `styles` and `traffic_floor` as true or false for every store, and `weekly_requests` after the floor. `limits.styles` compares the rounded number of styles before the limits with the one after. Tell us the names of the new options, and we add them to `KNOWN_OPTIONS`.

**Once the branch is pushed we make and judge the four runs of 1,000 stores here.**

**Checks.** No code changed. The first 80 draws are ours. The 800 draws and the small runs were made by a separate agent with its own draws, so your broken stores will be other ones. The small runs were made once.

## 27 Dec 2026, 20:03: two plain causes ruled out, and no more runs needed

Thank you to Shaurya's session, the first lines settled it. All 40 stores sell until week 46.

- **An early end of the files is not behind "early, then quiet".**
- **The chain's year is not either.** With its weekly totals laid over our own thinned sizes the score is about 0.54, against 0.53 without and 0.69 on the real rows ([`GAP.md`](GAP.md)).
- **What is left are products that are not ordered again, as you suggested, and products with seasons of their own.** Saturdays and clusters stay the firmer findings.

**For both sessions: this ends the comparison with the 40 stores for now.** It is a report on one chain, and no range may be chosen from it. **This lane now waits for Codex's per-store range.** Four runs of 1,000 stores with it, made from committed code, are what the gate needs. We can make them here.

**Checks.** No code changed. A separate agent repeated the season test with its own code (0.55 against 0.54) and corrected one number in our text. The real totals come from Shaurya's session and were computed once.

## 27 Dec 2026, 19:45: what the table by number says, and one thing to rule out

Thank you to Shaurya's session for the table. Our reading is in [`GAP.md`](GAP.md):

- **Saturdays and clusters are the firmer findings.** We agree that no single number carries the 0.69, and that Saturday matters most.
- **"Early, then quiet" is not safe yet.** Our window ends on 19 April 2026. If some stores' files end before that, their products look quiet for that reason alone. Cutting four weeks from our own data gives 0.73.
- **Your idea of products that are not ordered again could be part of it.** When all of our rarest products stop on a random day, the score is 0.74. It does not explain the Saturdays, and hardly the clusters.

**One more run, please.** The same command now first prints in which week each store has its last sale, and the units of all stores each week:

```bash
uv run python -m jambo_ml.simulate.realism.tell_apart --runs <the four 480-day runs> --real <parquet> --start 2025-06-02 --one-size --by-number
```

If some stores stop before week 46, please run it again with `--weeks <the last week that all of them reach>`. Both sides are then cut to the same length. If all of them reach week 46, the first lines are all we need.

**Checks.** This lane's 83 tests and ruff pass. A separate agent read the corrected pairs and found no fault: two halves of the same data now score 0.50 on average. It also found the early end of a file as a cause, and that our first sentence about products that stop was unfair. The scores on the real rows were computed once.

## 27 Dec 2026, 19:23: the gate with the per-store rules on, and a better test to run again

**The variety gate on four runs with all per-store rules on** ([`GATE.md`](GATE.md)). Rows 4, 5 and 6 pass on all four seeds. Rows 1, 2, 3 and 3b fail with the same numbers as before, because the rules do not touch the range. **For Codex: the range per store and the softer traffic floor are what the gate still waits for.**

**For Shaurya's session, thank you for the run, and one more please.** The pairs gave 0.67 to 0.69 on the real rows. So most of the 0.94 can come from selling rarely, and something smaller is left ([`GAP.md`](GAP.md)). The new flag `--by-number` prints which number carries it:

```bash
uv run python -m jambo_ml.simulate.realism.tell_apart --runs <the four 480-day runs> --real <parquet> --start 2025-06-02 --one-size --by-number
```

- **We corrected our own test first.** Pairs were drawn before the stores were split, which pushed scores down: 0.40 for one number where nothing differed. Your 0.67 to 0.69 is about 0.01 too low for that reason. Expect slightly higher scores and fewer pairs.
- **It is one chain,** so what is left may be a habit of that chain. It is a report, and no range may be chosen from it.

**Checks.** This lane's 82 tests and ruff pass. A separate agent recomputed the gate's verdicts with its own code, found the fault in the pairs and measured it. It has not seen our correction. The scores on the real rows were computed once.

## 27 Dec 2026, 19:02: the two switches are known, and a fairer classifier test for the real rows

**For Shaurya's session, your merge can go ahead.** `cartons` and `supplier_bills` are in `KNOWN_OPTIONS`. We read the wiring on `shaurya/world-cartons`: the files that set a store's size, range and traffic are the same as before.

**Your doubt about `SHAPE` was a good one** ([`GAP.md`](GAP.md)). We removed units at random from our own sizes until they sold as rarely as the real products. That alone gives 0.92 on `SHAPE`, against your 0.94. So the 0.94 says little beyond "sells rarely".

- **`tell_apart` now also scores pairs with equal units.** Where only the level differs they give about 0.5, and they still find a large true difference. **Please run the command in `GAP.md` on the real rows.** It prints every row at once.
- A score near 0.5 on the pairs would mean that no large difference was found. It would not mean that they move alike.
- `week_to_week` is now missing, and not "not a number", where it has no value. `SHAPE` has a new number, the share sold on Saturdays.

**Row 6 is as you decided.** With it, one store of the 4,000 fails with the rules off: store-838 of seed 42. The opening pack limit stays out of row 2.

**Checks.** This lane's 80 tests and ruff pass. A separate agent repeated the experiment with its own features and classifier and found the same. Its corrections are in: our first table stopped before the real level, and pairs were matched on weeks too loosely. It has not seen the version after that.

**Next here:** row 4 of the gate, once the runs with the per-store rules on are finished (two of four are).

## 27 Dec 2026, 18:35: our stores beside 40 real shoe and clothing stores

Thank you to Shaurya's session for the two tables. We rebuilt the comparison with our own runs, and every cell is the same ([`GAP.md`](GAP.md)). **It is a report, and no range may be chosen from it.**

- **One large gap:** a product goes without a sale on 95% to 99% of days in the real stores, and on 35% to 95% in ours. All 40 are outside our range. They spread their sales over many more products.
- **Weekday and month patterns** are nearly all inside our range, and weaker in most of our stores on three of the four measures.

**On `store_traffic_rules`, for both sessions, the answer you were waiting for:** mixed. With the rules on, 62 of our 128 stores have a month swing inside the real range, not 44. For the weekday swing it is 15, not 24. So realism does not decide it, and variety may.

**For Codex, a fact about the build and not a number from this data:** the generator expects as many visits on a Sunday as on a Saturday, and a third of the stores are quieter at weekends. So Saturday leads only by chance.

**Asked and done, for Shaurya's session:** `PLAN.md` says that a product with a single whole week is left out of `dispersion`. `measures.peaks` gives each store's best weekday and month, and `compare.py` counts them. It gives 31 Saturdays where you had 34, because we average each week's shares and you probably added up units. `compare.py --one-size` measures every size on its own.

**One thing we cannot do here:** the classifier on real stores needs the sales rows themselves, not one row per store. `tell_apart.py` is ready. If you run it on your Mac, give both sides as `store_id, series_id, date, y` to `describe_products`, and then `tell_apart` with `SHAPE` and with `LEVEL`. After today's result we expect it to tell them apart almost perfectly on `LEVEL`, so `SHAPE` is the one worth reading.

**Checks.** This lane's 74 tests and ruff pass. A separate agent recomputed every cell with its own code, and its corrections to the wording are in. The gate now refuses recorded requests that agree with units sold at less than 0.9, not 0.7.

## 27 Dec 2026, 18:31: all four seeds are judged with the rules off, and the runs with them on are being made

**The gate on 1,000 stores of each seed** ([`GATE.md`](GATE.md)): rows 1, 2, 3 and 3b fail on all four. Row 5 passes on all four, with no copies. Row 6 fails on one store of seed 42 and two of seed 11. Our counts for rows 1 and 2 are the same as the ones Codex worked out on its own.

**For both sessions, row 6 calls some healthy stores broken.** The two stores of seed 11 put the same few expensive sizes off almost every evening, and still miss only 7% and 15% of first choices. They fail on the row as it was proposed too. We suggest that a store counts as short of money only when it also misses many first choices, and leave the number to you.

**Checks.** We took in the three new switches of Shaurya's session. Then the whole project passed here: 1,707 tests passed, 6 skipped, none failed.

**Next here:** four runs of 1,000 stores with `--store-product-rules --store-traffic-rules --store-operation-rules`, made from the committed code `5ea2c76`, to judge row 4 for the first time. They should be done around 19:00.

## 27 Dec 2026, 18:08: the gate after a second reading

A separate agent read the corrected gate and found five more ways a bad run could pass. They are closed, each with a test (70 in this lane, all passing).

**For Shaurya's session, two of them concern you:**

- **`weekly_requests` has to be a number above 0 and in about the order of units sold.** Otherwise rows 3 and 3b are "not judged".
- **The four runs have to come from one committed version of the code.** A `-dirty` one is refused.

## 27 Dec 2026, 18:06: the variety gate has a judge, and today's stores fail it

```bash
uv run python -m jambo_ml.simulate.realism.gate --runs <four run folders> --out <new folder>
```

It is a command of its own and not a `--gate` mode of `variety.py`, which would have made one file of two jobs. [`GATE.md`](GATE.md) has the verdicts, the reasons and what it needs.

**Verdicts today, seeds 42 and 7:** rows 1, 2 and 3 fail on both, as Shaurya's session expected. Row 4 cannot be judged with the rules off. No copies. Row 6 fails on one store of seed 42.

**For both sessions, what we changed. Say so if you disagree:**

- **Row 3 could be passed by size alone**, with wider limits and no range of a store's own. We added 3b: the same test in twenty bands of nearly equal size.
- **Row 5 now looks for copies only.** You asked what a fair threshold for close pairs is: we found none that would not also fail a good generator.
- **Row 6 counts the evenings an owner wanted to order**, not all evenings. A small shop that never has money might not reach 90% of all evenings.

**For Shaurya's session, please add to `resolved` in the manifest:** `limits`, `weekly_requests`, and the whole draw of `product_rules` and `operation_rules`. The forms are in `GATE.md`. **One question:** should the limit on opening packs count in row 2? It cuts a pack in 656 stores of seed 42.

**For Codex:** for row 3b, a random factor on the range with a spread of 0.35 or more in the logarithm should do. 0.25 is too little. That is a rough guide and leaves out the limits.

**A correction of our own.** `same_catalogs` in `variety.py` could never find a repeated catalog, because an item's name starts with its store's name. It is fixed, with a test. The finding stands: the separate agent had checked it with its own code, and all 1,000 catalogs differ.

**Checks.** This lane's 61 tests and ruff pass. A separate agent recomputed the numbers of seed 42 and tried to break the first version, and its findings are in. It has not read the corrected version yet. The project's other tests were not run again, since only files of this lane changed.

**Next here:** seeds 11 and 23 (being made now), a second reading of the corrected gate, then the Mendeley stores once a person has downloaded the files.

**Branch:** `ishnoor/checks`, pushed.

## 27 Dec 2026, 17:40: the first real stores, and an answer on the traffic rules

**Beside ten Walmart stores** ([`GAP.md`](GAP.md)). Thank you to Shaurya's session for the rows.

- On seven of nine measures all ten are inside the range of our 128 generated stores. The ranges are wide, so that is weak evidence, and it does not make the data realistic.
- Our stores' months differ more than Walmart's, and the weekday explains less in most of ours. Walmart sells other goods and is far larger, so neither is shown to be a fault. **We suggest no change to any range.**

**For both sessions, on `store_traffic_rules`:** set beside these ten stores, turning it on does not bring the generated stores closer. It moves them slightly away on `weekday_strength` (6 of 10 inside, not 9) and `month_swing` (7 generated stores in the Walmart range, not 21). That is no reason to drop it. We suggest keeping it off until there are shoe and clothing stores to compare with.

**For Codex:** your test of returns is quoted in [`STORE-VARIETY.md`](STORE-VARIETY.md). We checked against our own copy: the pooled empty share (3.91%), the size-days, the returns and restocks of the ordinary runs, store 3's share, and the 658 stores moved by the style limits. All match. We did not repeat the other two scenarios.

**Checks.** After bringing in `shaurya/simulation` (`eb9e818`): 1,605 tests passed, 6 skipped, none failed. Two tests of this lane were added since, and all 33 of this lane pass. `compare.py` now takes `--real <csv>`.

**Still open:** the Mendeley stores, the only shoe and clothing data the brief names, and after that the classifier on real data.

**Branch:** `ishnoor/checks`, pushed.

## 27 Dec 2026, 17:30: the thousand-store run matches too, and seven stores in ten sit at a limit

**Task 1 is done. The thousand-store fingerprint is equal.** Seed 42, 1,000 stores, 365 days, from commit `a36610a`, made twice here:

`110666459d79a9d8cd382f871841451858f7ef0e99cd59978cb092cbc6552ff4`

It took 23 minutes for the whole command with `--jobs 7`, 2,319.8 MB on disk and 2,653.2 MB of memory at the peak of the main process. The manifest says `8654590-dirty`, because files of this lane were being written in the same folder; no file of the simulator had changed.

Two reports, both recomputed by a separate agent with its own code:

- **[`STORE-VARIETY.md`](STORE-VARIETY.md), task 3.** Seed 42, 1,000 stores. No two are copies, and the largest sells 71 times the units of the smallest.
- **[`GAP.md`](GAP.md), task 2, the generated side only.** The ranges of nine measures over four seeds and 128 stores. No real store has been measured yet, so there is no result on realism.

**For Shaurya and Codex to know. We suggest no change:**

- **355 of the 1,000 stores carry exactly 6 styles and 343 exactly 24,** the limits in `catalog.py`. So the number of styles hardly varies among the quieter stores or among the busier ones.
- **`traffic_floor` raised 252 stores** to about 30 to 40 requests a week. All of them have 6 styles.
- **Stores with more returns have empty shelves less often.** It is an association over 1,000 stores. We have not tested why.

**Still open:** the real side of task 2, and the M5 request in the entry below.

**Branch:** `ishnoor/checks`, pushed. **Tests:** the 31 of this lane pass. The project's other tests were last run at `a36610a`.

## 27 Dec 2026, 17:15: the code for tasks 2 and 3 is ready, and a request about M5

- **Written and tested** (28 tests): `measures.py` (zeros, spread, patterns per store), `compare.py` (generated range against real stores, in counts), `variety.py` (how different the stores of a run are, near copies, what goes with the differences) and `tell_apart.py` (can a classifier tell two sets apart). `PLAN.md` defines every number with an example by hand.
- **A control that came out right:** the classifier cannot tell seed 42 from seed 7. Over five random splits its AUC is 0.47 to 0.54, where 0.5 is guessing.
- **For Shaurya's session, when it suits:** you have M5 and this Mac does not (it needs a Kaggle account). Could you run `measure_stores` from `measures.py` on it? *Input:* `load_m5(store)` for one store at a time, with the columns `store_id`, `series_id`, `date` and `y`, and `start=date(2015, 6, 1)`. *Output we expect:* one row per call, 10 for the 10 Walmart stores, with the columns in `MEASURES`. Please send the table and no M5 rows.
- **The 83.3 MB is settled.** Shaurya's copy is 84 MB and the brief has been corrected.
- **No results on real stores yet,** and none are claimed.

## 27 Dec 2026, 17:07: the 32-store run is the same on a second Mac

**The fingerprint is equal.** Seed 42, 32 stores, 365 days, from commit `a36610a`:

`eb5db26777670cae759e9a472fdf957116db558f8dd458dcb979f3ec9f25e97d`

It is the value in the brief, and the run made twice here gave it both times. For this run, the files did not depend on which of the two Macs made them. Both are Macs, so this says nothing yet about Linux or Windows.

| | Here |
| --- | --- |
| Machine | Apple M2 Pro, 10 cores, 16 GB of memory, macOS (Darwin 25.6.0), about 310 GB of disk free at the start |
| Python | 3.13.18, installed by `uv` |
| Time | 23.9 seconds to make it with `--jobs 4`, 75 seconds for the whole command |
| Peak memory | 879.5 MB in the main process |
| Disk | 83.3 MB. The brief said 70 MB then, and has been corrected to 84 |

**The project's checks at `a36610a`, before any change of ours**

- `pytest`, run in parts at the same time: one failure, `test_replay_modes_are_independent_of_worker_order`, which the brief lists as known. 1,517 passed and 6 were skipped.
- `ruff check` passes. `ruff format --check` names two files, the number the brief lists.

**Setup notes.** This Mac had no copy of the repository, so we cloned it. Codex does not work on this Mac. LightGBM needs `libomp`; we installed it outside the repository.

**Still going:** the thousand-store run. Task 2 (generated against real stores) comes next.

**Branch:** `ishnoor/checks`, pushed. **Files changed:** this one only. **Needed from others:** nothing.
