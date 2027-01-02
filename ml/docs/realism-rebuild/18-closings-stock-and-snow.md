# Closings, stock and snow: what Ishnoor sent on 2 January 2027, as given

The first part is a reading of our three open faults with three tests to tell them apart, and **a guess until the tests are done** (`19-three-tests.md`). The second is how often a winter has no snow. Numbers are middles of ranges. The published figures were not opened by us.

---

These three findings almost certainly aren't three separate bugs—they are one connected feedback loop showing up on three different dials:

> Stock slowly piles up past sellable need → cash drains into sitting cardboard → lazy cash-saving rules accidentally win → opening buffers mask Year 1, then trigger a closure wave in Year 2+.

Here is what is real vs. broken in each one, and how to confirm the exact culprit fast.

1. Why closures hit 17–30%/yr (older) and flip upside down (new)
In real U.S. data, closures peak early and decay smoothly for a decade—they never jump after Year 1:

* Retail Trade (BLS through Mar 2026): 84.5% survive Year 1 (15.5% exit), 55.2% survive Year 5 (averaging ~10.1%/yr exit across Years 2–5), and 43.5% survive Year 10 (averaging ~4.7%/yr exit across Years 6–10).
* All-industry annual conditional exit (BLS BED, Mar 2015 cohort): Drops steadily from 20.4% (Year 1) → 13.2% (Year 2) → 11.1% (Year 3) → 9.8% (Year 4) → 9.5% (Year 5) → 6.1%–7.6%/yr (Years 6–10).

Why your curve is upside down (too calm in Year 1, brutal in Year 2+):
A low Year-1 death rate paired with 17–30%/yr afterward almost always means every shop spawns with a generous opening buffer (clean cash, fresh balanced size runs, zero aged deadstock, zero past-due payables) that disguises a negative steady-state cash flow:

* During Year 1, rent, payroll, and owner draws are cushioned by Day-1 working capital—so almost nobody dies.
* By Months 12–24, even a small recurring leak (rising stock eating cash, fixed owner draws during slow months, rent/cost escalations without MSRP updates, or unrecovered defects/shrink) exhausts the buffer across both new and older shops simultaneously, producing that 17–30%/yr crash.
* Notice Symptom #3 confirms the leak isn't just expenses—it's capital migrating from the bank account onto the backroom shelf. Every extra week of stock paid for in cash directly shrinks the survival runway.

2. Lazy strategies winning: fault in the world, or truth about average owners?
Mostly a fault in the world—with a real owner-mistake wrinkle mixed in.

A. `"Simple 6-week buying rule"` beating the owner → Simulator fault (or bloated owner)

* Why 6 weeks isn't real-world optimal: Six weeks of supply equals ~8.7 inventory turns/year (`52 ÷ 6`). Even online-only shoe retail typically turns 4–6×/yr (61–91 days), and brick-and-mortar family/casual shoe stores sit at 2.5–3.5×/yr (104–146 days, or ~15–21 weeks). Running a real physical multi-size shoe shop on just 6 weeks of stock would starve size runs and lose huge revenue to walkouts.
* Why it's winning in your sim anyway (two possible reasons):
   1. It's acting as an accidental inventory brake: If your owner policy lets stock creep past 21+ weeks, cash slowly suffocates the shop. A hard 6-week cap beats the owner not because 6 weeks is smart retail, but because under-buying stops the cash bleed faster than over-buying feeds it.
   2. Stockouts & supply friction are too forgiving: If keeping only 6 weeks of stock doesn't wreck sales (short/reliable lead times, easy single-pair refills, no prebook deadlines, or generous customer substitution), there's no downside to running artificially lean.

B. `"Never mark down"` beating the owner → Mostly a world fault (+ one real caveat)

* Why it's a world fault: In real apparel/footwear retail, carrying stock costs roughly 25%–35%/yr of inventory value (capital cost, storage, service, damage, and seasonal obsolescence). If never marking down still wins while your stock is simultaneously creeping upward, then dead shoes in your world almost certainly face too little penalty: low/no carrying cost, no hard shelf/backroom cap blocking new winners, no salvage cliff (10–30% liquidation) at season end, or lingering off-season demand that eventually clears old shoes at full price.
* The narrow real-world truth: In reality, an average owner can lose to "never mark down" if they mark down wrongly—discounting active carryover styles or full core runs too early, cutting price without enough demand lift to recover cash, or taking repeated tiny 10–15% cuts that give up margin without actually clearing space. Test whether the owner is losing because markdowns are broken in the world, or because the owner's markdown trigger is clumsy.

3. Stock at ~21 weeks and creeping up: the level is okay—the creep is the bug
First, recalibrate that number: 21 weeks (147 days ≈ 2.48 turns/yr) sits right at the upper edge of normal independent footwear—not wildly broken on its own. Published ranges put family/casual shoe stores at 104–146 days (~15–21 weeks) and boutique/luxury at 122–183 days (~17–26 weeks), and U.S. public footwear companies span 2.4–4.6× (79–150 days) to 1.75–3.74× (~98–209 days).

The actual red flag is that it creeps up slowly over the years. Steady-state stores oscillate seasonally (high after spring/fall prebooks, lean after August/December clearance) but stay flat year-over-year. Persistent upward creep means pairs enter faster than they ever exit, which happens via five classic simulator ratchets:

