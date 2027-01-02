# The shoe that is no longer there: two causes

## What Ishnoor sent on 2 January 2027, as given

No figure in it was opened at its source by us.

---

That finding explains a lot—and it also flags something you shouldn't wave past just because **4%** sounds smaller than **7%**.

### 1. Why "15 out of 15 shops" matters more than "4% vs. 7%"

If every single surviving shop drifts the same direction year after year, that isn't bad luck or regional noise—it's a **one-way structural ratchet**. And a 4%/yr ratchet isn't mild:

* **Compounding drag:** Three annual drops (Year 1 → Year 4) leave a store down **11.5%** (`1 − 0.96³`); four drops leave it down **15.1%**. (If "4%" actually means *+4 percentage points* more shoppers missing every year—say going from 20% missed to 32%—sales fall **15%** from 80% → 68% over those same three steps.)
* **Margin amplification:** Fixed rent, base payroll, utilities, and POS don't drop by 4% alongside revenue. Losing 4% of top-line sales *every year* quietly burns through an independent store's net profit margin within 2–3 years—feeding directly into your high Year-2+ closures.
* **Survivor bias:** You only got 4% from the **15 shops that survived**. The shops that *closed* almost certainly experienced a steeper version of the same drop—so 4% is likely the **floor** of the leak, not the world average.

---

### 2. Two very different bugs hide inside "want a shoe the shop no longer has"

Before patching it, separate *which* of these two mechanisms is happening—they need opposite fixes:

| Mechanism | What's actually happening | Diagnostic signature (Year 1 → Year 4) | Fix |
| --- | --- | --- | --- |
| **A. Stale demand pool (catalog bug)** | The shop rotates out old/seasonal styles and brings in new ones, *but* shoppers keep drawing tastes from the old/all-time SKU list—so dead shoes pile up in demand forever. | Shop's **active carried styles stay flat**, yet "no longer carried" requests climb every year. | Tie shopper demand to the **current active market catalog** + decay demand for retired models when next year's replacement arrives. |
| **B. One-way assortment shrinkage (replacement bug)** | The shop drops/culls styles (or runs out of cash/space/brand minimums) and **never replaces them** with active equivalents, while town tastes stay broad. | Shop's **active carried styles shrink** year over year (or shift toward stagnant/dead stock while fresh styles drop). | Enforce **1-for-1 or budget-matched style replacement** on culling/rollover, plus clear dead pairs so shelf/cash slots stay open for new styles. |

**Real-world anchor:** When a store intentionally retires a SKU and carries a reasonable replacement, demand doesn't pile up in a dead bucket—most buyers **transfer to remaining substitutes**, and only excessive cutting drives permanent walkouts. (For comparison, even on *temporarily out-of-stock active items*, Corsten & Gruen found **21%–43%** go to another store and **7%–25%** skip the purchase—and **72%** of those stockouts trace back to ordering/replenishing faults, not external drift.) Physical footwear stores *do* face gentle real-world headwinds as online keeps taking share—holiday 2026 U.S. online sales rose **13.7%** vs. **2.9%** in-store—but not an automatic 15-for-15 surge of shoppers chasing discontinued shoes every year.

---

### 3. Keep "no longer carried" separate from "out of stock in my size"

As you run the repairs, split misses into two distinct tags so the fix doesn't blur your demand-tracking signal:

