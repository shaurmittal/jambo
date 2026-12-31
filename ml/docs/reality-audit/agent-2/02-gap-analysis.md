# Gap analysis: the real shop beside the simulated one

**Agent 2, simulator reality audit, Dec 30, 2026.** This file lays the independent picture of a real shop (`01-independent-reality.md`, lines R-001 to R-286) beside what the simulator does. It was written after the picture was saved and fingerprinted, so the picture could not be bent to fit.

## What was audited

| Fact | Value |
| --- | --- |
| Code | `ml/src/jambo_ml/simulate/` on branch `shaurya/simulation`, commit `b289c9c` |
| Settings | The list called `EVERYTHING` in `simulate/audit/dice.py` (line 84). It is the same configuration Agent 1 audits: the "sixth column" of 128 shops |
| Built but switched off in that list | `one_back`, `credit_line` (a card or bank line for short months), `seasonal_sells_out` (a brand running out of a seasonal hit) |
| Run length used by the builders | 480 days from Monday Jan 5, 2026 |

## How far my reading went (read this before trusting a verdict)

- **Read in full:** the list of every setting with its own explanation (`assembly.py`, class `WorldOptions`, about 500 lines), the audited settings list, the top of the day loop (`core/store_run.py`), how a shop is drawn (`world/business.py`), and the builders' own papers `WEAKNESSES.md` and `BESIDE-THE-ANSWERS.md`.
- **Read as a digest:** for more than 70 of the 76 files in `simulate/world/` (the list is in `05-coverage.md`), plus `troubles.py`, `record_habits.py`, `core/owner_view.py`, `observations/observed.py`, `export.py` and `decision_table.py`, I read every module description, every named number and range, every data shape and every function's description. I did **not** read the bodies of the functions. So I know what each part says it does and with which numbers. I have not checked that the arithmetic inside does what it says. Agent 1 is reading the bodies.
- **Not read:** the two largest files that tie everything together (`assembly_back_office.py`, 3,292 lines, and most of `assembly.py`), the tests, the leak-audit code, and most of the 20,000 lines of papers. Of the papers I read five in full and searched all 109 by topic.
- **"Absent" was checked by search.** For 55 real-world topics I searched every code file for the words that would have to appear. Where the table says "Absent", that search found nothing. The script is noted in `05-coverage.md`.
- **Nothing was run.** No shop was simulated for this file. Numbers quoted "from a run" come from the builders' paper `BESIDE-THE-ANSWERS.md` (32 shops, counted by them on Dec 30) and are marked so.

## The five questions, kept apart

The brief asks not to mix these up. For the simulator as a whole:

| Question | Answer |
| --- | --- |
| Is it implemented? | Far more than I predicted. File 01 has 170 real-shop lines. They are judged below in 156 table rows (some rows cover several lines): 51 present, 58 partly present, 44 absent, 2 built but switched off, 1 not measured. |
| Is the implementation correct? | **Not judged here.** I did not read function bodies or run tests. Agent 1 and the builders' own audit lane cover this. |
| Is the behaviour plausible? | Mostly, where it exists. The exceptions are flagged row by row. |
| Are the numbers supported by evidence? | **Almost none are.** The code says so itself, in nearly every file: "Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset." About 25 numbers are a founder's estimate or one shop owner's words. The ranges were made wide on purpose so that the truth probably lies inside. |
| Have the outputs been checked against real shops? | Against one founder's estimates (32 shops, most fit) and loosely against one chain of 40 stores, which the builders chose not to steer by. Not against any independent shop's data. |

## Verdict words

| Word | Meaning |
| --- | --- |
| **Present** | The simulator does it, in the audited settings. |
| **Some shops** | Present, but each shop draws whether it has it. |
| **Partial** | Part of the real behaviour is there. The row says which part is missing. |
| **Off** | Built, and switched off in the audited settings. |
| **Absent** | Nothing in the code represents it. |

## Priority words (from the brief)

**P0** could make a test of Jambo's AI give a wrong answer. **P1** distorts an important business decision. **P2** adds realism in situations that matter. **P3** is detail with little effect. **Skip** is complexity that does not serve Jambo. Each row gives the reason in a few words. Priorities are my judgement.

---

