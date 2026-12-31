# 04. Customers and demand

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on. Numbers marked "baseline" come from one run made for this audit: seed 42, 32 shops, 480 days, 1,963,227 visits, 722,376 requests, 615,472 sales.

## The short answer

The simulator builds demand from the top down. It first decides **how many people walk in**, then **what share of them ask for something**, then **which item each one asks for**. Those three steps are almost completely separate from each other, and that separation is the main reason a simulated shop does not behave like a real one.

Three consequences that a shoe retailer would dispute at once:

1. **Nothing the shop sells can bring a single extra person through the door.** A shoe that goes viral, a brand everybody wants, a new collection, a famous window: none of them changes the number of visitors. A better range does make more of the same visitors ask for something (D3 and D4). A fad, a trend or a season does not even do that: it only changes which shoe they ask for.
2. **The price on the tag does not matter.** A shop that prices everything at three times what its neighbour charges gets exactly the same number of requests. Only a discount from the shop's own list price moves demand, and in most shops not even that.
3. **Shoppers are not people.** Each visitor is a fresh roll of the dice with no past and no future. Nobody is a regular. Nobody tells a friend. Nobody shops for a family. Nobody has a budget.

Each is shown below with a controlled example.

## How one shopper is made

| Step | What the simulator does | Evidence |
| --- | --- | --- |
| 1. How many come this hour | A base number of visits a week for the shop, multiplied by the weekday, the hour, the calendar season, weather, a slow drift, short swings and a random factor for the day. Then a Poisson draw for the hour | `world/traffic.py`, `world/calendar.py`, `world/environment.py`, `demand/arrivals.py`, `assembly.py` `WorldDemand` |
| 2. Does this visitor ask for anything | Chance = the shop's conversion share (drawn once, 5% to 65%) x how much is on offer compared with the full range ("range pull") x a markdown lift where the shop has one | `world/choice.py` `prepare_kinds` |
| 3. Which size | One size curve per shop, a little bent per style | `world/shopper.py`, `world/demand_habits.py` `size_lean` |
| 4. Which style and colour | Weighted by each style's hidden appeal x its life-cycle stage x trend x price mood x season, among styles offered in that size | `world/choice.py`, `world/lifecycle.py` |
| 5. What if it is not there | Depends on the shopper's kind: takes a second choice (same size, up to 3 alternatives), tries the next size, waits, comes again, or leaves | `world/shopper.py`, `assembly.py` `WorldPatience`, `WorldFits` |
| 6. After the sale | A return with the shop's own return chance (0% to 40%), after 1 to 120 days | `world/shopper.py`, `demand_habits.py` |

## Controlled demonstrations

These call the simulator's own demand code directly on shops drawn with seed 42. No simulator code was changed. Scripts: `ml/data/_tools/audit3/demo_demand.py` and `demo_demand_full.py`.

### D1. List price has no effect on demand

The chance that a visitor asks for something, on 10 March 2026, in eight shops with every audited setting on:

| Shop | Trade | Styles on sale | Prices as drawn | Every price x3 | Every price ÷3 |
| --- | --- | --- | --- | --- | --- |
| store-0 | apparel | 47 | 0.1752 | 0.1752 | 0.1752 |
| store-1 | apparel | 104 | 0.2485 | 0.2485 | 0.2485 |
| store-2 | footwear | 126 | 0.3127 | 0.3127 | 0.3127 |
| store-2000003 | apparel | 82 | 0.3446 | 0.3446 | 0.3446 |
| store-4 | footwear | 65 | 0.3934 | 0.3934 | 0.3934 |
| store-1000005 | footwear | 78 | 0.4108 | 0.4108 | 0.4108 |
| store-6 | footwear | 63 | 0.4138 | 0.4138 | 0.4138 |
| store-3000007 | apparel | 63 | 0.1957 | 0.1957 | 0.1957 |

Identical to four decimal places in all eight. **A simulated shop can triple every price and lose no customer.** In the real world this is the first thing an owner worries about.

