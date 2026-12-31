# Register part 04: the range and its prices

Prefixes in this part: **CAT** (what a shop stocks: styles, colours, sizes, what it opens with, what arrives later) and **PRC** (what things cost the shop, what the tag says, and how brands raise prices).

How to read an entry is in `00-README.md`. File paths are under `ml/src/jambo_ml/simulate/`.

What the owner *does* about prices during the run (markdowns, campaigns, dropping styles, clearing leftovers) is in part 05 (OWN), because those are the owner's decisions. This part covers what the shop starts with and what the outside world does to its price list.

"In the 128 shops" means the 128 audited shops, built in memory for this audit and read, not run.

---

## CAT: what a shop stocks

### CAT-001 · A shop is "smaller" or "mid-sized", with a few exceptions, and that fixes how many styles it has

- **Assumes:** About two shops in three are smaller shops with 50 to 100 styles. About one in three is mid-sized with 85 to 170. About one in seven is an exception with far fewer or far more.
- **How it works:** A die decides smaller or mid-sized. Busier shops are more often mid-sized. A second die makes a few shops exceptions. A shop too quiet to sell even one pair of every size of that many styles within 40 weeks is moved down a kind. Within its kind, the number of styles is drawn so that half as many is as likely as twice as many.
- **Numbers:** Smaller 50 to 100 styles. Mid-sized 85 to 170. Chance of mid-sized: 15% under 150 visits a week, 35% under 600, 55% above. Far fewer (15 to 50 styles): 4.2% of shops drawn, about 7% after quiet shops are moved down. Far more (170 to 300): 8% drawn, about 7% after. In the 128 shops: 63 smaller (51 to 99 styles, middle 71), 39 mid-sized (87 to 168, middle 125), 26 exceptions (16 to 298).
- **Variation:** By shop.
- **Over time:** The kind never changes. The number of styles on sale grows with collections and shrinks when the owner drops items (part 05).
- **Basis:** Founder: estimate. "Ishnoor decided on 28 Dec 2026: 65% smaller shops with 50 to 100 styles, 35% mid-sized ones with 85 to 170, and exceptions on both sides." Which shops are mid-sized, and how many and how extreme the exceptions are, is engineering judgement, and the code says so.
- **Where:** `world/catalog.py` · `sized_range` and the constants above it.
- **Example:** A quiet shop with 120 visits a week has an 85% chance of being a smaller shop and might draw 64 styles.
- **May be unrealistic:** One shop in five is an "exception" (26 of 128), which is more than the "7 in 100 on each side" the code aims at.
- **Cannot represent:** A shop that deliberately changes its size during the run.
- **If wrong, affects:** Every per-style quantity: with the same footfall, twice the styles means half the sales per style and thinner stock per size.
- **Validate:** High.
- **Ask:** "How many styles do you have on the floor today, counting a style once whatever its colours?"
- **Status:** Active.

### CAT-002 · Many shops open with fewer styles than they "drew"

- **Assumes:** A shop opens with all of its opening range on the shelf on day one, for the same money it would have spent otherwise. Where that money will not stretch, some styles are left out.
- **How it works:** The range is first built the old way, in which a third of the items would arrive during the first 60 days. It is then rebuilt with all of them present on day one ("steady start"). If that costs more, late-arriving items are removed, last first, until the cost is close to the original.
- **Numbers:** In the 128 shops: 81 open with fewer styles than drawn. The middle shop keeps 98% of its styles, and the worst keeps 66%. Styles at opening: 16 to 297, middle 88.
- **Variation:** By shop. Small shops, which hold one pair per size and cannot get thinner, lose most.
- **Over time:** Applies on day one only.
- **Basis:** Engineering judgement.
- **Where:** `world/catalog.py` · `catalog` (`opening_range`), `_for_the_same_money`; `assembly.py` · `world_store` (`drawn`).
- **Example:** Shop 42/1 is a mid-sized shop that drew 125 styles and opens with 104.
- **May be unrealistic:** Nothing obvious. It does mean the founders' style counts (CAT-001) describe what was drawn, and the shops that are run have somewhat fewer.
- **Cannot represent:** Not applicable.
- **If wrong, affects:** The comparison of simulated shops with the founders' 50 to 100 and 85 to 170.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active.