## 1. The shop itself

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-001 | Several different kinds of shoe shop | A shop is "footwear" or "apparel", half each. Nothing else: no comfort, running, kids', work-boot or sneaker shop. Shops do differ, widely, in size, price level, range, how seasonal they are and how their shoppers behave, but those are drawn separately and not as recognisable kinds. A shop never sells both shoes and clothes. (`world/business.py`) | Partial | **P1.** Seasons, repeat buying and supplier power go together by shop kind in life. Here a "kids' shop" pattern (August is the year) can only arise by chance. A model tested here has never met a recognisable shop type. |
| R-002 | Owners often have 2 or 3 shops | Every shop stands alone. No shared owner, stock, staff or cash. | Absent | **P2.** Single shops are Jambo's first customers. Needed before selling to owners with several. |
| R-003 | One sale needs many pairs behind it; widths and half sizes | Shoes come in **7 whole sizes, 6 to 12, one scale**. No half sizes, no widths, no separate men's, women's and children's runs. Clothes come in 5 sizes. Shops hold a few of each size (middle shop: 3 pairs a size on day one, per the builders' count). | Partial | **P0.** See finding F-1 below. A real colour has 13 to 20 or more size-and-width boxes; here it has 7. Every size therefore sells more often than in life, which makes size-level forecasting look easier than it is. The builders measured an item selling 1.9 times as often as in a real chain and accepted it. |
| R-004 | Stock turns 2 to 3 times a year | Not reported directly. Shops open with 20 to 45 weeks of expected sales in stock and money together (`level_shelves.py`), and opening cover of 3 to 40 weeks (`catalog_habits.py`). That is consistent with slow turns. | Present | Fine. Worth one measured number from a run. |
| R-005 | The stockroom is a hard limit | No limit on how much a shop can hold. The search for storage, stockroom or shelf space found nothing. | Absent | **P2.** Over-buying has a cash cost here and no space cost. Matters most for small city shops. |
| R-006 | Location type shapes everything | No location. Four time zones (two US, two Canadian) stand in for regions. No mall, main street, tourist or college town. | Absent | **P2.** Its effects (rent, hours, footfall shape) are partly drawn at random instead. Cheap win: a location label that leans several of those draws together. |
| R-007 | New shops fail; old ones have survived | 1 to 3 shops in 10 are new openings, with fewer visitors at first, a poorer eye and less money (`new_openings.py`). The rest start "in the middle of their life", with records already a little wrong and loans part-paid. | Present | Good. One of the better-built parts. |
| R-008 | Most old shops close by retirement | Shops close when the landlord or staff have waited 30 to 90 days for money, or when 1 owner in 5 gives up after 6 months of failed rescues (`fixed_costs.py`, `rescues.py`). No retirement, no sale of the business, no lease ending. | Partial | **P3.** Closure for money reasons is what matters to Jambo. |
| R-009 | A closing sale, then the end | The owner who closes on purpose runs a last sale of 30% to 60% off for 28 to 56 days and buys nothing. | Present | Good. |
| R-010 | Other ways of selling (web, events, repair) | One till, one door. | Absent | **P2.** A shop with a website loses stock with no shop sale. Common enough to plan for. |
| R-011 | Neighbours matter | No competitor exists as a thing. 3 shops in 10 suffer one "lasting loss" of 15% to 60% of visitors, sudden or gradual, half of them permanent (`lasting_loss.py`). The cause is never stated, on purpose. | Partial | **P2.** The effect is there; a gain (a competitor closing) is not. |

## 2. The owner

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-020, R-021 | Owner sells on the floor, works 50+ hours | The owner is a set of evening decisions. The owner's time is never short. | Absent | **P1.** See finding F-4. Everything the owner "does" (count, re-price, order, check bills) happens fully, every time it is due. |
| R-022 | Owner rarely away; shop drifts when they are | No absence, illness or holiday. | Absent | **P3** as a rare event. But see R-020: the general lack of any limit on attention matters more. |
| R-023 | Owners stop paying themselves | Three kinds of owner pay (steady, into stock, as it comes); three in four stop taking pay while the books show a loss; new owners take nothing for 2 to 12 months (`owner_pay.py`). | Present | Good. Better than I expected. |
| R-024 | Buys by gut and habit | The owner follows a re-order rule, with a "hand of their own": three owners in four change some orders away from the rule, round to tens or dozens, and distrust some slow items for a while (`habits.py`). | Present | Plausible. The *rule itself* is tidy; see R-032. |
| R-025 | Over-buys when credit is easy | Owners order against 1 to 8 weeks of sales not yet made, as far as suppliers allow (`supplier_credit.py`). A wrong guess of footfall (0.5 to 2 times the truth) sizes the opening stock. | Present | Good. |
| R-026 | Resists markdowns | Markdown after 20 to 180 days without a sale; up to half of such items keep full price anyway; a quarter of owners never go deeper (`habits.py`, `markdown_steps.py`). | Present | Good. |
| R-027 | Round prices, fixed steps | Prices end in .99, .95, .00 or .50 by shop; discounts in whole percents; steps of 10% to 30%. | Present | Good. |
| R-028 | Loyal to brands, then drops them | An owner drops slow *items*, never a brand. A supplier never drops a shop except by stopping credit. | Partial | **P2.** See R-125. Losing a whole brand overnight cannot happen. |
| R-029 | Wide spread of skill | One hidden "careful" score per owner leans a dozen habits together, at half strength (`owner_types.py`). Plus an "eye" for what will sell, 0 to 0.9. | Present | Good. The half strength is a guess. |
| R-030 | Favourites and blind spots | A "taste" that counts for or against an item when dropping; beliefs about new styles that are wrong in a consistent way. | Present | Good. |
| R-031 | Over-covers core sizes | Not as a habit. The buyer has an estimated size share with a persistent error. | Partial | **P3.** |
| R-032 | The same owner is inconsistent | Every habit is drawn once and kept "for good". The only inconsistency is the share of orders that differ from the rule, drawn fresh each time. No mood, no good and bad weeks, no trade-show optimism, no tiredness in December. | Partial | **P1.** A real owner's worst decisions cluster (a bad month, a persuasive rep). Here an owner's errors are a steady drizzle. A model learns that an owner is a stable machine with noise. |
| R-033 | Big buys on the trade's calendar | Present and detailed: orders for a season go in 4 to 8 months ahead, before the brand's book closes; everyday re-orders on fixed evenings by brand (`season_orders.py`, `order_days.py`). | Present | Good. A founder gave the 4 to 8 months. |
| R-034, R-286 | Winding down toward retirement | No. Owners do not age or change over a run. | Absent | **P3.** |
| R-035 | Family in the business | 1 shop in 10 pays no wages ("run by the family", `world/costs_of_sales.py`). | Partial | Fine. |
| R-036 | Stock bought for particular customers | No customer is known to anyone. | Absent | **P3.** |