Why it matters for Jambo: a model trained here learns that revenue is units times whatever price is on the tag. Any pricing advice built on such a model would say "raise prices", and the simulator would agree.

### D2. A discount moves demand in a minority of shops, and by wildly different amounts

Same eight shops, everything 30% off:

| Shop | As drawn | All 30% off | Change |
| --- | --- | --- | --- |
| store-0 | 0.1752 | 0.1823 | +4% |
| store-1 | 0.2485 | 0.2485 | none |
| store-2 | 0.3127 | 0.4207 | +35% |
| store-2000003 | 0.3446 | 0.3686 | +7% |
| store-4 | 0.3934 | 0.3934 | none |
| store-1000005 | 0.4108 | 0.7759 | +89% |
| store-6 | 0.4138 | 0.4176 | +1% |
| store-3000007 | 0.1957 | 0.2041 | +4% |

In two of eight shops a store-wide 30% sale does nothing at all. In four it adds 1% to 7%. In two it adds 35% and 89%. The small lifts come only from the "bargain hunter" kind of shopper. The large ones come from a shop-level sensitivity that most shops are drawn without.

A retailer would say: a 30% off sale always brings people in, the question is how many and at what cost to margin. And they would add that the people it brings in are *new footfall* (they saw the sign), which the simulator cannot produce: a discount here only converts more of the visitors who were coming anyway.

### D3. What is in the range changes how many visitors ask. Fashion, fads and seasons do not

A first version of this finding said the content of the range does not matter. A test showed that was wrong, so it is corrected here.

Halving the range (every second style removed):

| Shop | Range pull (hidden) | Full range | Half the styles | A quarter |
| --- | --- | --- | --- | --- |
| store-3000007 | 0.03 | 0.1957 | 0.1886 (-4%) | 0.1726 (-12%) |
| store-2000003 | 0.10 | 0.3446 | 0.3053 (-11%) | 0.2682 (-22%) |
| store-2 | 0.14 | 0.3127 | 0.2685 (-14%) | 0.2177 (-30%) |
| store-4 | 0.27 | 0.3934 | 0.3155 (-20%) | 0.2076 (-47%) |
| store-0 | 0.45 | 0.1752 | 0.1188 (-32%) | 0.0752 (-57%) |
| store-6 | 0.49 | 0.4138 | 0.3307 (-20%) | 0.1841 (-56%) |

D4, which half is removed (script `demo_best_worst.py`; styles ranked by how often they were a first choice in the baseline run):

| Shop | Full range | Worst-selling half removed | Best-selling half removed |
| --- | --- | --- | --- |
| store-0 | 0.1752 | 0.1637 (-7%) | 0.0451 (-74%) |
| store-1 | 0.2485 | 0.2369 (-5%) | 0.1681 (-32%) |
| store-2 | 0.3127 | 0.3013 (-4%) | 0.2027 (-35%) |
| store-2000003 | 0.3446 | 0.3293 (-4%) | 0.2810 (-18%) |
| store-4 | 0.3934 | 0.3675 (-7%) | 0.1906 (-52%) |
| store-1000005 | 0.4108 | 0.3950 (-4%) | 0.2586 (-37%) |
| store-6 | 0.4138 | 0.3882 (-6%) | 0.0891 (-78%) |
| store-3000007 | 0.1957 | 0.1945 (-1%) | 0.1685 (-14%) |

So the simulator does reward carrying wanted styles: the best half of the range holds 86% to 91% of first choices, and removing it costs 14% to 78% of requests, while removing the worst half costs 1% to 7%. That is a sensible mechanism and a retailer would recognise it.

Three limits remain, all read in the code (`world/lifecycle.py` `range_appeal`, `world/choice.py` `_pull`):

