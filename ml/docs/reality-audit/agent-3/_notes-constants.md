# Working notes: numbers read from the code (commit b289c9c)

Raw material for the assumption register. Every line was read in the source file named. "Uniform a to b" means every value between is equally likely. "By ratio" means half as much is as likely as twice as much.

## The shop itself (`world/business.py`, `world/shopper.py`, `world/catalog.py`)

- Trade: footwear or apparel, 50/50, a coin toss per shop. Nothing else differs by trade except the size run (7 sizes "6" to "12" for footwear, 5 sizes XS to XL for apparel) and a few ranges (back-to-school strength, wrong-box share, next-size share, exchange share, smallest order).
- Place: one of four (US Pacific, US Eastern, Toronto, Vancouver), equal chance. The place sets currency, time zone, the national holidays and which other shops share weather, trend and price mood. There is no city, street, mall, neighbourhood, income level, tourist flag or competitor.
- Hours: opens at 8, 9, 10 or 11, closes at 17 to 21, same every day of the week, all year. With `store_calendar` 12% of shops shut every Sunday and 8% every Monday.
- Visits a week: one of three bands with equal chance (30 to 149, 150 to 599, 600 to 2,400), uniform inside the band. Then lifted to a floor so that expected requests are at least 4 to 6 a week (`low_traffic_floor`).
- Weekend factor: 1, or 0.4 to 0.95 (quieter), or 1.1 to 3.0 (busier).
- Share of visitors who ask for something (conversion): uniform 5% to 65%.
- Discount sensitivity: 0 in half the shops, else uniform 0.2 to 4 (extra demand = sensitivity x fraction off list).
- Substitution: 0 in half the shops (nobody ever takes another shoe), else uniform 10% to 95%. Up to 3 alternatives, same size.
- Return chance per sale: uniform 0% to 40% per shop. Return delay 1 to 30 days (with demand habits: most within 14 to 45 days, up to 15% later, never after 120).
- Size curve: one per shop. Centre uniform, width 0.65 to 2.2, shape flat, peaked or two-humped, each a third.
- A style: cost uniform $5 to $120, list price = cost x uniform 1.35 to 3.5 (catalog habits reshape this per shop), 1 to 3 colours, each size left out of the range with chance 0%, 15% or 40%.
- Opening stock: 6 to 10 weeks of expected sales (cover weeks), spread by the buyer's own, partly wrong, size curve ("confidence" 0.25, 0.5 or 0.75 in the true curve).

## Demand (`world/choice.py`, `lifecycle.py`, `environment.py`, `traffic.py`, `scenarios.py`, `calendar.py`, `demand_habits.py`)

- Arrivals: Poisson within each hour. Day-level multiplier: none, gamma (shape 1, 4 or 16) or "nobody comes today" with chance 2% to 20%, by shop, each a third.
- Hour-of-day curve: one bell curve per weekday per shop, fixed for the whole run (peak at 10% to 90% of the day, width 8% to 32%), flat in 15%.
- Yearly wave: none, additive or multiplicative cosine, amplitude 0.10 to 0.65, one peak a year.
- Weather: one number from -1 to 1 per time zone per 3-day block, uniform, no season in it. Traffic x (1 + reach x number), reach -0.5 to 0.9. Affects visits only, never which product.
- Shock day: chance 0 to 6% a day, visits x 0.05 to x 8. Closed day by chance: 0 to 2% of days.
- Calendar seasons (80% of shops feel each): Christmas x1 to x4.5 (run-up 24 to 47 days), Black Friday x1 to x5 (US) or x3 (Canada), Boxing week x1 to x2.5 (US) or x5 (Canada), back to school x1 to x2.5 (shoes) or x1.8 (clothes), quiet January-February x0.5 to x1.
- Momentum: slow drift (turning points every 250 to 500 days, up to about x2 either way) and swings (every 14 to 42 days).
- Style appeal: lognormal, spread 0.4 to 1.8 by shop, clipped 0.05 to 15.
- Style life shapes: basic (flat), fad (starts 1.2 to 6 times higher, halves every 7 to 90 days x pace), slow start, seasonal (cosine, peak on a uniformly random day of the year).
- Trend: per time zone, lasts 7 to 42 days, half the time none, else one of 8 style groups is x1.5 to x8 (2 in 6) or divided by that (1 in 6). Only half the shops feel trends at all (`product_rules.trends`).
- Price mood: per time zone, 45 to 180 days, moves shoppers between cheap and dear styles inside a shop. Never changes how many ask.
- Chance a visitor asks = conversion x (sum of discounted scores / sum of full-price scores) x range pull. So list price, trends, fads and seasons of styles do not change the number of requests. Verified by demonstration D1 to D3.
- Range pull: 0 to 0.6 by shop. Measured: halving the range cut requests by 4% to 32% across 8 shops.
- Core and seasonal (`core_styles.py`): 10% to 80% of styles core (likeliest 35%). A seasonal style's season is 90 to 210 days long and begins on its own date (around its peak day if its shape is "seasonal", otherwise ANY day of the year, or its launch day). Outside its season it is wanted 3% to 30% as much, fading over 21 days.