## 3. Staff

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-040 to R-048, R-051, R-052 | A handful of individuals who differ, leave, learn, sell second items, cap how many customers can be served, and make more mistakes when new | **Staff exist only as a wage bill.** There are no people, no rota, no skill, no turnover, no training. The code says of cutting hours: "The shop is open as long as before and nobody is served differently" (`assembly.py`, note on `cuts_hours`). The search for seller, commission, bonus, queue and capacity found nothing. | Absent | **P1.** See finding F-3. Three consequences: (a) cutting staff hours saves money and costs no sales, which is false and would teach a system that labour is free to cut; (b) sales are never capped by service, so a busy Saturday converts as well as a quiet Tuesday, against the research; (c) mistakes do not cluster around new hires or busy days. Jambo's own product has a Schedule page, so the link from staffing to sales will matter to it. |
| R-049 | Staff steal in episodes tied to a person | Stock vanishes one unit at a time, at a fixed chance per unit per day for each shop; 70% labelled theft, 30% damage (`troubles.py`). No episodes, no person. | Partial | **P2.** A steady trickle is easy to model and unlike life. Matters for the reconciliation feature. |
| R-050 | Staff discount, "take ten off" | Every sale is at the published price. | Absent | **P2.** Real tills show prices paid that match no published price. |
| R-043, R-044 | Pay schemes and supplier bonuses steer what is recommended | Absent. | Absent | **Skip** for now. Real, but it would be modelling noise the till cannot explain anyway. |

