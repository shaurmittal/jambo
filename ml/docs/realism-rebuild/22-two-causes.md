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
