# Register part 03: what is wanted (product demand)

Prefix in this part: **DEM** (why one item is wanted more than another, and how that changes with age, season, fashion and the economy).

How to read an entry is in `00-README.md`. File paths are under `ml/src/jambo_ml/simulate/`. Who the customers are is in part 02 (CUST). What a shop stocks and what it costs is in part 04.

---

## The short version

Every item on a shop's list has a **weight** for each day: a number that says how wanted it is beside the other items in the same size. A customer's first choice is drawn by weight (CUST-004).

The weight of an item on a day is these things multiplied together:

| Factor | What it is | Entry |
| --- | --- | --- |
| Appeal | A fixed number for the style in that colour | DEM-002, DEM-003 |
| Life-shape | How the appeal moves with the item's age or the time of year | DEM-005 to DEM-009 |
| Trend | A fashion that lifts or sinks one group of styles for a few weeks | DEM-011 |
| Price mood | A regional mood that favours cheaper or dearer items for some months | DEM-010 |
| In or out of season | For styles that are not "core": full strength in a season, a fraction outside | DEM-012 |
| Size lean | Some styles sell their small or large sizes better | DEM-015 |
| Stopped | A shoe the supplier no longer makes fades | DEM-016 |
| Discount | Money off, in shops whose customers respond | CUST-007 |

One fact matters more than any single factor. **All of these only move wishes from one item to another. None of them changes how many people want to buy** (DEM-014). The only things that change the number of buyers are footfall, discounts and the size of the range (DEM-013).

---

### DEM-001 · A product is a style, a colour and a size, and nothing more

- **Assumes:** An item is fully described by a style number, a colour label, a size, a cost, a price, a supplier and a launch day.
- **How it works:** Styles are numbered "style-0", "style-1" and so on, separately in every shop. Each style has one to three colours. Each colour comes in the shop's sizes, some of which the shop leaves out. A search of the code finds no "category", "gender", "women" or "kids". "Brand" appears only as another word for the supplier's price list.
- **Numbers:** In the 128 shops: 16 to 297 styles on day one (middle 88), and 210 to 7,430 items counting every colour and size (middle 1,240).
- **Variation:** By shop.
- **Over time:** New styles arrive in collections (part 04). Nothing about an existing item changes except its price.
- **Basis:** Structural.
- **Where:** `world/catalog.py` · `Variant`, `_style_rows`.
- **Example:** A shop's boots, sandals, trainers and slippers are all just "styles". The program cannot tell a winter boot from a flip-flop.
- **May be unrealistic:** Real demand is organised by kind of product: boots sell in autumn, sandals in spring, school shoes in August, and a customer for one is not a customer for another.
- **Cannot represent:** Product categories, men's and women's, materials, heel heights, price tiers as a customer sees them, a brand's pull on customers.
- **If wrong, affects:** Category-level forecasts and buying plans, "you are light on boots" style advice, and any model feature built on product type.
- **Validate:** High.
- **Ask:** "How do you think about your range: by brand, by category, by season? What share of sales is each?"
- **Status:** Absent (product kinds). Active (the bare item).

### DEM-002 · Every style in a colour has one fixed "appeal"