* **`delisted_or_retired_sku`:** Shopper wants last year's discontinued shoe. Most should either **convert to its replacement** (e.g., new model year) or decay naturally within a few months.
* **`active_sku_missing_size`:** Shopper wants a shoe the shop *does* carry, just missing their size (e.g., Men's 10). That's the real censored-demand / reorder signal that a "wants notebook" or automated restock rule actually solves.

---

### 4. Repair sequencing: watch the order

Because this 4%/yr leak is still unfixed, **fix the "no longer has" ratchet *first* (or together with the stock-creep repair)** before judging the other two:

1. **Fix stock creep + style replacement / demand-pool sync.** Once active styles stay healthy and shopper tastes roll forward with replacements, re-run the same baseline *before* tuning closure math.
2. **Re-measure Repair #1 (closures)**—stopping a compounding 4%/yr revenue bleed across every shop will remove a chunk of the Year-2+ closures on its own, exposing only the *true* cash/buffer bugs underneath.
3. **Re-measure Repair #2 ("never mark down" & "6-week rule")**—right now, both tests are being graded inside a world where every shop is steadily losing sellable relevance; fixing that leak prevents you from tuning rules to compensate for a dying demand curve.

*Quick check before finalizing:* verify whether the unlucky town's **7%** was just an extreme roll of the same bug (like losing a key brand or culling more styles)—and make sure the **Year 2–4 "flat sales" gate** fails on a persistent 4%/yr decline across 15/15 shops rather than treating it as acceptable noise.

---

## Which of the two it is: both

From the 15 older shops of [21-shrinking-sales.md](21-shrinking-sales.md) that were open for four years. Styles are those with a pair in the shop, so old leftovers count.

| | Shops | Wanted shoe there in no size, of 100 visits | Sales, year 4 against year 1, mean |
| --- | ---: | ---: | ---: |
| A. Kept nine tenths of their styles or more | 8 | 1.5 to 2.9 | 0.91 |
| B. Fewer styles than that | 7 | 3.4 to 10.1 | 0.69 |

- **Survivors look better than they are.** Of five older shops that closed in year three or four, sales of their last full years against the year before were 0.67, 1.13, 0.38, 0.69 and 0.74, and 0.81. Ishnoor said so before we looked.
- **The unlucky town is the same fault, only larger, and more.** Three of its four open shops are in the table above with shelves that empty, and the fourth grew its range and still lost half.

## The first mend: `moves_on`

[MOVES-ON.md](../world/MOVES-ON.md). Off until judged. **Written before it was run, 2 January, 15:47 IST:**

- The same 33 places with it, beside the run without it, and 16 places in eight fresh towns with and without it, four years each.
- **It works if** in shops that keep their styles the row above no longer rises by more than a fifth.
- **It is wrong if** shops of group B stop losing people too, for then it hides the second cause, or if sales of all shops jump by more than 5% in year one.
- Beside it, and after it, both mends of this page together (`moves_on` and `old_street`) on the eight fresh towns.
- Sales that still fall by more than 2% a year after it count as not mended. 4% in every shop is no noise.

## What came out of the first repair (2 January, 17:20 IST, `f6b07ebc`, computed once)

Same 30 places, four years. 15 older shops were open to the end both times. Sales against the first year, middle shop:

| | Year 2 | Year 3 | Year 4 | Older shops closed, of 24 |
| --- | ---: | ---: | ---: | ---: |
| Without | 0.87 | 0.78 | 0.83 | 9 |
| With `moves_on` | 0.86 | 0.77 | 0.80 | 9 |

- **`moves_on` does what it says and does not mend the sales.** People who want a shoe that is not there: 2.0 to 3.7 of 100 visits over the years without it, 1.4 to 1.5 with it. First-year sales are the same (0.999). By the line above, sales that fall by more than 2 of 100 a year are not mended.
- **Nearly all of it is one step after the first year.** With the two open shops of the fresh towns and a third that closed without it: 17 of 18 older shops sell less in year two, by 17 of 100 in the middle. After that 10 and 11 of 18 fall, and the rest hold or grow. But the mean still falls by 6 and 13 of 100, because a few shops collapse.
- **`old_street`** changed only one of six older shops of the fresh towns, because nothing happens in most streets. Ten places are too few to judge it.

**Three suspicions that did not hold:**

1. Owners drop shoes that are wanted, because they were sold out. Mostly not: 87 of 100 dropped ones were little wanted.
2. Every shoe is new on the first day and then ages. Not the cause: with nothing dropped and nothing sold out, wishes for each visit are 1.00, 0.97, 1.01 and 0.99 over four years (18 older shops, by the rules alone).
3. People who were let down stop coming. No: 1.3 of 100 in every year.

**What is left.** Of 100 who would come, 33 ask in year one and 29 in year two. Since the wishes alone are flat, something that the shop does takes them away. Next suspicion, being measured: what a collection brings makes up for the shoes that go out of fashion (`keeps_up`), and nothing makes up for those that the owner lets go as well.

Scripts: `../rebuild/scripts/two_causes/`.

## Where the fall sits (2 January, 17:45 IST)

**Corrected:** I wrote above that wishes alone are level. That was the middle of 18 shops and too strong. In the shops that were compared they fall too.

13 older shops that stayed open four years (`moves_on` on, the larger ones left out), each split into what the rules alone would give and what the shop did. Logs of the change against the first year, so they add up, mean of the shops:

| | Year 2 | Year 3 | Year 4 |
| --- | ---: | ---: | ---: |
| Fewer people on the street (the world) | -0.08 | -0.06 | -0.02 |
| Fewer of them want anything (the world) | -0.05 | -0.08 | -0.14 |
| Visits, the shop's own doing | -0.01 | -0.01 | -0.01 |
| **Who asks, the shop's own doing** | **-0.05** | **-0.08** | **-0.11** |
| Who gets a pair, of those who ask | +0.01 | -0.02 | -0.12 |
| Price | -0.02 | -0.01 | -0.03 |
| Sales | -0.21 | -0.26 | -0.43 |

- **It is no single cause.** Year two is the street, the wishes and the shop, each about a part.
- **What grows year after year is the shop's own: fewer find anything to ask for.** In the middle shop it is -0.04, -0.07 and -0.11. That is the ratchet that Ishnoor named.
- The means of year four are pulled down by four shops that collapse (-0.8 to -1.4), one of them a shop in which nothing new ever comes (8311, place 0). The middle of sales is -0.28.
- `fills_gaps`, 9 shops in so far: no difference in sales. `older_range`: small, see OLDER-RANGE.md.

## Four repairs together (2 January, 18:50 IST, `4540555d`, computed once)

`moves_on`, `old_street`, `fills_gaps` and `older_range` on the same 30 places, against `moves_on` alone. 14 older shops were open to the end both times, 8 and 9 of 24 closed.

| Sales against year one | Year 2 | Year 3 | Year 4 |
| --- | ---: | ---: | ---: |
| `moves_on` alone, middle shop | 0.86 | 0.78 | 0.84 |
| All four, middle shop | 0.91 | 0.75 | 0.62 |
| Each shop's street divided out: alone, middle and mean | 0.87, 0.86 | 0.94, 0.88 | 0.84, 0.80 |
| The same, all four | 0.87, 0.89 | 0.93, 0.89 | 0.73, 0.79 |

**They do not mend it.** With `old_street` these 14 shops happen to draw streets that fall, to 0.88 of the people in year four, where 3,000 and 4,000 streets stay at 1.00. So year four looks worse, and that is luck. Without the street the two are alike. Whoever compares sales with `old_street` on has to divide each shop's street out (`two_causes/str2.py`), as with `drift`.

Next: `season_ends` (SEASON-ENDS.md), on the same places.

## Taking things away instead of adding them (2 January, 20:25 IST, `4a569943`, computed once)

The same 30 places with `moves_on`, four years. 13 older shops open to the end in all three:

| Sales against year one, middle and mean | Year 2 | Year 3 | Year 4 | Older shops closed, of 24 | New ones, of 6 |
| --- | ---: | ---: | ---: | ---: | ---: |
| As it is | 0.86, 0.83 | 0.77, 0.84 | 0.87, 0.79 | 9 | 5 |
| Five million dollars more in the bank | 0.86, 0.83 | 0.77, 0.84 | 0.87, 0.81 | 7 | 0 |
| The six-week buyer orders | 0.91, 0.84 | 0.88, 0.87 | 0.79, 0.81 | 10 | 5 |

**Neither money nor how the owner orders stops the fall.** Most shops end near the same place in all three (0.28, 0.28, 0.25 and 1.50, 1.50, 1.47). Money does decide whether new openings live.

**And the world alone does not fall.** 63 older shops of fresh seeds (9801 to 9845), no shop run, against year one, mean of the shops:

| | Year 2 | Year 3 | Year 4 |
| --- | ---: | ---: | ---: |
| Visitors, all together | 1.01 | 1.05 | 1.07 |
| of that `lasting_loss` | 0.95 | 0.96 | 0.96 |
| of that the economy | 1.00 | 0.99 | 0.99 |
| of that the shops near by | 0.99 | 0.99 | 1.00 |
| Who asks, of those who come | 0.99 | 0.97 | 0.97 |

In the 13 shops of the 30 places that were split above, the same two parts took 0.08 and 0.05 off in year two. **So a good part of the fall that I have been trying to mend is the luck of 30 places that I looked at again and again.** What the shop itself loses is there too (who asks: -0.05, -0.08, -0.11), and it is the same under any buyer.

**Running:** one older shop from each of the towns 9801 to 9845 (small ones), `moves_on` and `old_street`. Each shop's world is then divided out, by year. Only what is left is a leak.

## Fresh small shops over four years (2 January, 21:00 IST, `4a569943`, computed once)

One shop from each of the towns 9801 to 9845, `moves_on` and `old_street`. Only shops that open with at most 3,500 pairs were run, so **these are small shops and not all shops.** 31 ran, 29 of them older.

**Sales against year one, each shop's own world divided out** (`fresh.py`, `fresh2.py`):

| | Year 2 | Year 3 | Year 4 |
| --- | ---: | ---: | ---: |
| Every older shop open all that year, how many | 17 | 13 | 10 |
| mean | 0.83 | 0.85 | 0.91 |
| middle | 0.90 | 0.84 | 0.89 |

The 10 that stay open to the end, with the range of 95 of 100 redraws: 0.92 [0.86, 0.99], 0.85 [0.74, 0.96], 0.91 [0.81, 1.01]. In them who asks is at 0.96, 0.91 and 0.93, visits at 0.97, 0.96 and 0.96, and dollars per ask at 0.99, 0.97 and 1.03. **So there is a leak, a step of 10 to 15 of 100 after year one that does not grow after that, and it is in who asks and who comes.** Before dividing, sales are at 0.93, 0.93 and 1.01.

**The closings are the larger fault here.** Of 29 older shops 6, 6, 4 and 3 closed in years one to four: 10 are left, about 23 of 100 a year. Ishnoor's middles are 10 to 12 in years two to five and 5 to 8 for older shops. The 30 places before had about 11 a year (9 of 24), with shops of up to 5,000 pairs.

**Who closes:** the 13 that closed in years two to four sold 228 thousand dollars in year one in the middle, the 10 that stayed 702 thousand. Of each 100 dollars sold the goods cost them 49 against 41. Half a year of bills of eight shops (`books.py`): two of the four that closed pay 28 of 100 for wages, and two take 23 and 28 for the owner. Four shops are too few to say which of these it is.

**Not known:** whether small shops really close this much more often. No number of Ishnoor's is by size.