### CAT-003 · A style comes in one to five colours, picked from twelve names

- **Assumes:** Each shop has a most-colours-per-style number. Each style gets one up to that many colours.
- **How it works:** The shop draws its maximum once. Each style draws how many colours, and which, from a fixed list of twelve: black, blue, sand, white, grey, brown, navy, green, red, pink, olive, cream. The names mean nothing to customers (DEM-004).
- **Numbers:** Maximum 1 to 5, each equally likely. In the 128 shops: 26 shops have one colour per style only.
- **Variation:** By shop and style.
- **Over time:** A style never gains or loses a colour.
- **Basis:** Engineering judgement.
- **Where:** `world/catalog_habits.py` · `CatalogHabits.colors`, `COLORS`.
- **Example:** In a shop with a maximum of 3, a style has one, two or three colours with equal chance.
- **May be unrealistic:** Black is no more likely to be stocked, or wanted, than pink.
- **Cannot represent:** Core colours, seasonal colours, a colour added to a style that is selling.
- **If wrong, affects:** Colour-level buying advice.
- **Validate:** Low.
- **Ask:** "How many colours do you usually take in a style? Is one of them always black?"
- **Status:** Active.

### CAT-004 · A shop does not stock every size of every style

- **Assumes:** For each style and colour, some sizes are simply not part of the range, and some that are in the range open with nothing on the shelf.
- **How it works:** Each style and colour draws a "leave out" chance. Every size except one protected "anchor" size is left out of the range with that chance. Separately, each size that is in the range opens with zero units with a fixed chance. A size that is left out can never be ordered, asked for or sold.
- **Numbers:** Leave-out chance: 0%, 15% or 40%, each equally likely per style and colour. Opens empty: 12% of the sizes that are in the range.
- **Variation:** By style and colour.
- **Over time:** A left-out size never joins the range.
- **Basis:** Engineering judgement.
- **Where:** `world/catalog.py` · `_style_rows` (`omit`, `anchor`, `gaps`).
- **Example:** A shoe shop carries a style in 7, 8, 9 and 11 only. Nobody who wears a 10 can ever want that style in this shop, because customers choose only among items in their size (CUST-004).
- **May be unrealistic:** The missing sizes are scattered at random through the size run, so a style can have 6, 9 and 12 and nothing between. A real shop that trims sizes trims the ends.
- **Cannot represent:** A customer asking for a size the shop does not carry in that style (a real and useful signal), an owner extending a size run because people ask.
- **If wrong, affects:** Size-run advice, and the count of missed demand, which here can never include "you don't carry my size".
- **Validate:** Medium.
- **Ask:** "Do you buy full size runs? Which sizes do you skip, and do customers ask for them?"
- **Status:** Active.

### CAT-005 · How much stock a shop opens with is the owner's guess of weekly sales times the weeks they want to cover