## 4. A day and a week

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-060 | Hours by location and season | One opening and one closing hour per shop, the same every day of the run. 12% of shops shut Sundays, 8% Mondays; holidays closed by shop (`calendar.py`). | Partial | **P3.** |
| R-061 | Saturday is big; mornings quiet | Each shop has its own week and its own hourly shape. Fridays to Sundays are busier in the middle shop by only 5% (builders' count); a founder said "busier" and chose to leave it. | Present | Worth a second opinion from a retailer: is a middle shop's weekend really only 5% busier? |
| R-062 | Deliveries wait to be opened, checked, tagged | **A box is on the shelf and for sale the moment it arrives**, before the first shopper of that day (`core/store_run.py`: "During the day deliveries come first"). | Absent | **P2.** See finding F-6. In a busy week real goods sit for days. Here December deliveries are instantly sellable. |
| R-063 | Receiving is where records first go wrong | A delivery is typed in wrong with a chance of 0.5% to 12% by shop, by 1 to 6 units, leaning over or under by shop (`record_habits.py`). | Present | Good. The rate does not rise when the shop is busy. |
| R-064 | Display shoes | Absent. | Absent | **P3.** |
| R-065 | Mis-mates and wrong boxes | A pair goes back in the neighbouring size's box after 1% to 15% of requests, by shop; existing shops start the run with records already wrong (`wrong_boxes.py`). | Present | Good, and unusual. A founder's 35 to 65 wrong records in 100 at a count was matched at 56. |
| R-066 | Untidy stockroom predicts loss | The careful-owner score does not lean the record-keeping habits (they are drawn separately in `record_habits.py`). | Partial | **P2.** A careless owner here is not more likely to have bad records. Easy to link. |
| R-067 | Cash drawer over and short | No cash drawer. All takings go straight to the bank. | Absent | **P3.** |
| R-068 | Counts are rare, then a jump | Most owners count the whole shop once or twice a year, often just after Christmas; some look into a few odd sizes nightly; staff fix a record when a shopper asks for a pair the till says is there (`stock_counts.py`). | Present | Good. A founder gave "once or twice". |
| R-069 | Returns land in three piles | Returned pairs are 90% resaleable (by shop), else written off on the spot. Resaleable ones go back at full price. | Partial | **P2.** No clearance pile, no "send back to supplier". |
| R-070 | Holds, layaways, special orders | Half of shops take a name and call when the size comes in (`comes_again.py`). The pair is not held and nothing is ordered for the person. | Partial | **P2.** See U-02 and U-03 in file 01b, and N-3 in file 03. |
| R-071, R-072 | Admin squeezed into gaps; fixed weekly rhythm | Order evenings are fixed by brand. Bills are paid on the day they fall due if money allows; nothing is late by accident. | Partial | **P2.** Late payment only ever means "could not pay". |

## 5. Customers

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-080 | Many visitors do not buy | Yes. The share who ask for something is 5% to 65% by shop; in three shops in four some visitors only try on. Middle shop: 19 in 100 who come in buy (builders' count). | Present | The level is a guess; no real figure exists to check it. |
| R-081 | Regulars come back for the same shoe | **No customer has an identity.** The code says: "A visitor comes once and nobody knows them again" (`shopper_types.py`). Each visit is a fresh draw. | Absent | **P1.** See finding F-5. No replacement cycle, no loyal buyer of one model, no family. Loyalty exists only as a shop-wide memory of disappointment. |
| R-082 | A quarter of unmet size demand moves to the next size | 0% to 25% of shoppers whose size is gone take the next size of the same shoe, mostly a size up (`next_size.py`). | Present | The range's top equals the research figure, so the average shop is well under it. Small point. With only whole sizes a "next size" is a bigger jump than a real half size. |
| R-083 | A missing size mostly loses the sale | Yes. First wishes missed: about 34 in 100 across 128 shops, which the builders found is two kinds of shop: about 27 in 100 where the shop has money, and 55 where it does not (`docs/world/WHY-MISSED.md`). Three misses in four are "the shoe was there, that size was not". In half of shops the ordinary shopper never takes a different shoe instead. | Present | **Ask a retailer.** About a quarter to a third of shoppers not getting their first choice is the single most important output number, and nobody outside the team has confirmed it. |
| R-084 | The shop orders the size in; the sale comes a week later at a thin margin | Shoppers may come back by themselves or be called when a box arrives (in two shops in three). The shop never orders for a person and never buys a single pair from the brand's website. | Partial | **P1.** The save-the-sale order is one of the first things a real owner would want Jambo to prompt. It cannot be tested here. |
| R-085 | Shoppers compare with the brand's online price | Some visitors "try on with no wish to buy here" (5% to 60% of non-askers, in three shops in four). A regional "mood for cheap or dear goods" shifts demand. No online price exists. | Partial | **P2.** |
| R-086 | Families and groups | Up to 30% of shoe shoppers want a second item, in the **same size**. So no parent buying for three children. | Partial | **P2.** Back-to-school lumps are missing. |
| R-087 | Asking for a discount | Absent. | Absent | **P3.** |
| R-088 | Some wait for the sale | Yes, in two shops in three: the more of the shop was marked down lately, the more hold back, and some return when their shoe is reduced (`patient_shoppers.py`). | Present | Good. |
| R-089 | Returns | Return chance 0% to 40% by shop; 14 pairs in 100 in the middle shop (builders' count). 2 to 4 shops in 10 take nothing back at all, around a founder's "three in ten" (`world/operations.py`). The builders list the rate as never confirmed. | Present | **Ask a retailer.** 14% of pairs coming back to a physical shoe shop looks high to me, but I found no figure for small shops. |
| R-090 | Worn shoes come back | 10% of returns are "worn" or "damaged" and written off. | Present | Fine. |
| R-091, R-092 | Word of mouth; silent loss of let-down customers | A shop-wide memory: the more shoppers lately left with nothing, the more of the rest stay home, fading over 14 to 90 days (`lost_shoppers.py`). No gain from doing well. | Partial | **P2.** Only the down side exists, and it heals fully. A real reputation also builds. |
| R-093 | Cash and card | A card fee of 1% to 3.5% on all sales. No cash, no payout delay. | Partial | **P3.** |

## 6. Where demand comes from

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-100 | Mostly zeros at size level | Yes, though less sparse than life: see R-003. | Partial | Part of **P0** finding F-1. |
| R-101 | Sizes follow a bell | Each shop draws one of three shapes for its sizes: **flat** (every size equally wanted), peaked, or two-humped, each a third of shops (`world/business.py`). | Partial | **P0**, with F-1. A flat size curve does not exist in a real shop. In a third of the simulated shops the end sizes sell as well as the middle ones, so "leftovers are end sizes" (R-142) does not happen there. |
| R-102 | Each shop has its own bell | Yes: centre and width are drawn per shop, and styles can lean large or small. | Present | Good. |
| R-103 | Back-to-school peaks by local school date | A back-to-school season from Jul 25 to Sep 12, highest around Aug 18, on the same dates everywhere; each shop draws how strongly it feels it (`calendar.py`). | Partial | **P2.** Real peaks move by district by up to a month. A model here learns one date. |
| R-104 | Tax-refund season | Absent. | Absent | **P2.** A real, large, date-driven effect for lower-income shops. |
| R-105 | Weather moves boots and sandals | **Weather changes how many people come and nothing else.** The search confirmed it: the weather factor is used only on visits. Seasonal styles are wanted "in their season", and a season begins on the same date every year (`core_styles.py`). | Partial | **P1.** See finding F-2. The real uncertainty in a boot order (will it be cold in October?) does not exist. Seasons here are a calendar. |
| R-106 | Model changes: the 14 becomes the 15 | Suppliers stop making up to 40% of their shoes a year and shops bring in new collections, but a new style is not the successor of an old one, and nobody marks the old one down "everywhere at once". | Partial | **P2.** |
| R-107 | A few hot styles; brands ration them | Styles are very unequal (a best seller sells about 5 times a normal shoe per size, by the builders' count). Suppliers run out of sizes for weeks (`supplier_stock.py`). Rationing of a seasonal hit is built (`seasonal_sells_out`) but **off**. | Off | **P1.** Turn it on, or say why not. A founder said big hits are often gone at the brand. |
| R-108 | Trends arrive fast from outside | Regional trends lift a group of styles 1.5 to 8 times for 7 to 42 days, shared by shops in a time zone (`lifecycle.py`). Style numbers are local to each shop, so the *same shoe* is never hot in two shops. | Partial | **P2.** |
| R-109 | Local events | Absent, except shop-level random "shock days" (up to 6% of days, visits times 0.05 to 8). | Partial | **P3.** |
| R-110 | Sales are not demand | Core to the design. The truth (who asked for what) is kept in hidden tables that an export never contains. | Present | This is the simulator's main strength. |
| R-111 | Sales lost to stock that cannot be found | A wrong box or wrong record does lose sales here. | Present | Good. |
| R-112 | Products take sales from each other | Yes: shoppers choose among what is offered; a discount on one moves some from another unless `price_replay` pins tastes. | Present | Good. |

## 7. The world outside

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-120 | Weather has two separate effects | One of the two (visits). See R-105. | Partial | With F-2. |
| R-121 | Shops in a town share good and bad weeks | Shops in one time zone share weather, trends and price mood; all shops share a supplier's bad fortnights. But there are only 4 regions, and shock days and momentum are drawn per shop. | Partial | Good enough. My prediction that shops would be fully independent was wrong. |
| R-122 | Sales-tax holidays | Absent. | Absent | **P3.** |
| R-123 | Tariffs raise costs on a date | Yes: brands issue new price lists once or twice a year, 3% to 7% on some styles, and 1 year in 5 is a "year of tariffs" for every brand at once (`price_rises.py`). Stock on its way keeps its old cost. | Present | Good. A founder gave the sizes. |
| R-124 | Small shops are last in a shortage | No shop is favoured or disfavoured by a supplier. A supplier's trouble hits all its shops alike. | Partial | **P2.** See R-162. |
| R-125 | A brand cuts off its small stockists | Cannot happen. "A brand sells direct" appears only as one unnamed cause of fewer visitors. | Absent | **P1.** Losing the best brand is among the biggest shocks a real shop faces, and a system that leans on "last year's best brand" should be tested against it. |
| R-126 | The economy hits shops unevenly | A regional mood toward cheap or dear goods, lasting 45 to 180 days. | Partial | Fine. |
| R-127 | Online never closes | See R-085. | Partial | **P2.** |
| R-128 | Street dug up | See R-011 (lasting loss). | Present | Good. |
| R-129 | Paydays | Absent. | Absent | **P3.** |

## 8. Stock

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-140 | Brand, style, colour, width, size | Supplier, style, colour, size. No width, no category (boot, sandal, trainer), no gender. | Partial | **P0/P1.** No category means nothing lets a model, or an owner, say "boots". See F-1 and F-2. |
| R-141, R-142 | Broken size runs; leftovers are end sizes | Runs do break (sizes sell at different rates). But see R-101: in a third of shops all sizes are equally wanted. | Partial | With F-1. |
| R-143 | Two thirds of records wrong | 56 in 100 wrong at a yearly count (builders' count), against a founder's 35 to 65. | Present | The level fits the one estimate available. |
| R-144, R-246 | Errors are worst when busy and complex | Each error has a fixed rate per shop. Wrong boxes scale with the number of requests, which is a fair cause. Nothing gets worse in December or with a full stockroom or a new hire. | Partial | **P2.** See finding F-7. Errors here are independent drizzle, so they average out. Real ones bunch. |
| R-145, R-146 | Loss about 1.5% of sales, in shoe-specific ways | Tuned so the middle shop loses about 1% as many units as it sells. One unit at a time. | Partial | **P2.** |
| R-147 | Stock goes physically stale | Demand for a style fades with age. The pair itself does not degrade. | Partial | **P3.** |
| R-148 | Informal transfers between sister shops | Absent (no sister shops). | Absent | With R-002. |
| R-149 | Several exits for old stock | Markdowns in steps; then leftovers of a dropped item leave in bulk 4 to 26 weeks later for 5% to 50% of cost; 1 owner in 10 never clears (`level_shelves.py`). No return to supplier, no charity. | Present | Good. |
| R-150 | Buying others' closeouts | Absent. | Absent | **P2.** It is one of the "supplier offers" Jambo says it will evaluate. |
| R-151 | Core and seasonal are different problems | Yes: about 4 styles in 10 are core, the owner can mistake one for the other, seasonal ones are bought once (`core_styles.py`). A founder gave the 40%. | Present | Good. |
| R-152 | Holding cost | Not charged to any shop. The comparison tool adds an assumed 20% a year afterward. | Partial | Fine, as long as it is stated. |

## 9. Buying and suppliers

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-160 | Seasonal stock ordered 6 to 10 months ahead | Yes, 4 to 8 months, with the brand's book closing and the owner ordering in the last days (`season_orders.py`). | Present | Good. My prediction was wrong. |
| R-161 | Booking early earns price, time to pay or freight | No reward for booking early. | Absent | **P1.** See finding F-8. Without it the simulated owner has no reason to commit early except availability, and a system here would rightly advise "never pre-book", which is wrong in life. |
| R-162 | Those who booked are served first | Orders made ahead are "never asked about" for stock: they always can be filled. In-season refills can be refused. | Partial | Reasonable. |
| R-163 | The re-order may be impossible | Yes: suppliers run out of a size for weeks, stop styles, refuse within 1 to 5 days and say when there is more (`supplier_stock.py`). The supplier's answer is recorded but **left out of exports** as "usually an email". | Present | Good. Note that a model then cannot see why an order was cancelled, which is realistic. |
| R-164 | Late, short, cancelled | Yes, by kind of brand: established brands late on 5% to 26% of boxes, small ones 14% to 44% (`supplier_kinds.py`). A founder gave the middles. | Present | Good. |
| R-165 | Ship window and cancel date | Two owners in three cancel what is still missing 7 to 90 days after the promised day (`late_orders.py`). | Present | Good. |
| R-166 | Minimum orders; small accounts dropped | Smallest order of $100 to $1,000 at 8 brands in 10; minimum pairs for a new style; the owner tops the order up with what sells (`smallest_order.py`). Founders gave the sums. No yearly minimum, no dropped accounts. | Partial | Good on orders. See R-125 for dropped accounts. |
| R-167 | Pre-set size packs | Packs of 1 to 12 of a size, and optional mixed-size cartons in a fixed ratio with quantity discounts (`cartons.py`). | Present | Good. |
| R-168 | Terms of 30 to 90 days, early-payment discount, seasonal dating | Days to pay are 0 to 60 by supplier. **No discount for paying early and no dating.** | Partial | **P1.** See finding F-8. |
| R-169 | Credit limit; late payers put on hold | Yes: a limit in weeks of purchases, cash-on-delivery after 5 to 45 days late, nothing shipped after a further 10 to 60, trust back after 30 to 180 clean days (`supplier_credit.py`). | Present | Good, and important. |
| R-170 | The rep: quotas, favours, swaps, suggested orders | No rep. | Absent | **P2.** See U-08 in file 01b, and N-5 in file 03. The rep is where most "offers" come from. |
| R-171 | Brand price floors | Absent. Any item can be marked down at any time. | Absent | **P1.** A markdown recommendation that breaks a brand's price rule can cost the shop its account. A system tested here never meets the constraint. |
| R-172 | Channel-exclusive colours | Absent. | Absent | **Skip.** |
| R-173 | Dozens of suppliers | 1 to 60 per shop; middle shop 9 (builders' count). One owner said 30 to 40 for a larger shop. | Present | Fine. |
| R-174 | Marketplaces with free returns on first orders | Absent. | Absent | **P3.** |
| R-175 | Defectives returned for credit | Only billing errors earn credits. Goods never go back. | Absent | **P2.** |
| R-176 | Buying by category, not brand | No categories. | Absent | With F-2. |
| R-177 | Costs rise between seasons | Yes (R-123). | Present | Good. |

## 10. Prices and markdowns

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-190 | The brand sets the starting price | Each shop sets price as cost times its own markup (1.2 to 4 times). A brand's list changes cost and "full price" together later, but two shops selling the same brand need not agree on a price, and in fact never sell the same shoe. | Partial | **P2.** Real margins on branded goods cluster near half. Here they range from 17% to 75% of price by shop. |
| R-191 | Half to three quarters sells at full price | Not measured here. Of seasonal stock, 53% is sold by season's end in the middle shop (builders' count), against an owner's expectation of 70%. | Unknown | **Ask a retailer**, and measure the full-price share from a run. |
| R-192 | Markdowns on calendar dates | By days without a sale, not by date. Short campaigns exist. No "January sale". | Partial | **P2.** Real clearance is seasonal and store-wide; here it trickles item by item. |
| R-193 | Timid then deep | Yes (`markdown_steps.py`). | Present | Good. |
| R-194 | Coupons, loyalty, bundles | Campaigns for the whole shop or part of it. Recorded with a discount field. | Partial | Fine. |
| R-195 | Forced to match the brand's site | Absent. | Absent | **P2.** |
| R-196 | Some stock sells at no price | The ordinary shopper reacts to a price cut in only about 3 shops in 8 (half of shops draw "no reaction", and a quarter draw a product rule of "none"; `world/shopper.py`, `world/product.py`). In the rest, only the bargain-hunting kind of shopper reacts, in the shops that have that kind. Shoppers who were waiting for a markdown also come back. | Present | **Ask a retailer.** In most simulated shops a markdown moves little. The owner who answered said older goods do move after one. The builders' own note says one shop cannot settle the share, and nobody chose it. |
| R-197 | Markdowns teach waiting | Yes (R-088). | Present | Good. |
| R-198 | Own-label goods | Absent. | Absent | **Skip.** |

## 11. Money

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-210, R-211 | Thin margins; staff then rent | Rent mostly 5 to 12 of 100 dollars sold and staff 15 to 25 (founders' numbers); measured at 9 and 19 in the middle shop. 51 of 128 shops lose money before the owner's pay. | Present | Fits the founders' estimate. |
| R-212 | Rent structure | Monthly rent, rising 1% to 10% a year in 8 shops in 10; 1 owner in 10 owns the building. No percentage rent. | Present | Fine. |
| R-213 | Cash is lowest before the best season | Follows from season orders and bills. | Present | Not measured; worth one chart from a run. |
| R-214 | Under a month of cash | Owners like 1 to 16 weeks in the bank; the middle shop holds about 8 weeks after half a year, against a founder's 3 to 6. | Partial | The builders flagged this themselves and judged it small. |
| R-215 | Bank line, cards, advances | A card or credit line is built (`credit_line.py`) and **off**. A bank loan can be asked for in a rescue (the bank says yes 55% of the time, 20% if a bill is late). | Off | **P1.** A founder described stretching what is owed with cards for one to two months as the *first* thing owners do. With it off, shops go from "fine" to "cannot pay" too abruptly. |
| R-216 | Choosing whom to pay | Landlord, staff, bank and carrier are always paid before any supplier. Among suppliers there is no choice by importance. | Partial | **P1.** "Supplier payment prioritisation" is on Jambo's list. The simulated owner never makes that choice, so there is nothing to compare a recommendation with. |
| R-217 | Early payment earns 2% | Absent (R-168). | Absent | With F-8. |
| R-218 | Sales tax held then paid | Absent. | Absent | **P2.** Makes simulated cash look calmer than real cash. |
| R-219 | Card money arrives later, net of fees | Fees monthly; no delay; no clawbacks. | Partial | **P3.** |
| R-220 | Gift cards and store credit | Absent. Refunds are always money. | Absent | **P3.** |
| R-221 | Owner's money in and out | Yes: pay, taking home what is over, and half of owners can put in 1 to 12 months of bills from their own pocket. | Present | Good. |
| R-222 | Surprise one-off costs | Absent. | Absent | **P3.** |
| R-223 | Personal guarantee keeps a dead shop open | The owner's own money delays the end. No guarantee as such. | Partial | Fine. |
| R-224 | Books a month late | The owner "looks at the books" every 4 to 13 weeks, and sees them exactly. | Partial | **P2.** The owner's view of profit is never wrong, only infrequent. |

## 12. Records

| ID | Real shop | In the simulator | Verdict | Priority and why |
| --- | --- | --- | --- | --- |
| R-240 | Many shops track stock on paper or not at all | Every shop has a complete till system: every sale itemised to the size, every order, receipt, bill and price change, and a stock figure every night. | Absent | **P0 for honesty of claims, P1 for the product.** See finding F-9. The simulator describes the *best-equipped* kind of shop. That is fine if Jambo only sells to such shops, and it should be said. |
| R-241 | Wrong size rung; a "miscellaneous" button | Wrong size or colour of the same shoe on up to 4% of sales, in three shops in four (`wrong_rings.py`). No sale without an item. | Partial | **P2.** The catch-all button is common in life and breaks stock records in one direction. |
| R-242 | The same item under different names | One clean ID everywhere. | Absent | **P1 for the product, not for the model.** Matching supplier lists to till items is real work that Jambo's import step will meet in the first pilot. The simulator cannot rehearse it. |
| R-243 | Unrecorded exchanges | Exchanges are always rung as a return and a new sale. | Absent | **P2.** |
| R-244 | Supplier bill errors | Yes: wrong units or price, too high or too low, credits that come late, in part, or never (`supplier_habits.py`, `billing.py`). | Present | Good. |
| R-245 | Truth spread over many systems | One set of tables. | Absent | With R-242. |
| R-246 | Worst when busiest | See R-144. | Partial | With F-7. |
| R-247 | A count resets the record | Yes, as adjustment rows. | Present | Good. |
| R-248 | The reason for a low price is lost | Every sale carries its discount. | Partial | **P3.** |
| new | Missing and duplicate sales | Late entry of a day's last sales (up to about 20 days a year in the worst shops) is modelled with care. **A sale is never lost and never entered twice.** | Partial | **P2.** |

## 13. Loops

| ID | Loop | In the simulator | Verdict |
| --- | --- | --- | --- |
| R-260 | The cash squeeze (slow season → late bills → supplier hold → no stock → lower sales) | **Every link exists**: sales fund cash, bills fall due, late bills cost credit, a stopped supplier sends nothing, empty shelves lose sales and then shoppers. I did not trace a shop through it; Agent 1's case studies should. | Present |
| R-261 | The broken-size spiral | Present, weakened where size demand is flat (R-101). | Partial |
| R-262 | The record spiral (wrong record → no re-order → "no demand") | Present. Staff correcting a record when asked breaks the loop in some shops, as in life. | Present |
| R-263 | The cautious-buyer trap | Half present: buying less leaves a shop short. The supplier making less because shops booked less is absent. | Partial |
| R-264 | The markdown habit | Present (patient shoppers). | Present |
| R-265 | The staffing loop (fewer hours → worse service → fewer sales) | **Broken.** Fewer hours cost nothing. | Absent |
| R-266 | The good loop (pay early → goodwill → better deals) | Absent. A shop that pays on time gets nothing for it beyond keeping its credit. | Absent |
| R-267 | The reputation loop | Down side only (R-091). | Partial |

The chain in the brief (bad weather → less footfall → cash pressure → late payment → less credit → no stock → missing sizes → lost customers → lower revenue) **can happen here, link by link.** The one caveat is the first link: weather here is a three-day wobble in visits, too small and short to start the chain by itself. A lasting loss of visitors or a wrong opening guess is what starts it.

## 14. Over several years

| ID | Real shop | In the simulator | Verdict |
| --- | --- | --- | --- |
| R-280 | Brand list turns over | Items turn over; brands do not. | Partial |
| R-281 | The customers age with the owner | No customer has an age or an identity. | Absent |
| R-282 | Rent steps up at lease renewal, the usual moment to close or move | Rent rises a little every year in 8 shops in 10. No lease, no renewal date, no move. | Partial |
| R-283 | Owners learn slowly | Owners do not learn. Each habit is fixed for the run. The only learning is statistical: the owner sees more sales history. | Absent |
| R-284 | Last year's problems carry over | Yes: stock, debts, lost credit, lost shoppers and wrong records all carry forward within a run. Nothing resets at a year end that I found. | Present |
| R-285 | Success leads to a second shop | Absent. | Absent |
| run length | Several years | The builders' runs are 480 days. Slow effects (the shop's drift over 250 to 500 days, rent rises, a second season of the same style) have barely one cycle to show. | Partial |

---

## The nine findings that matter most

These are the gaps I would raise first. Each says what, why it matters, and what would settle it.

**F-1. Shoes come in seven sizes. (P0)**
A simulated shoe has 7 whole sizes on one scale. A real one has half sizes, often widths, and separate men's, women's and children's runs: 13 to 20 or more boxes per colour. A third of simulated shops also want every size equally, which no real shop does. Effect: each size sells more often than in life, so forecasting a size looks easier; "broken runs" are milder; the cash needed per style is lower; and pack sizes bite less. The builders measured items selling 1.9 times as often as in a real chain and accepted that gap. I think the size structure is a main cause, and I found no paper that connects the two. *Settle it:* ask two retailers how many size-and-width boxes a typical style has and what share of a style's sales the two middle sizes take; then decide whether to add half sizes and drop the flat curve.

**F-2. Seasons are a calendar, and there are no kinds of product. (P1, P0 for seasonal forecasts)**
Nothing is a boot, a sandal or a trainer. A seasonal style is wanted from a fixed date, the same every year, and weather changes only how many people walk in. So the hardest real problem in seasonal buying, an order placed in spring for an autumn nobody can forecast, is replaced by a date a model can learn after one year. *Settle it:* give seasonal styles a kind (cold-weather, warm-weather, school, dress) and let the regional weather move the start and strength of each kind's season.

**F-3. Staff are a wage bill and nothing else. (P1)**
Cutting hours saves money and loses no sales. Busy days convert as well as quiet ones. No one's skill, absence or leaving changes anything. Jambo's own product schedules staff, so sooner or later it will reason about this link, and here the link says labour is free to cut. *Settle it:* at minimum, let the share of visitors served fall when footfall per paid hour is high.

**F-4. The owner never runs out of time. (P1)**
Every count, price change, order, bill check and markdown review happens in full on the evening it is due. A real owner does these when the shop is quiet, and not at all in December. This makes simulated shops more orderly than real ones at exactly the times that matter, and it means advice is competing with an owner who is never behind. *Settle it:* a nightly budget of attention that shrinks on busy days, with tasks left undone when it runs out.

**F-5. No customer is a person. (P1)**
There are no regulars, no replacement cycle, no family buying together, no one who can be recognised. Loyalty exists only as a shop-wide mood that sours and heals. Effect on Jambo: any demand that repeats because *people* repeat (the runner who buys the same model every eight months) is absent, and so is the long-term value of not letting a regular down. *Settle it:* this is expensive to build. A cheaper step is a pool of returning shoppers per shop with a favourite style and a repurchase interval.

**F-6. A delivery is for sale the minute it arrives. (P2)**
*Settle it:* a delay from arrival to shelf, longer on busy days.

**F-7. Record errors are steady drizzle. (P2)**
Each kind of error has a fixed rate per shop. Real errors bunch around busy weeks, new staff and full stockrooms, which is also when sales are highest. A reconciliation feature tested here faces an easier, more even problem. *Settle it:* lean the error rates with footfall and with the careful-owner score.

**F-8. The supplier's side of the deal is thin. (P1 for three of Jambo's nine tasks)**
There is no reward for booking early, no discount for paying early, no seasonal dating, no closeout offer, no rep, no favour for a good account, no brand price floor, and no dropped account. What exists (late boxes, shortages, minimum orders, credit holds, bill errors, price rises) is good. But "supplier offer evaluation" and "supplier payment prioritisation" are on Jambo's list, and the simulator contains almost nothing to evaluate or prioritise: one kind of offer (a quantity discount on mixed-size cartons) and one rule of payment (everyone else first, then suppliers as bills fall due). *Settle it:* early-payment discount and pre-season discount are a few lines each and change the owner's real trade-offs.

**F-9. Every simulated shop keeps perfect-format records. (P0 for what may be claimed)**
Each shop has an itemised till, a nightly stock figure and complete purchase records with one clean ID per item. Many real independents have much less. This is not a fault in the simulator so much as a boundary on what it can prove. Any result from it should carry the words "for shops that already run an itemised till system". The messy first step of a real pilot (matching the supplier's names to the till's, importing a spreadsheet) cannot be rehearsed here.

## What the simulator gets right that I did not expect

To be fair to the builders, these are stronger than my blank-slate guess of what a simulator would contain:

- **Truth and records are kept strictly apart**, with repeated checks that the records do not give the truth away.
- **Shops start mid-life**: records already wrong, loans part-paid, suppliers who already know them.
- **The owner in trouble** is modelled in unusual detail: four temperaments, a personal list of things to try (cut own pay, a loan, a sale on everything, freeze buying, clear old stock, narrow the range, ask the landlord for time), and one in five closing on purpose.
- **Season orders months ahead, minimum orders with top-ups, credit holds, bill errors and credits.**
- **Shoppers who wait for a markdown, come back for a size, leave a name, swap for another size, or stay away after being let down.**
- **Shops in a region share weather, trends and suppliers' bad spells**, so they are not falsely independent.
- **The builders' own honesty.** Their paper `WEAKNESSES.md` says: "What nobody thought of. Nearly all ranges are the builders' assumptions. A thing that no one drew is missing from every store, and all our checks pass." This audit is the answer to that sentence.