1. **It counts what is in the range, never what is in stock.** "It knows the range and never the stock" is the code's own comment. A shop with the right styles listed and every shelf empty hears as many requests as one that is full.
2. **It counts each style's fixed, lifelong appeal, not how hot the style is today.** "How far a style has aged is not in it." A fad at six times its normal pull, a trend at eight times, a seasonal style at its peak: none adds one asker. They only take askers from the shop's other styles. In the base path an 8 times trend left the chance of asking unchanged to four decimals.
3. **It changes the share of visitors who ask, never the number of visitors.** Nobody comes to the shop because of what it carries.

**What this means in practice:** the simulator has no "destination product". In reality the hot shoe of the season is why new people find the shop, and the shop that gets its allocation sells them socks and a second pair too. Here the hot shoe only cannibalises.

### E1. Does more stock bring more demand? (paired runs)

The same 12 shops for the same 365 days, with the opening stock of every size multiplied by 3, or by 0.3, against an unchanged control. The owner then buys by their own rule, so the difference fades through the year: average stock over the year was 2.9 times the control in the Canadian-dollar shops and 2.2 times in the US-dollar shops for "x 3", and 0.47 and 0.75 times for "x 0.3".

| | Visits | Requests | Units sold | First choices missed |
| --- | --- | --- | --- | --- |
| Control | - | - | - | 27.7% (CAD shops), 20.4% (USD shops) |
| Opening stock x 3 | +1.4%, +1.6% | +1.3%, +2.8% | +5.4%, +6.7% | 20.3%, 15.4% |
| Opening stock x 0.3 | -0.8%, -2.8% | -1.2%, -3.1% | -4.6%, -4.5% | 33.2%, 22.6% |
| No buying at all, all year | -7.8%, -14.5% | -22.5%, -41.2% | -63.7%, -71.9% | 71.1%, 66.8% |

**More than twice the stock on the shelves brought 1% to 3% more requests.** What it did bring came from two small effects: fewer disappointed shoppers staying away afterwards (`lost_shoppers`), and fewer shoppers failing to find a style on the wall (`on_the_wall`). A full wall, a deep size run on display and a shop that looks well stocked do nothing in themselves.

Two more things show in this table:

- **A floor.** Even with about three times the stock, 15% to 20% of first choices were still missed. That part of the "lost demand" does not come from how much the shop holds: the brand was out, the delivery was late, or the style had just arrived.
- **A slow collapse without buying.** Requests fall by a fifth to two fifths when nothing is reordered, because the wall empties and disappointed shoppers stop coming. That direction is believable.

A retailer would say stock presentation sells: a broken size run on the wall puts people off, and a full one draws them. The simulator has the second-order effect (disappointment) and not the first (attraction).

## Category by category (brief sections E and F)

Status: **Active**, **Partial**, **Absent**. "Evidence" names the file read.