## Owner habits (`world/habits.py`, `owner_types.py`, `merchant.py`)

All drawn once per shop and never change during a run.

- Marks down after 20 to 180 days without a sale. 0% to 50% of such items keep full price anyway. Depth 5% to 70%.
- Campaign (short offer): considered every 14 to 56 days, depth 5% to 60%.
- Looks back 14 to 56 days of sales. Plans for 100% to 170% of the promised wait. Safety margin 0 to 2.6 x square root of the target.
- Reviews an item every 1 to 21 days, skips a review with chance 0% to 40%.
- 25% of owners always order exactly what the rule says. The others change 0% to 50% of orders by one pack or to a "liked number" (5, 6, 10, 12). Half of those also "doubt" 0% to 30% of slow items for 14 to 90 days.
- Cash kept back from buying: 0% to 40%.
- Owner "type": one hidden number (how careful). Careful owners lean towards earlier markdowns, more cover, more frequent reviews. Correlation between two leaning habits about 0.25.
- "INTERIM: the owner accepts every markdown the policy proposes" (`assembly_back_office._review`).

## Money (`world/fixed_costs.py`, `world/costs_of_sales.py`, `owner_pay.py`, `other_costs.py`, `rescues.py`, `new_openings.py`, `lasting_loss.py`, `shop_limits.py`)