1. Orphan fringe buildup with no exit valve: Every cycle leaves 1–3 slow/fringe sizes behind. Without realistic clearance, bulk liquidation, or donation write-offs, dead pairs stack up indefinitely—looking like "21 weeks of stock" while sellable core stock quietly shrinks.
2. Minimums & case-pack rounding up: Rounding every reorder up to a 6–12 pair pack (especially on styles selling <1 pair/month) injects surplus units every single replenishment cycle.
3. Zero physical backroom cap (`max_boxes`): Nothing physically forces the owner to stop ordering when shelves and storage are full.
4. In-transit or broken-size blind spots: Buying against `on_hand` without subtracting `on_order` (double-ordering late prebooks/fill-ins), or reordering a whole style whenever one core size empties while ignoring 8 dead pairs already sitting there.
5. No annual stock-age pruning: Real owners discontinue dead styles every season; if the owner keeps replenishing a growing SKU list without culling losers, total units drift up forever.

3 Fast Tests to Prove the Exact Cause Today

1. Split the creeping 21 weeks into two buckets over Time (Month 6 → 12 → 24 → 36): Print `fresh / core-size units` vs. `aged >180 days or broken-run fringe units`.
   * If aged/fringe climbs while core shrinks → one-way deadstock ratchet (missing exit valve + bad markdown/culling logic).
   * If both climb → systematic overbuying (case-pack rounding, missing `on_order` subtraction, or prebook inflation).
2. Compare the `6-week rule` directly against the `owner` on 4 numbers: `lost_sales_%` | `avg_weeks_on_hand` | `total_cash_tied_in_stock` | `closure_rate`.
   * If the 6-week rule has huge lost sales and still wins → over-buying / cash drain from inventory creep is killing the owner.
   * If the 6-week rule has normal/low lost sales → your lead times, MOQs, and size-run penalties are far too gentle.
3. Run the Equity Conservation Check on closing shops (Day 1 → Closure): For a sample of 10 dead shops, compare starting vs. ending `cash + inventory_at_cost − payables − debt` and list cumulative totals for `gross_profit`, `rent`, `payroll`, `owner_draw`, `carrying_cost`, and `markdown_loss`. You'll instantly see whether shops are dying operationally (expenses > gross profit) or dying illiquid (profitable on paper, broke in cash because working capital slowly turned into 25+ weeks of aging boxes).


for the snow, 


It depends sharply on which threshold—and which part of Ontario—you mean:

* Virtually no snow falling before January (like late 2026): Less than 1 in 10—historically closer to a 1-in-30 to 1-in-45 extreme at Toronto Pearson (though warming plus strong El Niño winters nudge the odds up).
* Almost no snow on the ground by late December ("green/brown Christmas"): 3 to 6 in 10 across Southern Ontario—and ~1 in 10 or less in Northern Ontario.

(Note: Environment and Climate Change Canada tracks full-season totals and Christmas Day snow cover rather than an exact "under X cm before Jan 1" province-wide rate, so the two sections below use those verified baselines directly.)

1. Truly snowless (or near-zero) Oct–Dec is very rare

In Toronto Pearson's record (averaging ~24 cm in a typical December), almost-zero accumulation before January has occurred only a handful of times:

* 2026 (0.0 cm measurable): First December at Toronto Pearson with zero measurable snow (≥0.2 cm; only trace flurries that melted on contact) since observations began in 1940, and the longest wait into winter since 1937. Even inland Kitchener-Waterloo logged just 4.0 cm total across Sep–Dec 2026, compared with 97.0 cm the year before.
* 2006 (1.6 cm total): Second-lowest pre-January total in Toronto's record—0 cm in October and November, and 1.6 cm in December.
* 2015 (3.2 cm in December): Very strong El Niño year (the whole winter only hit 44.6 cm at Pearson).
* 2012 (late start): Previous record for latest first measurable snow at Pearson—nothing until December 20 (1.4 cm).
* Snowless November alone: Far more common—Toronto recorded 0.0 cm in November in 10 of 88 years (1937–2025), and 2026 made it 11 of 89 (~1.2 in 10).

2. Bare ground heading into late December is common (out of 10 winters)
Environment and Climate Change Canada defines a "white Christmas" as at least 2 cm of snow on the ground at 7 a.m. on Dec 25. Converting its 2000–2024 dataset shows how often cities have virtually no snowpack (<2 cm) heading into the final week of December (compared with 1961–1985):

Ontario CityNo Snowpack on Dec 25 (2000–2024)Approx. Out of 10 WintersEarlier Era (1961–1985)Toronto (GTA / Pearson)60%6 in 1032%Toronto City56%5.5 in 1044%London48%5 in 1020%Hamilton44%4.5 in 1032%Kitchener-Waterloo36%3.5–4 in 1024%Barrie28%3 in 1024%Ottawa28%3 in 1016%Sudbury12%1 in 100%Thunder Bay8%<1 in 100%
The jump is clear—for example, Ottawa stayed green in 4 of the 11 Christmases from 2016 to 2026 (2019, 2020, 2023, 2026). Strong El Niño winters also lean milder overall: at Pearson, 6 of the 7 strong El Niño winters out of 75 recorded years had below-average snowfall (averaging 76.7 cm vs. 105.0 cm normally).

For your simulator: If you're setting the odds for Southern Ontario (Toronto/Waterloo), use ~0.3 to 0.5 in 10 for a freak 2026/2006-style virtually zero snow before Jan 1 regime, ~4 to 6 in 10 for bare ground / very light snow through late December (higher in Toronto than Waterloo), and normal-to-heavy early snow the rest of the time.