| Topic | Status | What the simulator does | What it cannot represent | Evidence |
| --- | --- | --- | --- | --- |
| Customer arrivals | Active | Poisson per hour from a daily expected number | Groups arriving together, a bus, a queue outside at opening | `demand/arrivals.py` |
| Hour-of-day patterns | Active | One bell curve per weekday per shop, fixed all year. Flat in 15% of shops. Baseline: sales are spread almost evenly, the busiest tenth of the day has 1.5 times the quietest | Lunch-hour and after-work double peaks, school-run lull, late-night Thursday | `world/traffic.py` |
| Day-of-week patterns | Active | Seven weekday factors, a weekend factor (quieter in some shops, up to 3 times busier in others) | Payday Fridays, the first weekend of the month | `world/traffic.py` |
| Monthly and seasonal patterns | Active | One yearly wave per shop (none, or one peak) plus named seasons: Christmas, Black Friday, Boxing week, back to school, quiet January and February | Easter, Mother's Day, Father's Day, prom, wedding season, tax-refund weeks, Canadian long weekends, sandal season, boot season | `world/calendar.py` |
| New and repeat customers | Absent | No customer has an identity. A "returner" kind exists only as a higher chance of bringing goods back | Regulars, loyalty, the 20% of customers who make 60% of sales in many independents | `world/shopper.py` |
| Customer segments | Partial | Five kinds by shop mix: usual, easy (takes anything near), exact (only the one), bargain (reacts to a discount), returner. Baseline: 67% usual, 13% easy, 9% returner, 8% exact, 4% bargain | Men, women, children, runners, nurses, tradesmen, teenagers, gift buyers, tourists. No age, sex, income or purpose | `world/shopper.py`, `assembly.py` `_shoppers` |
| Price sensitivity | Absent for list price, partial for discounts | See D1 and D2 | Any reaction to the price level, to a competitor's price, to "too cheap to be good" | `world/choice.py`, `world/markdown.py` |
| Brand loyalty | Absent | A style has a supplier id. Shoppers never see it | "Do you carry Blundstone?" Brand-led visits are a large share of independent footwear trade | Search of `simulate/` for brand in the shopper path: none |
| Size and width preferences | Partial | One size curve per shop. Seven whole shoe sizes "6" to "12", five clothes sizes. `next_size` lets some take a neighbour size | Half sizes, widths, men's and women's and kids' runs side by side, the fact that size 9 is the centre for men and 7.5 for women | `world/catalog.py`, `world/shopper.py` |
| Substitution | Active | Second choices are other styles in the same size (77% of baseline substitutes were the same size, 17% the same style in another colour or size). Baseline: 8% of requests ended in a substitute. The share ranges 1% to 21% by shop | Staff-led substitution ("we don't have that, but try this"), which depends on who is on the floor | `inventory/checkout.py`, `world/shopper.py` |
| Product discovery | Partial | `on_the_wall`: a shopper may not find a style that has been off the wall, and asks for something else | Window displays, the front table, social media, staff recommendation | `assembly.py` `WorldWall` |
| Customer requests (asked and not bought) | Active in truth, absent in records | Every first choice is written to the hidden answers. Nothing about a missed request reaches the shop's own records | Staff writing "asked for 9.5 wide" in a notebook, which is exactly the signal Jambo's product is built to capture | `truth.py`, `observations/` |
| Lost sales | Active | Counted in the hidden answers at list price | See document 15 on why this is the wrong price for part of them | `decision_table.py` |
| Returns and exchanges | Active | Return chance per shop 0% to 40%. Baseline: 18% of sales returned overall, three shops with none at all, seven shops above 30%. 72% of returns go back on the shelf. Exchanges for another size exist | Return rates that differ by product (boots vs sandals), by fit, by season (January), by gift purchase. A shop-wide 35% in-store return rate is an online figure, see below | `world/shopper.py`, `assembly.py` `WorldExchanges` |
| Special orders | Partial | `comes_again`: in about a third of shops the shop "takes the name, and calls them when a box brings what they asked for"; the shopper then comes within 4 days. The list of names is hidden: it is not in the shop's records, and the owner's ordering never looks at it. Nobody orders a pair *because* a name was taken. Search of `simulate/` for "special order", "layaway", "hold", "deposit": none | "I can get it for you by Friday", with a deposit and an order placed for that one customer: the most common save of a lost sale in independent footwear | `world/comes_again.py` (its header: "Hidden: nobody tells the owner") |
| Reactions to stockouts | Active | Leaves, takes a second choice, takes the next size (`next_size`), or looks in again later (`comes_again`: none in a third of shops; in the others up to 60% of those who left with nothing, within 3 to 21 days, up to 3 times). With `lost_shoppers`, a share of disappointed shoppers stay away for weeks | Going to a named competitor and staying there. Buying online on the phone in the shop | `world/comes_again.py`, `world/lost_shoppers.py`, `assembly.py` |
| Reactions to promotions | Partial | D2 for the lift. `patient_shoppers` (two thirds of shops): a share of full-price askers, larger the more of the shop was marked down lately (up to 50% if everything was), go home and wait 14 to 120 days for a markdown of at least 5% to 30%; if none comes they are lost. Baseline: 12,355 shoppers waited. This makes heavy discounting cost full-price sales, and is why the paired run with no markdowns earned more (document 11) | New footfall from a sale sign. A customer who waits for *the January sale* (a date), where here they wait for any markdown on that item | `world/patient_shoppers.py`, `world/markdown.py` |
| Word of mouth | Absent | No mechanism | A happy customer brings two. A bad review costs ten | Concept search |
| Reviews, social media | Absent | No mechanism | - | Concept search |
| Weather effects | Partial | One number per time zone per three days, scaling visits. A shop's reach can be negative (busier in bad weather). Nothing about which product | Boots on the first cold day, sandals on the first hot one, rain boots in rain. This is the dominant weather effect in footwear | `world/environment.py` |
| Customer memory | Partial | Shop-level only: a share of visitors is removed for a while after missed requests. Half the baseline shops (16 of 32) were drawn with this effect at zero | Any individual remembering anything. Good service growing the base | `world/lost_shoppers.py` |
| Why a specific customer chooses a specific product at a specific price at a specific time | Partial | Product: yes (appeal and stage). Time: partly (season). Price: no | - | `world/choice.py` |
| Baseline demand | Active | Visits a week drawn in three bands (30 to 149, 150 to 599, 600 to 2,400) | - | `world/business.py` |
| Product popularity | Active | Hidden appeal per style, lognormal. A few styles carry most of the demand | Popularity that is shared between shops (the same shoe is hot everywhere). Style ids are local to a shop | `world/product.py`, `world/catalog.py` |
| Product life cycles | Active | Basic, fad, slow start, seasonal | A style that comes back two years later. Carry-over styles that sell for a decade | `world/lifecycle.py` |
| Fashion trends | Partial | Per time zone, one of 8 hidden style groups is lifted or pressed for 7 to 42 days. Half the shops feel none | Trends that last years (chunky soles), trends that bring new shoppers | `world/environment.py` |
| Promotions and discounts | Active | Markdowns and short campaigns | Clearance events, "buy one get one", bundles, coupons, loyalty prices | `world/merchant.py` |
| Demand spikes | Active | "Shock" days: chance 0% to 6% a day, visits x0.05 to x8, no cause | A spike with a cause the owner knows about in advance (festival, sidewalk sale) and staffs and stocks for. See below | `world/demand_habits.py` |
| Correlation between products | Partial | Through trend groups and price mood only | Socks with shoes, insoles and polish with boots, a matching bag. A second basket item is another main item of the same kind | `assembly.py` `WorldDemand` |
| Cannibalisation | Implicit | A new style adds askers only through its fixed appeal and with diminishing effect; a hot phase of a style takes wholly from the others | A hot style that grows the pie | `world/choice.py` |
| Random noise | Active | Poisson, gamma day factors, shocks | - | `demand/arrivals.py` |