- Rent 5% to 12% of sales, staff 15% to 25% of sales (founders' ranges, 95% of draws inside). 10% of owners own the building, 10% are family-run with no wages.
- Rent due monthly (70% on the 1st), wages every 7 or 14 days, each payday within 10% of usual.
- Landlord and staff wait 30 to 90 days unpaid, then the shop closes for good.
- Half of owners have 1 to 12 months of own money to put in. The other half none.
- Card fees 1% to 3.5% of all sales. Freight 1% to 8% of cost of goods (30% of shops pay none). 40% of shops start with a loan (3% to 20% of expected margin a month, 6 to 60 payments left). Rent rises 1% to 10% a year in 80% of shops.
- Owner pay: 60% steady, 20% "into stock", 20% "as it comes". 10% take none. $1,000 to $15,000 a month, capped by the plan. Cushion liked in bank: 1 to 16 weeks of outgoings. 75% stop paying themselves in a loss.
- Rescue: 1 or 2 quick efforts (cut own pay, loan, sale 15% to 35% off for 3 to 14 days) and 1 to 3 hard ones (freeze buying, clear old stock at 30% to 70% off, narrow range by 10% to 30%, lighter season buy, ask for time, win back). Bank says yes 55% (20% if a bill is late). 20% of owners close on purpose after 182 days of trying.
- New openings: 10% to 30% of shops in a run. 30% to 100% of shoppers come at first, all after 90 to 540 days.
- Lasting loss of traffic: 30% of shops, begins day 60 to 730, loses 15% to 60% of visitors, half never recover.
- Shop size limits: made to sell between about $100k to $140k and $3M to $5M a year.

## What goes wrong in the records (`troubles.py`, `record_habits.py`)

- Shrinkage: each unit on the shelf vanishes with chance 0.005%, 0.01% or 0.02% a day (base). 70% theft, 30% damage. Independent of visitors, staff, price, product.
- Delivery typed in wrong: 3% of deliveries, off by 1 or 2 units either way (base).
- Late entry day: 0%, 1% or 3% of days by shop. From a random moment until close, all sales are keyed in next morning.
- Returned item sellable again: 90% (demand habits: 50% to 100%).
- None of these depends on how busy the day is, who is working, or anything else that happened.

## Records with `record_habits` on (`record_habits.py`), per shop

- Delivery typed wrong: 0.5% to 12% of deliveries, by 1 to (1..6) units, too many in 10% to 90% of mistakes.
- Late-entry day chance: 0.3% to 6% of days (a third of shops never), keyed in 15 to 300 minutes after next opening.
- Daily loss chance per unit on shelf: 0.0025% to 0.04%. Theft share 30% to 95%.
- Wrong ring (`wrong_rings.py`): never in 25% of shops, else 0.1% to 4% of sales, 70% wrong size (80% of those the next size), 30% wrong colour.
- Wrong box (`wrong_boxes.py`): never in 10% of shops, else after 1% to 15% of asks a pair goes back in the neighbouring size's box. Clothes 0.3 times as often.
- Stock counts (`stock_counts.py`): whole-shop count 0, 1, 2 or 4 times a year (7%, 50%, 36%, 7%), 60% right after Christmas (2 Jan to 28 Feb). 150 to 1,500 sizes counted per morning. 30% of owners check nothing in between, others up to 1 to 20 odd sizes a night. Staff write down 20% to 100% of "till said one, shelf had none".

## Suppliers (`supplier_habits.py`, `supplier_kinds.py`, `supplier_credit.py`, `supplier_stock.py`, `smallest_order.py`, `season_orders.py`, `price_rises.py`, `shipments.py`, `late_orders.py`)

- A shop buys from 1 to 60 brands out of a pool of 400 (`many_suppliers`). A brand has the same habits for every shop it serves.
- Promised lead 3 to 45 days. Pack 1 to 12. Payment terms net 0 to 60 days.
- Late chance 5% to 50%, by 3 to 25 days on average. Early chance 0% to 25%. Split 2% to 50%, rest 2 to 25 days later, rest never comes 0% to 25%. Cancel 0% to 15%. "Trouble" fortnights 0% to 30%.
- Brand kinds (`supplier_kinds`): established, small, badly run, with on-time shares from a founder's answer (established 8 to 9 of 10 boxes on time, small 6.5 to 7.5).
- Bill wrong 0% to 12% of lines. Credit given for an overcharge 40% to 100% of the time, after 0 to 45 days.
- Credit (`supplier_credit`): 20% of owners never buy on credit. Others count on 1 to 8 weeks of coming sales. Brand limit 4 to 16 weeks of expected buying. Cash on delivery after 5 to 45 days late, stops sending after 10 to 60 more, trust returns after 30 to 180 clean days.
- Brand out of stock (`supplier_stock`): production runs every 42 to 182 days, 0% to 60% of runs sell out, a brand stops 0% to 40% of its shoes a year. It answers within 1 to 5 days.
- Smallest order: 20% of brands none, others $100 to $1,000. Half want a minimum of a new style: 6 to 12 pairs (24 to 36 for larger brands), 5 to 24 pieces of clothes.
- Season orders: 80% of brands close the order book 120 to 240 days before the season, show styles 14 to 45 days before closing.
- Price rises: once or twice a year (Jan-Feb, Jul-Aug), 3% to 7% on 20% to 40% of styles (60% to 80% in a "tariff year", 20% of years).
- Owner cancels a late order after 7 to 90 days (a third never cancel).

## Range and shelf (`collections.py`, `range_drops.py`, `level_shelves.py`, `careful_refills.py`)

- Collections a year: 0, 1, 2, 4 or 6 (20%, 20%, 25%, 20%, 15% of shops), renewing 10% to 80% of the range a year, known 30 to 120 days ahead.
- Drops per arriving item: none, half, or one (10%, 30%, 60% of shops with level shelves).
- Leftovers of a dropped item leave the shop after 28 to 182 days at 5% to 50% of cost (10% of shops never clear). A "jobber" always takes everything at once.
- Careful refills: 90% of owners. A size is refilled only up to what sold until the shoe has sold "fast" for 7 to 42 days (likeliest 14).