- **Assumes:** How wanted an item is, at heart, is a single number that never changes. A few items are wanted many times more than most.
- **How it works:** One number is drawn per style and colour. All its sizes share it. The draw is "log-normal": most values are near 1, a few are large, and none is outside a floor and a ceiling.
- **Numbers:** Middle value 1. With the standard spread, one item in ten is above 4.1 and one in ten is below 0.24, so the best tenth is wanted about 17 times as much as the worst tenth. Floor 0.05, ceiling 15 (before the shop's own stretch, DEM-003).
- **Variation:** By item. Not linked to price, cost, supplier, colour or size.
- **Over time:** Never changes.
- **Basis:** Engineering judgement. The file's heading says "Experimental scenarios only".
- **Where:** `world/lifecycle.py` · `lifecycle`.
- **Example:** In a size with 60 items, three or four of them take a large share of all wishes and twenty take almost none.
- **May be unrealistic:** That appeal has nothing to do with price or brand. In a real shop the best sellers are usually known names at familiar prices.
- **Cannot represent:** A style that is good value, a brand customers trust, a style that is wanted because it is new this year.
- **If wrong, affects:** How concentrated sales are, and so how much of the range is "dead": the core of any range-pruning advice.
- **Validate:** High.
- **Ask:** "What share of your pairs sold comes from your top 20% of styles?"
- **Status:** Active.

### DEM-003 · Each shop has its own degree of inequality between styles

- **Assumes:** In some shops sales are spread fairly evenly over the range. In others a few styles carry everything.
- **How it works:** One number per shop ("appeal spread") stretches or squeezes every item's appeal. The best style stays the best.
- **Numbers:** Drawn evenly between 0.4 and 1.8 (the standard is 1.1; middle of the 128 shops 1.1). At 0.4, the best tenth of items is wanted about 3 times as much as the worst tenth. At 1.8 it is about 100 times.
- **Variation:** By shop.
- **Over time:** Never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/demand_habits.py` (`appeal_spread`); `world/lifecycle.py` · `lifecycle` (the `spread` argument).
- **Example:** Two shops with the same 100 styles. In one the top style sells 3 pairs for every 1 of an average style. In the other it sells 30.
- **May be unrealistic:** Nothing obvious about the range itself. Which end real shops sit at is unknown.
- **Cannot represent:** Inequality that changes with the season (one hero product in winter).
- **If wrong, affects:** The same as DEM-002.
- **Validate:** Medium.
- **Ask:** (Covered by the question in DEM-002.)
- **Status:** Active.

### DEM-004 · Two colours of the same style are strangers to each other

- **Assumes:** The black and the tan version of one shoe have unrelated appeal and unrelated life stories.
- **How it works:** Appeal, life-shape, pace and peak day are all drawn per style *and colour*. Only two things are shared by the colours of a style: which fashion group it belongs to (DEM-011), and most of its size lean (DEM-015). Cost, price and supplier are also per style.
- **Numbers:** None of its own.
- **Variation:** By item.
- **Over time:** Never changes.
- **Basis:** Structural.
- **Where:** `world/lifecycle.py` · `lifecycle` (the random stream is named by store, style and colour).
- **Example:** The black version can be a steady seller that never ages while the tan version of the same shoe is a fad that dies in six weeks and the white one peaks every November.
- **May be unrealistic:** Colours of a style usually rise and fall together, with black or white as the dependable one.
- **Cannot represent:** A style that is hot in every colour. A "core colour" and "fashion colours" of the same style.
- **If wrong, affects:** Any model that pools evidence across colours of a style to predict a new colour. In the simulator that pooling is worthless by construction; in reality it is one of the most useful signals.
- **Validate:** High.
- **Ask:** "When a style sells well in black, does it sell well in the other colours too?"
- **Status:** Active.

### DEM-005 · Every item follows one of four life stories

- **Assumes:** An item is "basic", a "fad", a "slow starter" or "seasonal". The shop decides the mix.
- **How it works:** Each shop draws one of five mixes. Each style and colour then draws its shape from the mix.
- **Numbers:** Five mixes, each equally likely: all four shapes equal (25% each), or one shape at 70% and the other three at 10% each.
- **Variation:** By shop (the mix) and by item (the shape). Not linked to price or to anything else about the item.
- **Over time:** An item's shape never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/product.py` · `product_rules` (`mix`); `world/lifecycle.py` · `product_lifecycle`.
- **Example:** A "fad-heavy" shop has 70% of its range losing appeal within weeks of arriving. A "basic-heavy" shop has 70% of its range selling at the same strength for ever.
- **May be unrealistic:** That a whole shop is 70% fads, or 70% slow starters.
- **Cannot represent:** A shape that depends on the kind of product (a classic work boot is basic, a fashion trainer is a fad).
- **If wrong, affects:** How fast stock goes stale, and so the timing of markdowns and the risk of deep buys.
- **Validate:** Medium.
- **Ask:** "Of ten new styles you bring in, how many sell steadily for a year, how many burn out in weeks, and how many take time to get going?"
- **Status:** Active.

### DEM-006 · A "basic" item never ages

- **Assumes:** A basic item is wanted exactly as much on its 500th day as on its first.
- **How it works:** Its weight is its appeal, with no change for age or time of year.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes (trends, price mood and season windows still apply).
- **Basis:** Engineering judgement.
- **Where:** `world/lifecycle.py` · `Lifecycle.weight` (the last line).
- **Example:** A plain black school shoe drawn as "basic" and not "core" (DEM-012) still gets a selling season. One drawn as basic and core sells at the same rate every week of the year.
- **May be unrealistic:** Even evergreen styles drift, and are replaced by the brand's next version.
- **Cannot represent:** Slow decline, a model update.
- **If wrong, affects:** Replenishment advice for staples.
- **Validate:** Low.
- **Ask:** "Do your evergreen styles sell at the same rate year after year?"
- **Status:** Active.

### DEM-007 · A "fad" starts high and halves again and again

- **Assumes:** A fad is at its most wanted on the day it goes on sale, loses half of its extra appeal every few weeks, and ends on a low floor where it stays.
- **How it works:** Weight = appeal × (floor + boost × ½^(age ÷ half-time)). Age is counted from the launch day.
- **Numbers:** Half-time: 7 to 90 days per item, times the shop's pace of 0.5 to 2 (DEM-021). Boost: 1.2 to 6 per shop (middle of the 128 shops 2.56). Floor: 0.01 to 0.25 per shop.
- **Variation:** By item (half-time) and by shop (boost, floor, pace).
- **Over time:** Falls all the time.
- **Basis:** Engineering judgement.
- **Where:** `world/lifecycle.py` · `Lifecycle.weight`; `world/demand_habits.py` (`fad_boost`, `fad_floor`).
- **Example:** Boost 3, floor 0.04, half-time 30 days. On day one the item is wanted 3.04 times its appeal. After 30 days, 1.54 times. After 90 days, 0.42 times. After a year, 0.04 times, for ever.
- **May be unrealistic:** No fad builds: it is strongest at the very start, before anyone has seen it. A fad never comes back.
- **Cannot represent:** A style that takes off after a few weeks through word of mouth, then crashes.
- **If wrong, affects:** First-order depth and how fast to mark down.
- **Validate:** Medium.
- **Ask:** "When a style is hot, does it sell fastest in its first week or does it build?"
- **Status:** Active.

### DEM-008 · A "slow starter" grows to its full strength

- **Assumes:** Some items begin at a fraction of their appeal and climb towards it.
- **How it works:** Weight = appeal × (start + (1 − start) × (1 − e^(−age ÷ scale))).
- **Numbers:** Start: 2% to 50% of full appeal, per shop. Scale: 7 to 90 days per item, times the shop's pace. After one "scale" it has made up 63% of the gap, and after three, 95%.
- **Variation:** By item and by shop.
- **Over time:** Rises, then stays at full appeal for ever.
- **Basis:** Engineering judgement.
- **Where:** `world/lifecycle.py` · `Lifecycle.weight`; `world/demand_habits.py` (`slow_start`).
- **Example:** Start 8%, scale 45 days. On day one it is wanted at 8% of its appeal. After 45 days at 66%. After 135 days at 95%.
- **May be unrealistic:** That it then never declines.
- **Cannot represent:** Rise and fall in one item.
- **If wrong, affects:** The risk of dropping a new style too early.
- **Validate:** Low.
- **Ask:** (Covered by the question in DEM-005.)
- **Status:** Active.

### DEM-009 · A "seasonal" item rises and falls once a year, peaking on a random day

- **Assumes:** A seasonal item follows one smooth wave a year. Its best day of the year is drawn at random, separately for every item.
- **How it works:** Weight = appeal × (1 + swing × cosine of the distance from its peak day). Six months from the peak it is at its lowest.
- **Numbers:** Peak day: any day of the year, equally likely, per style and colour. Swing: 0.4 to 0.97 per shop (middle of the 128 shops 0.69). At swing 0.69 an item is wanted 1.69 times its appeal at the peak and 0.31 times at the trough.
- **Variation:** By item (peak day) and shop (swing).
- **Over time:** Repeats every year.
- **Basis:** Engineering judgement.
- **Where:** `world/lifecycle.py` · `lifecycle` (`rng.randint(1, 365)`), `Lifecycle.weight`.
- **Example:** In one shop, seasonal items peak in a scatter across the year: one on 3 February, one on 19 May, one on 30 August. There is no "winter range" that peaks together.
- **May be unrealistic:** Real seasons are shared: boots peak together in autumn, sandals together in early summer, and the weather moves them. Here a shop's seasonal items cancel each other out across the year, and the weather has no effect on what is wanted (ENV-001).
- **Cannot represent:** A cold snap selling boots. A late spring delaying sandals. A whole category in or out of season. Seasons that fall at different times in Vancouver and Los Angeles for a climatic reason.
- **If wrong, affects:** Seasonal buying and markdown timing, which are the largest decisions an owner makes. A model trained here learns each item's season one at a time and cannot learn "it is boot season".
- **Validate:** High.
- **Ask:** "Which months sell which kinds of product for you? How much does an early or late winter move that?"
- **Status:** Active.

### DEM-010 · A regional "price mood" favours cheaper or dearer items for months at a time

- **Assumes:** For stretches of one and a half to six months, all shops in a region share a mood in which customers lean towards cheaper items, or towards dearer ones, or neither.
- **How it works:** Each stretch draws a "pressure" number. Each item's weight is multiplied by (its full price ÷ $100) to the power of minus the pressure. Positive pressure helps cheap items. It uses the item's full list price, in the shop's own currency with no conversion (SHOP-003). It moves wishes between items and does not change how many people buy (DEM-014).
- **Numbers:** A stretch lasts 45 to 180 days, shorter ones likelier. In 40% of stretches the pressure is 0. In 60% it is drawn evenly between −0.5 and 1.0. At pressure 1.0, a $50 item is wanted twice as much and a $200 item half as much. At −0.5, a $200 item is wanted 1.41 times as much and a $50 item 0.71 times.
- **Variation:** By region and stretch. A region is a time zone setting: Toronto, New York, Los Angeles and Vancouver are four separate regions, although Toronto and New York share a clock. Within one batch, all shops of a region share the mood. It applies in every shop.
- **Over time:** Changes with each stretch.
- **Basis:** Engineering judgement. The code calls it a "latent economic state". It is tied to no named cause.
- **Where:** `world/lifecycle.py` · `_drawn_market`, `market`, `weight`.
- **Example:** From March to June, every Vancouver shop in the batch sells more of its cheaper styles and fewer of its dear ones, for no reason anyone in the shop can see.
- **May be unrealistic:** A squeeze on customers' money would also reduce how many buy at all. Here the same number of people buy, just cheaper things.
- **Cannot represent:** A recession, inflation, a local employer closing, tax-refund season, pay days.
- **If wrong, affects:** Price-tier mix forecasts. Little else, because the total is untouched.
- **Validate:** Low.
- **Ask:** "In a tight year, do your customers trade down to cheaper styles, buy less often, or both?"
- **Status:** Active.

### DEM-011 · Fashion trends lift or sink one group of styles for a few weeks, in half the shops

- **Assumes:** For stretches of one to six weeks, one of eight groups of styles is "in" or "out" across a region. Which styles belong to which group is private to each shop.
- **How it works:** Each stretch draws a group number (1 of 8), a direction and a size. Each shop draws, per style, which group it is in. A style in the stretch's group has its weight multiplied by the trend's size, softened by the shop's own "trend pull". A shop whose product rules say "no trends" ignores all of it.
- **Numbers:** Stretch length 7 to 42 days, shorter likelier. Direction: no trend in half of stretches, up in a third, down in a sixth. Size: 1.5 to 8 times, smaller sizes likelier. Shop's trend pull: 0.2 to 1.3 (middle of the 128 shops 0.72); the multiplier is size to the power of pull. Trends are on in half of shops: 62 of the 128.
- **Variation:** By region, stretch, shop and style.
- **Over time:** Changes with each stretch.
- **Basis:** Engineering judgement ("OUR ASSUMPTIONS, from no real store").
- **Where:** `world/lifecycle.py` · `_drawn_market`, `_trend_group`, `trend_factor`; `world/product.py` · `product_rules` (`trends`); `world/demand_habits.py` (`trend_pull`).
- **Example:** A three-week trend of size 5 "up" for group 3. In a shop with pull 0.72, the one style in eight that the shop happened to file under group 3 is wanted 3.2 times as much for three weeks, then drops back overnight.
- **May be unrealistic:** The group is private to each shop, so "the region's trend" lifts unrelated styles in each shop. Nothing is shared but the timing. A trend starts and stops in a day and leaves nothing behind. Because style numbers are local, no two shops ever stock "the same shoe".
- **Cannot represent:** A named shoe going viral everywhere, a brand having a good year, a trend that builds over a season and lasts for two.
- **If wrong, affects:** Tests of whether a model can spot a trend early. Here a trend cannot be learned from another shop's sales.
- **Validate:** Medium.
- **Ask:** "When something gets hot, how long does it last, and do you hear about it from other shops or reps before you see it in your own sales?"
- **Status:** Active in some shops (62 of 128).

### DEM-012 · Styles are either "core" or have a selling season of three to seven months

- **Assumes:** About four styles in ten are core: wanted all year. Every other style is wanted at full strength only during its own season, and at a small fraction outside it.
- **How it works:** Each shop draws its share of core styles. Styles with a steady life-shape are more likely to be core. For every non-core item, a season of fixed length begins on the anniversary of its launch day. Inside the season the weight is unchanged. Outside, it fades over three weeks to a fraction, and returns over the three weeks before the next season. This sits on top of the life-shape (DEM-005). It moves wishes between styles and does not change how many people buy.
- **Numbers:** Core share: 10% to 80% of the opening range, likeliest 35% (middle of the 128 shops: 41% drawn, 43% of styles actually core). A style whose colours are all "basic" has 4 times the odds of being core of one whose colours are all fads or seasonal. Season length: 90 to 210 days, one number per shop (middle 141). Wanted outside the season: 3% to 30% of in-season, low values likelier (middle 11%). Fade: 21 days.
- **Variation:** By shop (share, season length, fraction) and by item (when its season starts).
- **Over time:** Repeats every year on the same dates.
- **Basis:** Founder: estimate for the 40% core share ("out of 10 styles, ~40% are core", Ishnoor, 28 Dec 2026). Engineering judgement for every other number.
- **Where:** `world/core_styles.py` · `core_rule`, `core_styles`, `season_begins`, `wanted_now`, `StyleSeasons.wishes`; `world/choice.py` · `prepare_kinds` (`wishes`).
- **Example:** A non-core style that went on sale on 1 March, in a shop with a 141-day season and an outside fraction of 11%. It is wanted at full strength from 1 March to 19 July. By 9 August it is at 11%, and it stays there until early February.
- **May be unrealistic:** An item's season starts on the day *that shop* put it on sale, whatever kind of product it is and whatever the time of year. Two shops in the same town can have "the same kind of shoe" in season at opposite ends of the year. For an item that also has the "seasonal" life-shape (DEM-009), the two seasons agree only if the item was on sale on the shop's first day. For one launched earlier or later, the yearly wave and the season window are unrelated and can pull against each other.
- **Cannot represent:** Shared seasons (winter, summer, back to school), a season set by the weather, carry-over stock that sells again next year because it is the right season for that kind of product.
- **If wrong, affects:** The whole question of what to do with seasonal stock at the end of its season: mark down, pack away or carry over.
- **Validate:** High.
- **Ask:** "When you bring in a seasonal style, how many months does it really sell for? What sells of it outside those months?"
- **Status:** Active.

### DEM-013 · A wider range makes more visitors want something, and a range never gets narrower

- **Assumes:** If there is more to choose from than on day one, a larger share of visitors want to buy, with diminishing returns. How strongly is a trait of the shop.
- **How it works:** For each size, the program adds up the fixed appeal of every item that has gone on sale by today, and divides by the same sum on day one. Call it `t`. The chance of buying is multiplied by `t ÷ (s + (1 − s) × t)`, where `s` is the shop's "range pull". The sum counts every item that has ever been launched. It does not look at stock, and an item the owner has dropped, sold out of or cleared still counts.
- **Numbers:** Range pull `s`: 0 to 0.6, drawn evenly (middle of the 128 shops 0.27). At `s` = 0 the range makes no difference.
- **Variation:** By shop.
- **Over time:** Only ever rises, each time a collection arrives. Checked for this audit on 12 of the audited shops (built, not run; `checks/check_range_pull.py`): by day 480 the launched range held 1.0 to 2.0 times the appeal of day one, and the share of visitors wanting to buy was 0% to 27% higher than on day one for this reason alone.
- **Basis:** Engineering judgement.
- **Where:** `world/choice.py` · `_pull`, `prepare_kinds`; `world/lifecycle.py` · `range_appeal`; `world/demand_habits.py` (`range_pull`).
- **Example:** Shop 7/1 opened with 121 styles and had launched 178 by day 480. Its range pull is 0.59. By the end, 27% more of its visitors want to buy than on day one, even if every one of the original 121 styles has sold out and been dropped.
- **May be unrealistic:** Customers are drawn by what is on the shelves, not by the list of everything the shop has ever sold. An owner who cuts the range to fewer, better styles cannot lose any buyers by it here. A shop with half-empty shelves loses none either.
- **Cannot represent:** The effect of a thin or broken-up shop floor on whether people buy. The gain from a fresh range, as distinct from a long one.
- **If wrong, affects:** Range-size advice (how many styles to carry) and range pruning. The simulator makes dropping styles free on the demand side.
- **Validate:** High.
- **Ask:** "If you cut your range by a third and kept the best sellers deep, would you expect to sell to fewer of the people who walk in?"
- **Status:** Active.

### DEM-014 · How good the goods are does not change how many people buy

- **Assumes:** The share of visitors who want to buy depends on the shop, its discounts and the length of its range. It does not depend on whether the range is fresh, in season or in fashion.
- **How it works:** Every factor in the table at the top multiplies individual weights. The chance of buying is the shop's conversion × (weights with discounts ÷ the same weights without) × range pull. Appeal, age, season, trend and price mood appear both above and below the line and cancel. Verified by reading `world/choice.py` · `prepare_kinds`.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Structural. The code says of the season windows that they "only move shoppers from one style to another".
- **Where:** `world/choice.py` · `prepare_kinds` (the `base` and `chance` lines).
- **Example:** A shop whose whole range is faded fads and out-of-season styles has exactly as many customers asking to buy as a shop full of this month's hits. They ask for the least-faded things.
- **May be unrealistic:** A stale range sells less in total. That is why owners bring in new stock.
- **Cannot represent:** A shop dying slowly because its range is tired. A shop lifted by one great season's buy.
- **If wrong, affects:** The value of newness and of buying well. In the simulator a good buyer wins by having the wanted item *in stock*, never by having more wanted items. That bounds what any buying advice can be shown to achieve here.
- **Validate:** High.
- **Ask:** "In a season when your buy was a bit off, did you sell fewer pairs overall, or the same number of different things?"
- **Status:** Active (it is how the program is built).

### DEM-015 · Some styles sell their small or their large sizes better

- **Assumes:** Each style tilts towards smaller or larger sizes compared with the shop's usual size mix. How strongly styles differ is a trait of the shop.
- **How it works:** Each style draws a tilt (mostly shared by its colours) plus a little noise per size. The item's weight is multiplied by e^(shop's strength × tilt for that size).
- **Numbers:** Shop's strength: 0 to 0.6, drawn evenly (middle of the 128 shops 0.30). A style's tilt has a typical size of 1 from one end of the size run to the middle. At strength 0.3 and a typical tilt, the largest size is wanted 1.35 times as much and the smallest 0.74 times.
- **Variation:** By shop and by style.
- **Over time:** Never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/lifecycle.py` · `_leans`, `size_lean`; `world/choice.py` · `prepare_kinds`; `world/demand_habits.py` (`size_lean`).
- **Example:** A chunky boot sells more 11s and 12s than the shop's average style, and a slim loafer more 6s and 7s.
- **May be unrealistic:** Nothing obvious. It is a separate mechanism from "runs small" (CUST-018), and the two are not linked.
- **Cannot represent:** A size pattern tied to a kind of product or a gender (there is none: DEM-001).
- **If wrong, affects:** Size-curve advice per style.
- **Validate:** Medium.
- **Ask:** "Do you order a different size run for different styles, or the same run for everything?"
- **Status:** Active.

### DEM-016 · A shoe its maker has stopped making fades from customers' minds

- **Assumes:** Once a supplier stops making an item, customers want it less and less, whether or not the shop still has pairs.
- **How it works:** Each item may have a hidden day on which its supplier stops it (part SUP). From that day its weight halves every so many days. The shop is not told.
- **Numbers:** Half-life 60 to 365 days, per supplier. How often items are stopped is in part SUP.
- **Variation:** By supplier and item.
- **Over time:** Falls after the stop day.
- **Basis:** Engineering judgement ("Nobody advertises it any more, and there is a newer one").
- **Where:** `world/supplier_stock.py` · `still_wanted`; `assembly.py` · `WorldDemand._wishes`.
- **Example:** A trainer is discontinued in May. With a half-life of 120 days, by September the shop's remaining pairs are wanted half as much, and the owner sees only that it has slowed down.
- **May be unrealistic:** A discontinued classic often sells *faster* ("last pairs"), and customers rarely know a model has been stopped.
- **Cannot represent:** A replacement model taking over the demand of the old one. Here the demand moves to the shop's other items at random.
- **If wrong, affects:** Clearance timing for discontinued lines.
- **Validate:** Low.
- **Ask:** "When a brand drops a style, do your last pairs sell slower, the same, or faster?"
- **Status:** Active.

### DEM-017 · A new item is wanted from the minute it goes on sale

- **Assumes:** Customers want a new arrival at its full weight on its first day. Nobody needs to hear about it first, and nobody wants it before it is launched.
- **How it works:** An item joins every customer's list on its launch day and is absent the day before. Only the "slow starter" shape builds up. The launch day is fixed by the calendar of collections, whether or not the stock has arrived: an item whose first box is late is asked for from its launch day and counted as missed.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Not applicable.
- **Basis:** Structural.
- **Where:** `world/choice.py` · `prepare_kinds` (`if v.launch > day: continue`).
- **Example:** A new collection "launches" on 15 April. The boxes come on 22 April. For a week, customers ask for styles the shop has never had, and each is a missed first wish (softened in shops where customers choose from the wall, CUST-019).
- **May be unrealistic:** Customers cannot want a shoe they have never seen in a shop that has never had it, unless the brand advertises it. That would be demand at brand level, which does not exist here (DEM-011).
- **Cannot represent:** A launch date set by a brand with its own marketing, pre-orders, queues on release day.
- **If wrong, affects:** Missed-demand counts around every collection, and the judged cost of late deliveries.
- **Validate:** Medium.
- **Ask:** "Do customers ask for new-season styles before you have them in?"
- **Status:** Active.

### DEM-018 · Part of the opening range has already been on sale for up to six months

- **Assumes:** On day one, a third of the shop's items (other than the first style) count as having launched some time in the previous 180 days.
- **How it works:** Each colour of each style draws a launch offset: on the first day, or 1 to 180 days before it, or (without "steady start") 1 to 60 days after it. With steady start on, as in the audited set, the "after" ones are moved to the first day. An item launched before the run has already aged by that much: a fad is part-way down, and a season window has part-run.
- **Numbers:** A third on the first day, a third up to 180 days earlier, a third on the first day by the steady-start rule.
- **Variation:** By item.
- **Over time:** Not applicable.
- **Basis:** Engineering judgement.
- **Where:** `world/catalog.py` · `_style_rows` (`offset`).
- **Example:** A shop "opens" the simulation with some fads already six weeks old and some season windows half over.
- **May be unrealistic:** No item is older than six months on day one, so no shop starts with truly old stock, although the audited set contains shops said to have existed for years.
- **Cannot represent:** Aged stock on day one, last year's leftovers.
- **If wrong, affects:** Dead-stock and markdown behaviour in the first months of every shop. The first 90 days are not scored (RUN-018), which hides part of this.
- **Validate:** Medium.
- **Ask:** "On any given day, what share of your stock is more than a year old?"
- **Status:** Active.

### DEM-019 · Weather, holidays and the trading seasons do not change what is wanted

- **Assumes:** The outside world changes how many people come, and never which product they want.
- **How it works:** Weather, public holidays, the five trading seasons, shocks and the shop's good and bad spells (part 01, ENV) all act on footfall. None of them is an input to any item's weight.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Structural. Verified: `world/lifecycle.py` · `weight` takes the item, the day and the regional market only.
- **Where:** `world/lifecycle.py` · `weight`; `assembly.py` · `WorldDemand._traffic` against `_prepare`.
- **Example:** In the week before Christmas more people come in. They want the same mix of items as in any other week. In back-to-school weeks nobody wants school shoes more than usual, because there are no school shoes.
- **May be unrealistic:** The seasons of the trade are seasons *of particular products*.
- **Cannot represent:** Rain selling wellingtons, Christmas selling slippers, August selling school shoes.
- **If wrong, affects:** Seasonal buying, event planning and weather-aware advice.
- **Validate:** High.
- **Ask:** "Name three products whose sales you can predict from the calendar or the weather."
- **Status:** Absent.

### DEM-020 · No two shops sell the same product

- **Assumes:** Every shop's styles are its own. Nothing about an item in one shop says anything about any item in another.
- **How it works:** Style numbers, appeals, shapes and fashion groups are all drawn per shop. Suppliers are shared by name within a batch (part SUP), and regional trends and moods are shared in timing, but no item is.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Structural ("Style numbers are local. Only the regional shock is shared across stores", `world/lifecycle.py` · `_trend_group`).
- **Where:** `world/lifecycle.py` · `lifecycle`, `_trend_group`; `world/catalog.py` · `catalog`.
- **Example:** Two Toronto shops both stock "style-12". They are different shoes with different prices, appeal and life stories.
- **May be unrealistic:** Real independents largely sell the same branded models as each other. A model that is selling in forty shops is very likely to sell in the forty-first.
- **Cannot represent:** Learning across shops about a product, which the roadmap rules out anyway ("a store's data makes that store's predictions"), and brand-level or model-level demand.
- **If wrong, affects:** Any future plan to pool what shops know about a product. Also first-order advice for a style the shop has never sold: in reality the brand and other shops have a record for it. Here nobody does.
- **Validate:** Medium.
- **Ask:** "Before you buy a new style, what do you know about how it has sold elsewhere, and who tells you?"
- **Status:** Absent.

### DEM-021 · Each shop has its own pace of ageing

- **Assumes:** In some shops everything in a style's life happens twice as fast as usual, and in others at half speed.
- **How it works:** One number per shop multiplies the half-time of every fad and the build-up time of every slow starter.
- **Numbers:** 0.5 to 2, with half as likely as double (middle of the 128 shops 1.0). Applied to the item's own 7 to 90 days.
- **Variation:** By shop.
- **Over time:** Never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/demand_habits.py` (`ageing_pace`); `world/lifecycle.py` · `lifecycle` (`pace`).
- **Example:** In a fast shop a fad with a 30-day half-time halves every 15 days.
- **May be unrealistic:** Nothing obvious.
- **Cannot represent:** Pace that differs by kind of product within a shop.
- **If wrong, affects:** Markdown timing.
- **Validate:** Low.
- **Ask:** (Covered by the question in DEM-005.)
- **Status:** Active.