## What the baseline run shows

### Traffic is far more volatile than a real shop's, and the spikes have no cause

The day-to-day spread of visits is 44% to 120% of the mean depending on the shop (standard deviation of daily visits divided by their mean, all days, seasons included). With the weekday and the month taken out, the leftover variance is still 2 to 196 times what pure chance arrivals would give. The largest single day of each shop:

| Shop | Usual visits a day | Biggest day | Date | Times usual |
| --- | --- | --- | --- | --- |
| store-21 | 129 | 2,080 | Fri 27 Nov 2026 (Black Friday) | 16x |
| store-22 | 162 | 1,862 | Fri 1 May 2026 | 11x |
| store-2 | 239 | 2,398 | Sat 19 Dec 2026 | 10x |
| store-11 | 243 | 2,015 | Thu 28 May 2026 | 8x |
| store-4 | 246 | 1,962 | Wed 19 Aug 2026 | 8x |

The December and Black Friday days have a reason. A Thursday in late May at eight times normal and a Wednesday in August at eight times normal do not: they are "shock" draws. In a real shop a day like that is a sidewalk sale, a local festival or a marathon weekend, and the owner knew weeks ahead, ordered for it and brought in staff. In the simulator nobody knows and the next day is normal. 2,015 people through a small clothes shop in six opening hours is one every 11 seconds.