- **Assumes:** An owner opens with enough stock for a chosen number of weeks of the sales they expect.
- **How it works:** Total opening units ≈ (true weekly buyers × the owner's "traffic guess") × "cover weeks". This is shared out over the styles and colours, with each colour at 0.4, 0.8, 1.2 or 1.6 times the typical depth, and each size by the owner's idea of the size mix (CAT-007) times a random factor. In shops of the two founder-named kinds, every size that is stocked gets at least one unit. The total is capped at 40 to 52 weeks of true weekly sales.
- **Numbers:** Cover weeks: 3 to 40, with half as likely as double (middle of the 128 shops 16.1). Traffic guess: see CAT-006. Per-size random factor: 0.3 to 1.7. In the 128 shops: opening units 169 to 38,000, middle 2,740.
- **Variation:** By shop.
- **Over time:** Day one only.
- **Basis:** Engineering judgement. The founders' answer for small shops ("1 box, 2 boxes rarely and only for evergreen staples") bears on depth per size and was used as a check.
- **Where:** `world/catalog.py` · `_opening_depth`, `_style_rows`, `_limit_opening`; `world/catalog_habits.py` (`cover_weeks`).
- **Example:** A shop with 100 buyers a week whose owner guessed right and covers 16 weeks opens with about 1,600 units.
- **May be unrealistic:** A range of 3 to 40 weeks of cover is very wide. Sixteen weeks as the middle may be high or low for footwear, and no source is recorded.
- **Cannot represent:** Opening stock bought to a budget (open-to-buy) or to fill a given floor space.
- **If wrong, affects:** The starting position of every shop: overstocked shops spend the run marking down, understocked ones spend it missing sales.
- **Validate:** High.
- **Ask:** "How many weeks of sales do you have on the shelf at the start of a season? And at the end?"
- **Status:** Active.

### CAT-006 · The owner misjudges how many customers will come

- **Assumes:** The owner bought the opening stock for a footfall that is wrong by a fixed factor. Owners of existing shops are less wrong than owners of new ones.
- **How it works:** One number per shop, "traffic guess", multiplies the true weekly buyers when the opening stock and the starting money are sized. For an existing shop the error is shrunk (raised to the power 0.35). For a new opening it is used in full.
- **Numbers:** Drawn between 0.5 and 2.0, with half as likely as double. Existing shops therefore end up between 0.78 and 1.27. New openings keep 0.5 to 2.0. In the 128 shops: lowest 0.51, middle 1.03, highest 1.9.
- **Variation:** By shop.
- **Over time:** It shapes day one. Later the owner learns from sales (part 05).
- **Basis:** Engineering judgement.
- **Where:** `world/catalog_habits.py` (`traffic_guess`); `world/new_openings.py` · `what_the_owner_knows` (`STILL_WRONG`).
- **Example:** A new shop whose owner expected twice the customers that come opens with twice the stock it needs.
- **May be unrealistic:** That an owner of a shop that has traded for years can still be 27% out on day one.
- **Cannot represent:** An owner who knows last year's sales exactly, which any owner with a till does.
- **If wrong, affects:** How over- or understocked shops are at the start.
- **Validate:** Medium.
- **Ask:** "At the start of last season, how far off was your sales plan from what happened?"
- **Status:** Active.

### CAT-007 · The owner has a fixed, partly wrong idea of which sizes sell

- **Assumes:** Every owner believes in a size mix that is part truth and part their own mistaken picture. The mistake is the same for every style.
- **How it works:** The owner's mix = confidence × the shop's true size mix + (1 − confidence) × a bell-shaped guess with a random centre and width. Opening stock is split by it.
- **Numbers:** Confidence 25%, 50% or 75%, each equally likely. The guess's centre can be anywhere along the size run.
- **Variation:** By shop.
- **Over time:** Used for the opening stock. How sizes are reordered is in part 05.
- **Basis:** Engineering judgement ("A persistent store-level sizing error cannot average away across many styles").
- **Where:** `world/catalog.py` · `_buying_weights`.
- **Example:** A shop's customers mostly wear 8 to 10. The owner, at 25% confidence, has stocked as if 11 were the commonest size.
- **May be unrealistic:** An owner with years of sales by size being three-quarters wrong about the shop's sizes.
- **Cannot represent:** Size knowledge by brand or by kind of product.
- **If wrong, affects:** The realism of size imbalances on day one, which size-curve advice is tested against.
- **Validate:** Medium.
- **Ask:** "Do you know your size curve from your own sales, or do you buy the brand's standard run?"
- **Status:** Active.

### CAT-008 · The owner has an "eye" for what will sell, from useless to good

- **Assumes:** Before a style has sold, the owner has a belief about how wanted it is. How close that belief is to the truth is a trait of the owner.
- **How it works:** One number per owner, the "eye": 0 means the belief says nothing about the truth, 1 would mean it is exact. On day one, a share of the stock equal to the eye is moved, size by size, from styles the owner believes in less to styles the owner believes in more. A poor judge has opinions as strong as a good one. A new shop's owner has half the eye.
- **Numbers:** Eye drawn evenly between 0 and 0.9. New openings: half of that. In the 128 shops: lowest 0.005, middle 0.34, highest 0.90.
- **Variation:** By shop.
- **Over time:** Fixed. It is used again whenever the owner buys a style for the first time (part 05).
- **Basis:** Engineering judgement.
- **Where:** `world/catalog_habits.py` (`eye`), `believed_appeal`; `world/catalog.py` · `_informed_opening`; `world/new_openings.py` · `what_the_owner_knows` (`NEW_EYE`).
- **Example:** An owner with an eye of 0.34 puts about a third of the opening stock behind the styles they like. Their liking is only loosely related to what customers want.
- **May be unrealistic:** The middle owner's judgement is poor (0.34). Whether experienced buyers are that weak or much better is exactly what is unknown.
- **Cannot represent:** An eye that is good for some kinds of product and bad for others. A sales rep or a trade show informing the buy. Last year's sales of a similar style informing it.
- **If wrong, affects:** How much room there is for Jambo to improve on the owner's buying. If real owners have an eye of 0.8, the simulator overstates what advice can add.
- **Validate:** High.
- **Ask:** "Of ten new styles you pick, how many sell as you expected? How many surprise you, either way?"
- **Status:** Active.

### CAT-009 · New styles arrive in "collections" on fixed dates of the year

- **Assumes:** A shop renews its range zero to six times a year, on the same dates each year, evenly spaced. One shop in five never brings in anything new.
- **How it works:** Each shop draws how many collections a year, what share of its opening range they add in a year, the date of the first, and how many days' notice it gets. A collection's styles are built exactly like opening styles and arrive with no stock: the owner has to order them (part 05).
- **Numbers:** Collections a year: 0 (20% of shops), 1 (20%), 2 (25%), 4 (20%), 6 (15%). Share of the opening range added per year: 10% to 80%, drawn evenly. First date: any day of the year. Notice: 30 to 120 days. In the 128 shops: 24 shops get none; the middle renewed share is 40% a year; over the 480 days the middle shop hears of 52 new styles (61% of its opening count).
- **Variation:** By shop.
- **Over time:** The same dates every year.
- **Basis:** Engineering judgement ("Every number here is an assumption, chosen wide on purpose. None comes from a real store").
- **Where:** `world/collections.py` · `collection_rule`, `collections_in_run`; `world/catalog.py` · `catalog` (the `collections` branch).
- **Example:** A shop with two collections a year and first date 27 June gets new styles on 27 June and 26 December every year, whatever it sells.
- **May be unrealistic:** The dates are random and not tied to the trade's seasons (spring/summer deliveries in February to March, autumn/winter in August to September). A shop can receive its "new season" on 3 May and 3 November. One shop in five with no newness at all in 16 months is also questionable.
- **Cannot represent:** Spring/summer and autumn/winter as shared seasons, in-season fill-ins from a brand's stock programme, a collection that is the right kind of product for the time of year.
- **If wrong, affects:** Pre-season buying advice, and everything about seasonal transitions.
- **Validate:** High.
- **Ask:** "When do your new-season deliveries land, and how many months before do you place those orders?"
- **Status:** Active in some shops (104 of 128 get at least one collection a year).

### CAT-010 · What a shop stocks is unrelated to who shops there or where it is

- **Assumes:** A shop's range is drawn without reference to its customers, its region or its neighbours.
- **How it works:** Styles, their appeal and their prices come from separate dice from the shop's footfall, conversion, time zone and customer kinds. The one link is that busier shops are more often mid-sized (CAT-001).
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Structural (see also SHOP-012).
- **Where:** `world/catalog.py` · `catalog`; `world/catalog_habits.py` · `catalog_habits`.
- **Example:** A Vancouver shop and a Los Angeles shop are equally likely to have any given kind of range, because kinds of range do not exist.
- **May be unrealistic:** Real shops are shaped by their market: a work-boot shop in an industrial town, a sandal-heavy range on the coast.
- **Cannot represent:** A shop with a speciality, a dear shop in a rich neighbourhood with customers to match.
- **If wrong, affects:** Whether shop "types" can be learned and transferred.
- **Validate:** Medium.
- **Ask:** "How would you describe your shop's speciality in one sentence?"
- **Status:** Absent.

---

## PRC: costs, tags and price lists

### PRC-001 · Each shop is cheap, middling or dear

- **Assumes:** Every shop has its own band of wholesale costs, from a lowest to a highest cost per unit.
- **How it works:** The shop draws the middle of its band and its width. Each style's cost is a random point in the band. All colours and sizes of a style cost the same.
- **Numbers:** Middle of the band: $10 to $100, with half as likely as double. Width: 20% to 95% of the middle on each side. Hard limits $3 and $150. In the 128 shops: lowest cost in a shop from $3 to $74 (middle $15), highest from $15 to $149 (middle $59), middle of the band from $10 to $99 (middle $40).
- **Variation:** By shop, then by style inside the shop's band.
- **Over time:** Rises only when a brand raises its list (PRC-006).
- **Basis:** Engineering judgement.
- **Where:** `world/catalog_habits.py` · `catalog_habits` (`cost_middle_cents`, `cost_width`, `COST_LIMITS`), `CatalogHabits.cost`; `world/catalog.py` · `_style_rows`.
- **Example:** A shop whose band is $15 to $59 pays $15 for its cheapest style and $59 for its dearest, with the rest spread evenly between.
- **May be unrealistic:** With a middle cost of $40 and a markup of 2.3, the middle tag is about $94, which is plausible for shoes. But no shop can have a cost above $150, so there is no premium boot, coat or designer shop, and a clothes shop has the same band as a shoe shop.
- **Cannot represent:** Good/better/best price tiers chosen on purpose, a cost that differs by colour or size, quantity discounts, a cheaper cost for ordering early.
- **If wrong, affects:** Money tied up in stock, and so cash advice.
- **Validate:** Medium.
- **Ask:** "What is your lowest, typical and highest wholesale cost per pair?"
- **Status:** Active.

### PRC-002 · The tag price is the cost times a markup drawn for each style

- **Assumes:** Each shop has a band of markups. Each style's tag price is its cost times a random markup from the band.
- **How it works:** The shop draws the middle and width of its markup band. Each style draws a markup evenly from the band, independently of everything else about the style.
- **Numbers:** Middle of the band: 1.6 to 3.2 times cost, with half as likely as double. Width: 5% to 50% of the middle each side. Hard limits 1.2 and 4.0. In the 128 shops: lowest markup in a shop 1.2 to 2.9 (middle 1.77), highest 1.8 to 4.0 (middle 2.92), middle of band 1.6 to 3.2 (middle 2.34).
- **Variation:** By shop and by style.
- **Over time:** A style's markup stays roughly constant through brand price rises.
- **Basis:** Engineering judgement.
- **Where:** `world/catalog_habits.py` · `catalog_habits` (`markup_middle`, `markup_width`, `MARKUP_LIMITS`); `world/catalog.py` · `_style_rows`.
- **Example:** In the middle shop, a style that costs $40 is tagged anywhere from $71 to $117 by the roll of a die.
- **May be unrealistic:** In branded footwear and apparel the brand sets a suggested retail price and the shop's markup is close to a standard ("keystone", about 2 times cost, or a set margin per brand). A shop does not usually choose 1.8 for one style and 2.9 for the next. A middle markup of 2.34 means a gross margin of 57%, which is high for branded shoes.
- **Cannot represent:** Suggested retail prices, minimum advertised prices, a brand's fixed margin, a shop's own-label goods at a higher margin.
- **If wrong, affects:** Gross margin, and so every money result: how many shops lose money, how much markdown a shop can afford, how fast cash builds.
- **Validate:** High.
- **Ask:** "What is your usual markup on cost, by brand? Who sets the retail price, you or the brand?"
- **Status:** Active.

### PRC-003 · Tag prices end in .99, .95, .00 or .50, by the shop's habit

- **Assumes:** Shops round their prices in their own way. One in five does not round at all.
- **How it works:** The shop draws: no rounding, one ending, or a main ending with one to three others used some of the time. Half of the shops that round also price dear items in whole $5 or $10 steps above a threshold. A price is never rounded to or below cost.
- **Numbers:** No rounding 20% of shops. One ending 40%. Several endings 40% (main ending used 50% to 95% of the time). Main ending: .99 (weight 4), .00 (3), .95 (2), .50 (1). Whole steps from a threshold of $60 to $300, in $5 or $10 steps, in half of the rounding shops. In the 128 shops: 26 do not round; main endings .99 in 44, .00 in 27, .95 in 20, .50 in 11; 47 use whole steps for dear items.
- **Variation:** By shop.
- **Over time:** Never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/catalog_habits.py` · `catalog_habits` (`ENDINGS`, `RAW_PCT`, `ONE_ENDING_PCT`, `WHOLE_PCT`), `CatalogHabits.list_price`.
- **Example:** A shop prices at .99, and from $120 upward in whole $10s: $79.99, $94.99, $130, $160.
- **May be unrealistic:** One shop in five has tags like $83.47.
- **Cannot represent:** Price points customers respond to (there is no such response: CUST-008).
- **If wrong, affects:** Nothing customers do. It only makes the price column look like a real one.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active.

### PRC-004 · Every style comes from one supplier, and a shop buys from 1 to 60 of them

- **Assumes:** A shop has a list of suppliers, each with a share of its styles. The split is uneven: often one large supplier and many small ones.
- **How it works:** The shop draws how many suppliers it has, picks them from a pool shared by its batch, and splits its styles among them at random. Each style is given a supplier by those shares. What suppliers are like (delivery times, minimums, credit) is in part 06 (SUP).
- **Numbers:** Suppliers per shop: 1 to 60, with half as likely as double. The batch's pool has 400. In the 128 shops: 1 to 60, middle 8; the largest supplier has from 7% to 100% of a shop's styles (middle 29%); in shops with more than ten suppliers, the top ten have 44% to 100% of the styles (middle 76%).
- **Variation:** By shop.
- **Over time:** A style's supplier never changes. The shop's list never changes.
- **Basis:** Founder: owner's words for the upper region ("A shop owner said 30 to 40 in a year", 28 Dec 2026, through Ishnoor; with "10 main ones giving 50 to 70%"). The range 1 to 60 and the middle of 8 are engineering judgement: "this is wider than one owner's answer".
- **Where:** `world/catalog_habits.py` · `catalog_habits` (`MANY_SUPPLIERS`, `MANY_SUPPLIERS_POOL`), `CatalogHabits.supplier`.
- **Example:** The middle shop buys from 8 suppliers. Shop A, the one real shop the founders have asked, buys from 30 to 40.
- **May be unrealistic:** The middle of 8 is far below the one real answer. That answer came from a larger shop, so whether 8 is right for a small one is unknown.
- **Cannot represent:** Taking on a new supplier, dropping one, a supplier refusing to open an account, an exclusive territory, a supplier as a *brand* that customers ask for.
- **If wrong, affects:** Order consolidation, minimum-order problems, and supplier-level advice.
- **Validate:** Medium.
- **Ask:** "How many suppliers did you buy from last year? How many of them make up most of your purchases?"
- **Status:** Active.

### PRC-005 · A style's cost and tag are the same in every colour and size

- **Assumes:** Price belongs to the style.
- **How it works:** Cost and tag price are drawn once per style and copied to every colour and size.
- **Numbers:** None.
- **Variation:** None within a style.
- **Over time:** Markdowns can differ by size or colour (part 05). List prices cannot.
- **Basis:** Structural.
- **Where:** `world/catalog.py` · `_style_rows`.
- **Example:** The size 12 costs the shop the same as the size 7.
- **May be unrealistic:** Extended sizes and special colours or materials often cost more.
- **Cannot represent:** A premium colourway, a surcharge on large sizes.
- **If wrong, affects:** Very little.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active.

### PRC-006 · Brands raise their prices once or twice a year, and nothing ever gets cheaper

- **Assumes:** Each supplier issues a new price list in January to February, in July to August, or both. On it, some styles are 3% to 7% dearer. One year in five is a "year of tariffs" in which many more are.
- **How it works:** Each supplier draws its list dates and what share of its *new* styles go up in a year. A style the shop already carries goes up a quarter as often. On the day of a rise, the shop's cost for new orders goes up by exactly the percentage, and the tag price goes up by about the same, in the shop's own price steps. The new tag applies to every pair on the shelf from that morning (RUN-005). Whether a year is a tariff year is drawn once per batch and year.
- **Numbers:** Two lists a year: half of suppliers. Spring list on a day from 1 January to 28 February. Autumn list from 1 July to 31 August. Share of new styles dearer per year: 20% to 40%, and 60% to 80% in a tariff year. Tariff year: 20% chance per year. Each rise: 3% to 7%. Carried-on styles: 0.25 times the chance. In the 128 shops: 1 to 193 styles per shop have at least one rise in the run (middle 24.5, about 18% of all its styles). Of the four batches, only one (seed 11) has a tariff year, 2027.
- **Variation:** By supplier, style and year.
- **Over time:** Prices only rise.
- **Basis:** Founder: estimate. "The founders said: once or twice a year, 3 to 7% on some styles, 1 to 2% a year on average, 3 to 4% in a year of tariffs, and far less for what carries on." The rest (dates, the 20% tariff chance, the quarter) is engineering judgement.
- **Where:** `world/price_rises.py` · `price_list`, `year_of_tariffs`, `rises`, `cost_on`, `price_on`; `assembly.py` · `_new_price_lists`, `_new_prices`.
- **Example:** On 12 January a brand's list raises a boot by 5%. The shop's cost for the next order goes from $60.00 to $63.00, and the tag from $139.99 to $146.99, on pairs bought at the old cost too.
- **May be unrealistic:** The shop always passes the whole rise on at once, including on old stock, and customers do not react (CUST-008). No owner absorbs a rise or delays it.
- **Cannot represent:** A price cut, a promotional wholesale price, currency swings for Canadian shops buying in US dollars, an owner deciding whether to pass a rise on, a tariff announced in advance that makes owners buy early.
- **If wrong, affects:** Margin over time. Because customers ignore price levels, a rise is pure gain to the shop here, which is not true in life.
- **Validate:** Medium.
- **Ask:** "When a brand's price goes up, do you re-tag the pairs you already have? Do you ever hold the old price?"
- **Status:** Active.

### PRC-007 · The owner's cost of an item is what is on the brand's list on the day of the order

- **Assumes:** There are no negotiated prices, no early-payment discounts and no off-price buys. The one volume discount that exists, on mixed-size cartons, is almost never reached.
- **How it works:** Every order by the piece is costed at the list cost of the day. A search of every file finds none of: closeout, off-price, rebate, co-op, volume, prompt, early pay, prepay, pre-order, consign, "sale or return", "return to vendor". "Negotiat" appears once, about the size of a pack (SUP-005). **One exception, found while writing part 06:** a supplier's mixed-size carton can carry a price break of 5% to 15% for four or more cartons (SUP-007). In four shops run for this audit, cartons were 0.2% of units bought.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Only brand price rises.
- **Basis:** Structural.
- **Where:** `world/price_rises.py` · `cost_on`; `world/cartons.py` · `CartonQuote.discount_bps` (the exception).
- **Example:** Ordering 200 pairs by the piece costs exactly 200 times the price of one.
- **May be unrealistic:** Independents live on terms: pre-season discounts, closeout buys at 40% off, 2% for paying in ten days.
- **Cannot represent:** Off-price and closeout buying, early-order discounts, volume breaks, co-op advertising money.
- **If wrong, affects:** Buying advice that weighs "order early for a better price" against "wait and see".
- **Validate:** Medium.
- **Ask:** "What discounts do you get from suppliers, and for what (early orders, volume, prompt payment, closeouts)?"
- **Status:** Absent, except the carton price break (SUP-007).
