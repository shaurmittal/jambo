# R6: the shape of demand, and how price, markdowns, seasons and weather move it

Research lane R6. Written Dec 31, 2026. The machine-readable claims are in `R6-demand-price-and-seasons.jsonl` (113 claims, R6-001 to R6-113; the last three were added later on Dec 31, 2026. R6-111 and R6-112 are for the rule that lets one shoe take a sale from another, and R6-112 is a lead whose paper could not be opened. R6-113 is one chain's measurement of whether promotions pay, read as an abstract).

**Read this first.** No claim here has the class `measured`, which means measured at independent shoe or clothing shops in the US or Canada. Not one usable measurement of that kind turned up on sizes, seasons, weather or price. The strongest numbers come from chains, official statistics, and field experiments elsewhere (`measured-adjacent`, 81 claims). The rest are vendors' estimates (10), anecdotes (13), documents showing practice (4) and model results (2). 77 were read in full text, 10 as abstracts and 23 second-hand.

Ranges labelled "our reading" or "our guess" are ours, not a source's. Treat them as wide.

Some terms:

- **Size curve:** the share of demand that falls on each size.
- **Index:** a month's sales divided by the average month of that year. 1.30 means 30% above average.
- **SD (standard deviation):** the usual distance from the average.
- **Elasticity:** the percent change in units sold when the price rises 1%. At -2, a 10% cut sells about 20% more units.
- **Markdown:** a lasting cut on one item. **Promotion:** a short sale on many items.

## 1. Summary

The findings that most change a design decision:

1. **Demand by size is a bell, never flat.** In measured US feet the top 3 half sizes hold 38 to 40% of people and the top 5 hold 58 to 62%, with an SD of about 1.5 sizes (R6-008, measured-adjacent). A vendor's sales figures agree (R6-026, retailer-estimate). The flat curve given to a third of simulated shops has no support.
2. **A whole-size grid is wrong for adult shoes.** At one chain, 49 of 51 boot styles came in half sizes (R6-006, practice). Half sizes fit about 47 to 48% of adults best (R6-027, measured-adjacent).
3. **A missing size loses most of the sale.** Only about 25% of the unmet demand moves to the next half size in the same style (R6-001, measured-adjacent).
4. **Size-level sales are very sparse.** A busy chain sold 0.11 pairs a week per available size of a style, so about 89% of size-weeks are zero (R6-002, R6-004, measured-adjacent). An independent will be sparser still.
5. **Size runs break steadily.** Over one boot season the average style went from 8.4 of 9 sizes in stock to 3.9 (R6-003, measured-adjacent). A markdown on a broken run gives less (R6-078, measured-adjacent).
6. **Shoe shops and clothing shops need different calendars.** US shoe stores peak in December (1.39) and August (1.30). Clothing stores peak in December (1.48) with almost nothing in August (1.03) (R6-010, R6-011, measured-adjacent).
7. **Canada needs its own calendar, by region.** January and February are about 0.63, November is 1.27. Quebec shoe shops peak in November (1.42), Alberta's in August (1.31) (R6-012, R6-013, measured-adjacent).
8. **Weather should change what sells, by season, with a sign.** Each degree Celsius above normal adds 2.2% to a month's clothing sales in spring and removes 1.9% in fall. It does nothing reliable in summer or winter (R6-015, measured-adjacent).
9. **Weather is small for a shop's month and large for a product type.** The monthly SD for independent clothing shops as a group is 2.0% (R6-017, measured-adjacent). For product themes the daily effect reaches 41% (R6-056, measured-adjacent).
10. **Sales lost to bad weather mostly do not come back** (R6-018, measured-adjacent). Unusual temperature fades within a week (R6-064, measured-adjacent).
11. **Price must matter, and its size is uncertain.** About -0.7 for the whole category (R6-068, secondary), about -1.9 on average across published clothing estimates (R6-069, secondary, weak). No causal figure for one shoe shop exists in what we found.
12. **Response to price is not smooth.** In a randomised catalogue test $44 and $54 sold the same and $49 sold more (R6-070). A sale sign alone can lift demand, and works less the more it is used (R6-071, both measured-adjacent).
13. **Seasonal goods need markdowns, taken early and in steps.** One chain sold 43% of coats at full price; its first cut averaged 38% (R6-021, R6-022, measured-adjacent). The gain from better timing is small: about 4 to 6% (R6-073, R6-077, measured-adjacent). A simulator in which clever markdowns double profit would be wrong too.
14. **Waiting for the sale is learned.** About 18 to 20% of buyers are price-led and buy late (R6-023, mechanism; R6-075, measured-adjacent). Scarce sizes limit the waiting. A shop that has trained customers cannot simply stop: JCPenney lost 19 to 32% a quarter, though other things changed as well (R6-079).
15. **Ageing is real for fashion and unproven for core shoes.** The best-measured decline is 30% a year, in packaged goods, with no price change (R6-088, measured-adjacent). Nobody measured it for shoes.
16. **New styles are close to a gamble.** Among new items on one site, 51% sold out and 10% sold under a quarter of their stock (R6-038, measured-adjacent).
17. **Some calendar events move.** Easter's shift moved 13% of a March at a family chain (R6-043). Late refunds hollowed out February 2017 (R6-045). US state sales-tax holidays raised shoe purchases 45 to 98% for a few days (R6-048, R6-050, all measured-adjacent).
18. **Losing one brand can end a shop, or hardly matter.** It depends on that brand's share: a quarter to three quarters at some independents (R6-102, R6-103, anecdote), under 4% at a chain that shrugged it off (R6-104).

## 2. Findings by question

### 2.1 Sizes

**The size curve from measured feet** (R6-008, measured-adjacent; our calculation from a US Army body survey of 4,082 men and 1,986 women). These are the shares of people, in percent. They are not shares of pairs sold.

| Men's US size | % | Women's US size | % |
| --- | --- | --- | --- |
| 7 | 1.6 | 5 | 1.3 |
| 7.5 | 2.8 | 5.5 | 3.1 |
| 8 | 7.5 | 6 | 5.3 |
| 8.5 | 7.5 | 6.5 | 7.0 |
| 9 | 9.7 | 7 | 12.8 |
| 9.5 | 11.4 | 7.5 | 11.4 |
| 10 | 14.6 | 8 | 13.1 |
| 10.5 | 12.2 | 8.5 | 10.9 |
| 11 | 9.8 | 9 | 13.7 |
| 11.5 | 7.7 | 9.5 | 8.1 |
| 12 | 5.8 | 10 | 4.4 |
| 12.5 | 4.0 | 10.5 | 4.0 |
| 13 | 1.8 | 11 | 2.2 |
| 13.5 | 1.1 | 11.5 | 1.3 |
| 14 | 0.4 | 12 | 0.4 |
| Mean and SD | 10.0, 1.55 | Mean and SD | 8.1, 1.47 |

The small bumps come from rounding and sample noise. Use a smooth bell with the same mean and SD.

Four warnings. Soldiers are not shoppers. People often buy larger than they measure. A foot-scanning company puts the average customer about one size higher, at men's 11 and women's 9 (R6-049, retailer-estimate). And many brands stop making half sizes above 12.

- **Shape inside the common run.** For women's 6 to 10 the estimated best-size shares put the biggest size at roughly 2.4 times the smallest (R6-005, measured-adjacent). That is flatter than people expect, but not flat.
- **Commercial check.** 60 to 70% of units in 4 to 5 sizes, 30 to 40% in the top 2 to 3 (R6-026, retailer-estimate).
- **Foot length by region.** The most common North American foot is 270 mm for men and 245 mm for women (R6-007).
- **Widths.** One width covers at most 40% of men with the same foot length (R6-009, measured-adjacent). Nobody publishes the share of sales in wide or narrow widths. One fitting shop with older customers estimates that 70% need a wide (R6-032, anecdote). The owner of a wide-only shop in Edmonds, Washington says 10% of the population (heraldnet.com, search extract only, so not a claim here). Both can be true, because the clientele differs.
- **Children.** Under 30 months a child needs a new size every 2 to 3 months, by age 4 to 6 every 6 months (R6-033, second-hand, 1983). No size curve for children's shoes was found.
- **Clothing sizes.** In one outdoor retailer's customer data women's XL was 16% and XXL 4%, while most brands gave XL at most 10% of production (R6-029, measured-adjacent). No reliable full S to XXL split was found.
- **How much shops differ.** Planning software groups stores into a few size profiles (R6-034, practice). No source says how far apart they are.
- **Planning is often wrong.** A vendor says retailers' planned size mix matched sales only 20 to 51% of the time (R6-093, retailer-estimate). A model study finds that counting on shoppers to take a neighbouring half size lets a chain hold 15 to 35% less stock (R6-035, mechanism).
- **Case packs.** Cheaper vendors ship fixed 8 to 12 pair cases, often in whole sizes, with a pair in the end sizes (R6-028, practice, weak). This is one way a shop ends up with sizes it did not choose.
- **What a missing size does.** About a quarter of the demand moves to the next half size (R6-001). In a 2026 survey 65% of shoppers named a missing size as a reason for dropping a purchase, level with cost at 67% (R6-031, measured-adjacent). The figure was 34% a year before, so do not use it as a rate.

**What it changes.** Replace the seven whole sizes and the flat curve. Use a bell with SD 1.4 to 1.6, half sizes, a separate run for men, women and children, and a centre that shifts by shop type. Give widths to comfort, work, running and children's shops only. Move 15 to 35% of the demand for a missing size to a neighbouring half size.

### 2.2 How sparse sales are

- One available size of one style: 0.114 pairs a week per store at a chain whose stores see about 3,860 visitors a week (R6-002, our division).
- That gives about 89% zero weeks even if every size sold equally (R6-004). They do not, so the true share is higher.
- A public inventory contest, which is not fashion and not size-level, has 43% zeros (R6-020). Any model tuned on data like that will find shoe sizes much harder.
- A large grocery panel shows sales understate demand by 7% when stockouts are ignored (R6-039). In shoes a size can be missing for months, so the gap must be bigger.
- One public shoe dataset exists, but it names no institution or article (R6-036). It must not set any range.

**What it changes.** Add a test: 88 to 97% of size-weeks in a simulated shop should show no sale.

### 2.3 Product types and seasons

**Monthly index** (our calculation from official statistics; unadjusted dollars; chains dominate). US figures are the mean of 2019 and 2022 to 2025. Canadian figures are the mean of 2017 to 2019 and 2022 to 2025. (R6-010 to R6-013, R6-110, measured-adjacent.)

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US shoe stores | .69 | .82 | 1.03 | .95 | 1.01 | .93 | 1.05 | 1.30 | .88 | .91 | 1.03 | 1.39 |
| US clothing stores | .73 | .77 | .97 | .96 | 1.04 | .96 | .99 | 1.03 | .91 | .98 | 1.17 | 1.48 |
| US women's clothing | .76 | .83 | 1.08 | 1.04 | 1.10 | .95 | .96 | .99 | .91 | .95 | 1.10 | 1.32 |
| US family clothing | .69 | .73 | .94 | .93 | 1.01 | .97 | 1.01 | 1.05 | .90 | 1.00 | 1.21 | 1.55 |
| US men's clothing (2019 only) | .82 | .77 | .95 | 1.10 | 1.11 | .97 | .88 | .94 | .96 | 1.03 | 1.11 | 1.35 |
| US sporting goods | .76 | .77 | .99 | .95 | 1.01 | 1.08 | 1.06 | 1.12 | .92 | .93 | 1.01 | 1.41 |
| Canada shoe | .64 | .62 | .86 | .98 | 1.10 | 1.04 | .97 | 1.16 | .99 | 1.02 | 1.27 | 1.34 |
| Canada clothing | .69 | .69 | .87 | .90 | 1.02 | 1.01 | .98 | 1.06 | 1.01 | 1.05 | 1.27 | 1.46 |
| Quebec shoe | .67 | .56 | .79 | 1.05 | 1.18 | 1.04 | .92 | 1.08 | .95 | 1.14 | 1.42 | 1.21 |
| Ontario shoe | .62 | .63 | .85 | .95 | 1.08 | 1.05 | .99 | 1.17 | .99 | .98 | 1.28 | 1.41 |
| Alberta shoe | .64 | .64 | .93 | 1.03 | 1.08 | 1.02 | 1.02 | 1.31 | 1.01 | .96 | 1.10 | 1.27 |
| British Columbia shoe | .70 | .69 | .92 | .93 | 1.08 | 1.02 | 1.01 | 1.11 | 1.05 | .98 | 1.16 | 1.34 |
| Newfoundland shoe | .51 | .49 | .79 | 1.03 | 1.08 | 1.02 | 1.03 | 1.31 | .97 | .88 | 1.29 | 1.60 |

These are dollars at marked-down prices, so December and January units are understated. They describe whole trades, not product types.

- **Drift.** A province's month moves by an SD of 0.03 to 0.10 between years (R6-014).
- **Product mix.** US dollars: sneakers 41%, then shoes, boots, sandals, slippers (R6-040, 2017). A family chain: 46% athletic, 48% non-athletic, children 19% (R6-041). A Berkeley fitting shop: casual 60%, dress 16%, athletic 13%, accessories 11%, with a dress season from April to June (R6-054, anecdote).
- **Peaks.** A family chain names three: Easter, back-to-school and Christmas (R6-042, practice).
- **Easter.** March +13.0% and April -9.9% when it moved into March 2005 (R6-043). Across all chains only about 1.5 points (R6-044, second-hand).
- **Tax refunds (US only).** Several shoe chains reported a double-digit February fall when 2017 refunds came late (R6-045). Refund money is spent fast: 15 cents per dollar within two weeks (R6-046).
- **Paydays.** UK app users spend 73% more than their average day on clothing around payday (R6-047). A monthly payday hits a shop harder than staggered US two-week pay. No shop-level figure was found.
- **Back-to-school.** 30% of parents had begun by June (R6-051). The build is long, not a one-week spike.
- **Style trends.** In 2025 total units fell slightly while boat shoes rose 35% and tall boots 14% (R6-053).
- **Arrival against sale.** Nothing measured on when spring and fall goods reach a shop.

**What it changes.** Seasons must sit on the calendar and belong to product types. The monthly tables are the total that the types must add up to. **No source gives a monthly curve for boots or for sandals.** Any such curve is an engineering estimate, and should be chosen so that the total matches the table.

### 2.4 Weather

| What | Size | Claim |
| --- | --- | --- |
| Clothing sales per degree Celsius above normal, spring | +2.21% of the month | R6-015 |
| The same, fall | -1.88% | R6-015 |
| The same, summer and winter | no reliable effect | R6-015 |
| Children's clothing | +3.07% spring, -3.15% fall | R6-016 |
| Independents' month in total | SD 2.0%, range -6.6% to +6.9% | R6-017 |
| Whole year | -1.4% to +1.2% | R6-019 |
| Good-weather day, per SD | +5.6% that day | R6-059 |
| Largest daily effect by store, by product theme | 23%, 41% | R6-056 |
| Women's boots in a very warm December week | -13% (vendor) | R6-060 |

- **Boots.** In record-warm October 2017 US cold-weather boot sales fell over 20% and recovered in November (R6-052, second-hand). This is the best support for a partial catch-up.
- **Online moves the other way.** Weather information cut an online fashion seller's forecast error by 9 to 12% (R6-057, abstract only).
- **Rain** raises visits in malls and lowers them on streets, and temperature changes what people buy more than how many come (R6-055, abstract only).
- **Recovery.** Three weeks after a bad day, a US brand's stores were still down by 10% of a day's sales, and 40% after the worst days (R6-018). Good days partly borrow from later days.
- **Persistence.** The daily departure from normal correlates at 0.63 to 0.79 with the next day and about 0.1 after a week (R6-064). A whole month is off by an SD of 1 to 3 degrees (R6-065). Wet days cluster (R6-066). Nearby cities share the weather: 0.85 between Boston and New York (R6-067).
- **Not every boot is a weather boot.** In the same warm November fashion boots rose 7.5% and technical boots fell 11% (R6-061).
- **It cuts both ways.** Cold raises the need for boots and keeps people at home (R6-063, anecdote).
- **The echo.** After a mild winter, shops carried boots over, met bankrupt chains' closeouts, and ordered less (R6-062, anecdote).
- **Local habit.** Places used to cold, snow or rain react less to it (R6-059).

**What it changes.** Two separate effects: one on visits (rain, snow; sign set by street or mall) and one on product demand (temperature against normal; sign set by type; strongest at the change of season). Generate temperature as a daily series with a lag-1 correlation of 0.65 to 0.8, shared across a region and with the supplier's other customers.

### 2.5 Price level

- Whole category about -0.7 (R6-068). Published clothing estimates average -1.9 with an SD of 1.1 (R6-069, a student review seen only in an extract).
- $9 endings work (R6-070). Sale signs work and wear out (R6-071).
- In a live test, higher prices on medium and high priced new styles did not measurably cut units (R6-086). Those buyers had no easy comparison. A shoe with a known brand and model number does.
- Rival prices are not held in place by brand rules: about 40% of retailers never complied in one study, and 15% of authorised ones broke them (R6-080). An outdoor shops' group calls such policies close to worthless (R6-082, anecdote).
- No measurement was found of how a shop's general price level changes its visits.

**What it changes.** Price needs two routes: a chance of buying that depends on the gap to a visible rival price (strong for identical branded shoes, weak for goods that cannot be compared), and a weaker, slower effect on who comes back. The second is an assumption.

### 2.6 Markdowns and promotions

| Retailer | What was seen | Claim |
| --- | --- | --- |
| US specialty chain, coats | 43% of units at full price, 45% at 40 to 80% of price; first cut 38%; 2 to 3 cuts in 11 to 30 weeks | R6-021, R6-022 |
| North American chain, cardigans | about a third of purchases near list; then about 50%, then 28% of list | R6-074 |
| Zara | about 17.5% of sales at markdown prices; about half of value recovered in clearance | R6-073 |
| US apparel sites, 2026 | 45% of items discounted, average depth 45% (listings, not sales) | R6-025 |
| One independent shoe shop | clearance twice a year, discontinued goods out after about a year | R6-081 |

- **The much-quoted "60% sells at full price"** is a consultancy estimate with no published method (R6-024, retailer-estimate).
- **Department stores.** A textbook figure of 72% of fashion items sold at a discount by 1998 (R6-076, second-hand) is an upper bound, not a guide to independents.
- **Lift by depth.** No table of lift at 20%, 30% and 50% off was found for shoes. The model studies give only the pattern: a big jump at the first cut, less from later ones (R6-022).
- **When cutting pays.** Seasonal goods, early, while sizes remain. Two studies put the gain at about 4% and 6% (R6-077, R6-073). Acting on size gaps paid off at two of three chains (R6-078).
- **When waiting pays.** The evidence for holding is indirect. Goods that will still be wanted next year lose little, regulars later buy less after deep discounts (10.8% fewer units, R6-072), and a broken run sells slowly at any price.
- **After-effects.** A promotion pulls some sales forward (R6-072), yet tax holidays showed no dip (R6-050).
- **Old stock.** Closing sales of whole shoe chains bring 60 to 85% of cost, less with broken runs (R6-083, retailer-estimate). A handful of leftover pairs brings far less. That is not measured here.
- **Timing.** A consultancy says discounts pull up to three times more at the holidays (R6-084, retailer-estimate, weak).

**What it changes.** "Never discount" must lose on seasonal goods and may win on core shoes. The best policy should beat a sensible owner by single digits on markdowns.

### 2.7 Does stock lose value with age?

Split it into five separate causes, because the evidence differs:

| Cause | Evidence | Verdict |
| --- | --- | --- |
| Novelty wears off | 30% a year after the first year in packaged goods (R6-088); age is a strong predictor at a fashion chain (R6-089) | Measured elsewhere, asserted for shoes |
| The season ends | Coat study (R6-021) | Measured |
| Sizes run out | Boot chain (R6-003), threshold effect (R6-078) | Measured |
| The brand replaces the model | About every 12 months for running shoes (R6-085) | Anecdote |
| The shoe itself spoils | Polyurethane soles, about 3 years stored (R6-090) | Vendor statement |

**What it changes.** Do not use one "age" penalty. A core shoe with all its sizes and no new version should lose almost nothing in a year.

### 2.8 Hot styles, new styles and fads

- The top 20% of articles made 81% of revenue at a global fashion chain (R6-037). A small shop's chosen range is probably less extreme.
- At DSW the 50 biggest brands made 77% of sales (R6-105, second-hand).
- New-style demand is mostly unknown when the order is placed (R6-038). Early sales carry real information (R6-092).
- Fads leave overstock: Heelys, Crocs, toning shoes (R6-091, anecdote). They were picked because they failed, so they say nothing about frequency.
- Thin stock itself lowers sales: 1% more stock of a product went with 0.62% more sales (R6-087, abstract only).

### 2.9 Local shocks

| Event | Effect found | Claim |
| --- | --- | --- |
| Walmart leaves | nearby sales -5% in month 1, sliding to -20% after a year | R6-094 |
| Walmart supercenter opens within a mile | grocer -16%, fewer visits | R6-095, second-hand |
| Direct rival closes | sales up, size not in the abstract | R6-096 |
| Chain liquidates nearby | more closures in the same trade | R6-097, second-hand |
| Road works | about zero on average, negative for single-location firms | R6-098 |
| Long transit works, Vancouver | 74% of firms reported a loss | R6-099, anecdote |
| Students leave | -4% citywide, more beside the campus | R6-100, anecdote |

An anchor leaving hurts, and a direct rival leaving helps. The simulator should keep the two apart. No figure was found for how much the shoe shops of one town move together.

### 2.10 Range and the loss of a brand

- Nike was about a quarter of sales at one Massachusetts shop (R6-102), over half at one in New Jersey and about 75% at one in Philadelphia (R6-103). All anecdotes.
- One shop that lost it closed after 90 years. Another carried on (R6-101).
- Accounts end for reasons outside the shop's control, and minimum orders of $10,000 to $20,000 a year act as a filter (R6-102).
- A chain with under 4% in the brand expected little harm (R6-104).

### 2.11 Online

- US shoes: 23% of dollars online in 2015, 27% in 2017, nearly 30% in 2019 (R6-106). Later figures of 25 to 36% could not be checked.
- Canada: 6 to 7% of all retail (R6-109). Nothing for shoes. This leaves out foreign websites.
- Brands sell direct: 41% at the owner of Hoka and UGG, though its wholesale side grew faster in fiscal 2026 (R6-107).
- US shoe-store sales were flat, $34.3 to $34.4 billion (R6-108).

### 2.12 Things the question list did not think of

1. **State sales-tax holidays.** A dated, repeating price cut of about 5 to 6% with an outsized response: shoes +45%, children's clothing +193% (R6-048, R6-050). It exists in some US states only, and shows that an announced event moves people more than its price does.
2. **Refund timing** as a shock that owners cannot see coming (R6-045).
3. **Supplier size mix differs from local demand**, so leftovers build up in small sizes (R6-029), and size demand can drift (R6-030, weak).
4. **Bad winters echo** through closeouts and next year's cautious order (R6-062).
5. **Regional correlation of weather** means a shop cannot refill boots when it gets cold, because every shop asks at once (R6-067; the link to refills is our inference).
6. **Physical spoilage** of very old shoes (R6-090).
7. **How the shop's own sale signs lose power** as more items carry them (R6-071).

## 3. What contradicts what

**Between sources**

- **Average size.** Army feet centre on men's 10 and women's 8. A scanning company says 11 and 9 (R6-008 against R6-049). Sample and buying habits both differ. Let the centre vary by up to one size.
- **Wide feet.** 10%, 60% and 70% are all claimed, for different groups and meanings (R6-032, R6-049).
- **Does bad weather's loss come back?** US store data: no (R6-018). French data: partly, over a year (R6-019). A Korean brand: season totals did not change (R6-058). Most of a lost day is lost, but seasonal need partly survives.
- **Warm winters and boots.** -13% in one week (R6-060) against +7.5% for fashion boots (R6-061). Different boots.
- **Easter.** 13% at a family chain, 1.5 points across all chains (R6-043, R6-044).
- **Tax holidays.** New demand (R6-050) or shifted timing, as other economists argue.
- **Promotions.** Regulars buy less later, new customers more (R6-072).
- **Clearance value.** 28% of list, about half of value, 60 to 85% of cost: three different denominators. Do not mix them.
- **Road works.** Owners report large losses, area statistics show little (R6-098, R6-099).

**Where the evidence does not support the audits or the simulator**

- **"A warm autumn is followed by a catch-up."** Agent 3's adversarial test (document 14, the weather scenario) expects a catch-up when the weather breaks. Whole-shop data shows little or none (R6-018), though boots did rebound once (R6-052). Make it partial, and at the product level.
- **"Weather does not change what sells" is wrong, but a large effect on a shop's total would be wrong too.** Monthly swings are about 2% (R6-017).
- **Flat or two-humped size curves.** The audits doubted them. The evidence agrees: neither shape was found for a single-gender run.
- **One back-to-school date everywhere.** Agent 2 flagged this. The provincial tables support it: August runs from 1.08 to 1.31 (R6-013).
- **"Old stock loses value"** is stated as a fact in the audits. For core shoes it is not measured. See 2.7.
- **"Half to three quarters sells at full price"** (agent 2, R-191) fits loosely with what we found, but its best-known source has no method (R6-024).
- **A comfort shop's curve shifts wider and larger, and a college town's smaller** (agent 2, R-102, marked as a guess). The first half has only weak support (R6-032, R6-049). The second has none.

## 4. What was not found

| Open question | Smallest real observation that would settle it |
| --- | --- |
| Pairs sold by size at an independent | One year of one shop's sales with size, plus which sizes were in stock |
| How far size curves differ between shops | The same from five shops of different types |
| Share of sales in wide and narrow widths | One sit-and-fit shop's sales by width for a season |
| Zero weeks at size level at an independent | The same sales file |
| Monthly curve for boots and for sandals | Two years of one shop's sales by department |
| When goods arrive | One season's receiving dates against first sale dates |
| Lift at 20%, 30% and 50% off a shoe | A shop's price-change log joined to its sales, with sizes in stock |
| Whether raising all prices 5% cuts visits | Not observable in one shop's data without a trial; ask owners what happened after the last rise |
| Whether a core shoe slows with age alone | Two years of a carryover style, counting only weeks with a full size run |
| Boots left in January: hold or cut | Ask ten owners what they did with last year's, and what it later sold for |
| Shoes' online share in Canada | A paid market panel, or a special table from Statistics Canada |
| How much one town's shops move together | Weekly totals from two shops in one town for a year |
| Payday effect in a US or Canadian shop | Daily totals for a year from one shop |
| Children's size curve | One children's shop's sales by size |
| Chance per year of losing a key brand | Ask each owner: how many brands dropped you in ten years, out of how many? |

## 5. Search log

All searches ran on Dec 31, 2026. 79 web searches, plus direct fetches. Grouped by topic with the main result.

| Search topic (terms shortened) | What turned up |
| --- | --- |
| US shoe size distribution, size curve, half sizes, most common size | Vendor blogs; no retailer's sales by size |
| ANSUR II foot length; foot-scan database of 1.2 million | Army public files (used); North American scan paper (used) |
| Case pack 12 pair size run | Marketplace listings; pages blocked, extracts only |
| Shoe-chain size substitution, size-level assortment | Two papers on one women's boot chain (best source of the lane) |
| Wide-width share of sales; independent sit-and-fit widths | Conflicting shares of people; no share of sales |
| Clothing S to XL sales share | One outdoor retailer's data; an unsourced marketplace blog (not used) |
| Children's shoe sizes and growth | One 1983 growth study; no size curve |
| Intermittent demand at size level; inventory contest; H&M data | Contest zeros, H&M concentration; nothing at shoe-size level |
| Public footwear dataset | Description only; thin origin |
| Footwear by category; boots share by month; sandals months | National types by year; no monthly shape by type |
| Search-trend pages for boots and sandals | A trends site refused us (429); resale pages of trends judged too weak |
| Easter shift; tax refund delay 2017; refund spending | Company statements; Federal Reserve study |
| Payday and clothing | UK slides; nothing for US or Canadian shops |
| Sales tax holidays, clothing and shoes | Two Chicago Fed papers |
| Weather and fashion retail; daily weather and sales; unseasonable weather | Six studies: two read in full, four as abstracts |
| Temperature persistence | No handy table, so computed from NOAA daily records; the Canadian station returned nothing |
| Shoe price elasticity; clothing elasticity; store price image | No causal shoe estimate; one general thesis found no effect of price image on store choice |
| $9 endings; promotion depth; sale signs | Randomised catalogue tests |
| Markdown lift; first markdown; full-price share; earlier smaller cuts | Coat and cardigan studies; one paper behind a paywall |
| JCPenney; post-promotion dips | Press accounts; dips are rarely visible in store data (extract only) |
| Salvage and closeouts | One liquidator's table; no price for small lots |
| Product age; fashion decay; model updates; sole breakdown | Packaged goods and fashion-chain evidence; vendors and blogs for shoes |
| Fads; early orders | Press extracts; an abstract |
| Walmart exit and entry; anchor closings; rival liquidation; road works | One recent study in full summary; others as abstracts |
| Shoe shop opening near an independent | Nothing |
| Shops in one city moving together | Nothing |
| Loss of Nike; brand minimums | Press interviews |
| Online share US, Canada; direct sales by brands | Market panel to 2019; vendor numbers after that; one company report |
| When spring and fall goods arrive | Nothing usable |
| College towns | Local news; one citywide figure |

**Refused or did not load:** beckshoes.com, retailwire.com, faire.com, SEC filings, the Springer and INFORMS article pages, the Army report host, core.ac.uk, two university repositories, one US newspaper, the PubMed page on foot growth, and the L.E.K. article body. We did not work around any refusal.

**Recalled, not verified (not evidence):** none used.