I do not have data to say what the right day-to-day spread is. This is flagged as **unvalidated and probably too wild**, and is a question for retailers (document 17).

### Shops in the same town do not share anything but weather and the calendar

With weekday patterns and slow drift removed, February to October, the day-by-day correlation of visits between two shops:

| Pairs of shops | Median correlation |
| --- | --- |
| Same time zone (129 pairs) | 0.02 |
| Different time zones (367 pairs) | 0.02 |

A few same-zone pairs correlate strongly (0.89 for store-12 and store-18) because both were drawn with a large weather reach. Otherwise every shop is an island. There is no local economy, no shared downtown event, no shared construction on the street.

### The return rate is an e-commerce figure in a third of shops

Baseline return rate by shop (returns ÷ sales): three shops 0%, twelve shops 25% to 36%. The code draws it uniformly from 0% to 40%. An in-store footwear return rate where the customer tried the shoe on is, by general industry understanding, in single digits to low teens; 30% and above is typical of online shoe sales. I could not validate this with data and did not use the test-only real dataset. It is **plausibly wrong by a factor of two or three in a third of shops** and is in document 17 as a question.

It matters because returns feed back into stock, cash and the "true demand" label, and because a model trained on 18% average returns will expect an in-store shop to behave like a web shop.

### Half the shops have no memory of disappointing anybody

16 of the 32 baseline shops were drawn with the "disappointed shoppers stay away" strength at exactly zero. In those shops, running out of stock has no effect on tomorrow's visitors. In the other 16 the largest measured loss was 21% of visits (store-18), then 17%, 17%, 9%, 8%. Nowhere can serving people well add visitors beyond the number the shop was drawn with.

## What a retailer would recognise, dispute and say is missing

| They would recognise | They would dispute | They would say we forgot |
| --- | --- | --- |
| Most people who walk in buy nothing | "Price doesn't matter? Then why do I lose customers to the outlet mall?" | Regulars and families |
| A few styles carry the shop | "A 30% sale that brings nobody new in?" | Brand asks ("do you carry...") |
| When the size is missing some take another colour, some leave | "One in three pairs coming back? I'd be out of business" | Special orders and holds |
| Christmas, Black Friday and back to school | "A random Thursday with 2,000 people and I didn't know it was coming?" | Men's, women's, kids' as separate businesses under one roof |
| A cold fad that dies in weeks | "My best shoe brings people in. That's why I carry it" | Socks, insoles, care products (the highest-margin add-ons) |
| Core styles and seasonal styles | "Weather changes what I sell, not just how many come" | The customer who checks the price online while standing in the shop |

## Paired-run results

Sixteen paired runs were made for this audit: the same 12 shops (seed 42) for the same 365 days, one setting or one group of related settings changed each time, against an unchanged control. The full table, with gross margin, units, missed first choices and cash for each, is in **document 11**. The three that bear on customers and demand:

| What was changed | Visits | Requests | Units sold | Gross margin | Reading |
| --- | --- | --- | --- | --- | --- |
| "Disappointed shoppers stay away" switched off | +8.5% (CAD shops), +6.4% (USD shops) | +3.5%, +5.9% | +2.7%, +6.0% | +1.8%, +6.0% | The only link from service to footfall costs these shops 6% to 8% of their visits |
| All markdowns and campaigns switched off | +0.5%, +0.4% | -2.8%, -3.6% | -2.6%, -3.3% | **+18.0%, +12.6%** | Discounts bring about 3% more requests and give away far more margin than that. Higher gross margin in 12 of 12 shops |
| Lasting loss of visitors switched off | 0%, +3.4% | 0%, +5.3% | 0%, +5.3% | 0%, +2.8% | One of the twelve shops had such a loss in the year |

Scripts: `ml/data/_tools/audit3/batch1.sh`, `batch2.sh`, `compare_money.py`. Summaries of every run are kept in `ml/data/audit3/summaries/` (git-ignored).
