# R2. Shoppers, service and staffing

What people do in a physical shoe or clothing shop, and how staff change it. Collected on Dec 31, 2026. The 81 claims behind this page are in `R2-shoppers-service-and-staffing.jsonl`; ids look like R2-013.

**How far to trust this lane.** No claim here is class `measured`. We found no published direct measurement, with a method, of independent shoe or clothing shops in the US or Canada for conversion, missing-size behaviour, staffing or repeat custom. The best studies cover chains (`measured-adjacent`) or other settings (`mechanism`). What we have on independents comes from owners and consultants (`retailer-estimate`, `anecdote`) and from posted policies (`practice`). Ranges marked "engineering estimate" are ours.

Terms used: *conversion* is the share of visitors (or parties) who buy. *Elasticity* is the percentage change in sales for a 1% change in something else. *Attach rate* is how often an add-on is sold with a pair. A *spiff* is a small extra payment to staff for selling a named item. *Showrooming* is looking in a shop and buying online. A *size run* is the set of sizes a style is stocked in.

## 1. Summary: what most changes a design decision

1. **A missing size is partly rescued by its neighbour, and only partly.** In a footwear chain, 24.9% of unmet demand moved half a size up or down (R2-003, measured-adjacent). A Chinese sportswear study gives 51.7% to neighbouring sizes, 20.2% to other styles and 28.1% lost (R2-001), but a paper quoting an earlier version puts the neighbouring-size share at 28.6% (R2-004). Draw 0.20 to 0.50 per shop.
2. **The rescue fails when several sizes are gone.** Lost sales rise sharply as the size run breaks (R2-002), and Zara takes a style off display once a key size is out (R2-046). "Units left" is the wrong measure of stock health; core sizes left is better.
3. **Cutting staff hours loses sales, on a curve.** A fitted chain model implies 10% fewer hours loses about 3% to 4% of sales and halving them about 29% (R2-013, measured-adjacent, our arithmetic). A second chain gives an elasticity of about 0.6 (R2-014). Use 0.15 to 0.65 near normal staffing.
4. **The effect is real, but differs by shop.** A field roll-out that adjusted staffing shop by shop raised revenue 4.5% in 168 shops (R2-016, mechanism). Some simulated shops should gain almost nothing from another hour.
5. **When the hour falls matters more than how many hours.** All 41 shops in one chain were short in a three-hour peak and over-staffed otherwise, at a reported cost of about 9% of sales (R2-015). One extra person at peak raised that hour's sales by 16% to 23% (R2-018, R2-081).
6. **In-shop returns are in single digits.** Median 5% in a British shoe-trade survey (R2-020), about 4% at a US independent running chain (R2-021), 8.7% to 10.0% for all US shop purchases (R2-022, R2-023), and a US shoe chain's accounts fit about 2.5% to 5% (R2-056, our inference). Replace 0% to 40% with a centre near 5%, most shops 2% to 10%.
7. **Return handling is a set of owner choices.** Policies run 7 to 30 days for a refund, then credit or exchange, with clearance usually final (R2-027, practice). Holiday purchases may be credit only (R2-062). Many owners bend the rule (R2-028).
8. **The customer base is a long tail plus a loyal core.** 59% of a million people on file at 30 footwear retailers had bought once (R2-038, retailer-estimate). Yet about 68% of an Ontario shop's winter customers were already on file (R2-039). Both can hold, because regulars visit more often.
9. **Failed visits cost later visits, modestly.** Mail-order customers whose whole order was out of stock bought about 22% fewer items over 13 months (R2-010, mechanism). Trade lore that they never return (R2-041) is far stronger than the evidence.
10. **Salespeople differ a lot.** Department-store sales per hour had a standard deviation of 36% of the mean (R2-034), part of it season and department. Use 15% to 30% for true person-to-person spread.
11. **New staff learn fast, then flatten.** An owner reports usable selling speed at two to three weeks (R2-036); experienced staff then gain only about 0.15% to 0.3% a quarter (R2-035).
12. **Staff often offer no alternative.** They suggested another product, style or size in 22% of recorded conversations in a clothing shop (R2-054). A missing-size event should become a request the owner hears about only if a person acts on it.
13. **Many small shops have no visitor count.** A retailer who counts says many he talks to do not (R2-043, anecdote). Conversion should usually be hidden from the software.
14. **Conversion for small shoe shops is unknown.** Published figures are vendor claims (R2-044) or a coach's example of 50% (R2-043). Make it an explicit uncertainty: 25% to 60% for shoes, 10% to 30% for clothing.
15. **Price changes how many people buy.** Promotions bring in more passers-by and raise their chance of buying (R2-071, measured-adjacent); 67% of surveyed shoppers had dropped a shoe purchase over price (R2-006).
16. **Add-ons matter to margin and depend on habit.** Insoles sold with about 25% of pairs with a simple ask and 50% with a strict process at a showcase shop (R2-029). Accessories were just over 10% of another shop's sales at a 60% margin (R2-030).
17. **Children's trips are linked purchases.** Small children change size every two to six months (R2-065), and 55% of parents planned two pairs a child for school (R2-074).
18. **There is serious evidence against "better service always pays".** In one large retailer, extra labour raised profit through orderly stock handling and not through measured service quality (R2-047).

## 2. Findings by question

### 2.1 What shoppers do when the size or style is missing

| Finding | Class | Claim |
| --- | --- | --- |
| Neighbouring size takes 24.9% of unmet demand, women's boots in half sizes, chain shops | measured-adjacent | R2-003 |
| 51.7% neighbouring size, 20.2% other style, 28.1% lost, men's sports shoes, China (abstract only) | measured-adjacent | R2-001 |
| An earlier version of that study is quoted at 28.6% | measured-adjacent, second hand | R2-004 |
| More size-switching for casual than specialist shoes, and for low-price than high-price shoes; it collapses when many sizes are missing | measured-adjacent | R2-002 |
| Ignoring missing sizes makes a style look less popular than it is | measured-adjacent | R2-005 |
| 65% of footwear shoppers have at some time dropped a purchase because their size was out | measured-adjacent, survey | R2-006 |
| Of clothing-chain shoppers who left without the item, 23.4% went to a competitor and 15% ordered online from the same retailer | measured-adjacent, vendor survey | R2-045 |
| An out-of-stock item also cost sales of other items in the same order: 71.2% kept against 83.1% | mechanism, mail order | R2-009 |
| About two thirds of people studied wore shoes that did not match their feet | measured-adjacent | R2-051 |

Earlier studies, by product. All were read second hand in one table (R2-007); none covers shoes or clothing.

| Study | Product | Other item, same brand | Other brand | Other shop | Wait | Give up |
| --- | --- | --- | --- | --- | --- | --- |
| Emmelhainz and others 1991 | Groceries | 41% | 32% | 14% | 13% | not given |
| Campo and others 2000 | Cereals | 44% (both kinds of switch) | | 3.3% | 49% | 3.7% |
| Campo and others 2000 | Margarine | 66% (both) | | 2% | 30% | 2% |
| Zinn and Liu 2001 | Furniture, jewellery, white goods | 62% (both) | | 22.9% | 15.1% | not given |
| Gruen, Corsten and Bharadwaj 2002 | Many studies combined | 19% | 26% | 31% | 15% | 9% |
| Sloot and others 2005 | Groceries | 18% | 36% | 19% | 23% | 3% |

**What it changes.** Handle a missing size as a sequence: does staff notice and offer something; would this shopper take a neighbouring size, if in stock; would they take another style; would they let the shop order it; otherwise they leave. Suggested draws: neighbouring size 0.20 to 0.50 (lower for work, running and high-price shoes); other style 0.10 to 0.30; the rest lost, of which 0.20 to 0.35 buy elsewhere soon. Because survey answers about imagined stock-outs did not match real behaviour (R2-008), do not calibrate to stated intentions. Sales history alone will understate a style whose sizes ran out.

### 2.2 How many visitors buy

- Conversion falls as visitors rise, more staff raise the value of each visitor, and low conversion goes with slower later growth in visitors (R2-012, measured-adjacent).
- Vendors quote 20% to 40% for specialty shops and 10% to 20% for clothing, with no method (R2-044, retailer-estimate).
- A coach to independents works his examples at 50%, with 10 to 18 visitors a day (R2-043, anecdote).
- Edmonton shop owners say 90% of visitors roughly know what they want, having looked at the website (R2-075, anecdote).

**What it changes.** Conversion is an outcome of stock, price, staff and purpose of visit, not a fixed input. Check the outcome against the wide ranges in summary point 14, and do not tune to a single benchmark.

### 2.3 Staffing and sales

| Study | Setting | Size | Causal? | Claim |
| --- | --- | --- | --- | --- |
| Chuang, Oliva, Perdikaki 2016 | 46 women's clothing shops, 52 weeks | elasticity 0.34 at average staffing | Partly: panel with an instrument | R2-013 |
| Musalem and others 2021 | Women's clothing chain, video | +25% labour, +16% revenue | Econometric | R2-014 |
| Fisher, Gallino, Netessine 2021 | 168 specialty shops | +4.5% revenue | Yes, field roll-out | R2-016 |
| Mani, Kesavan, Swaminathan | 41 women's clothing shops | about 9% of sales lost to poor matching | Model-based, second hand | R2-015 |
| Kesavan and others 2022 | 28 Gap shops | +3.3% sales, 1.8% fewer hours from steadier schedules | Yes, randomised | R2-017 |
| Lee, Kesavan, Deshpande 2021 | Fitting rooms, two retailers | +22.4% to +22.7% | Yes, field experiments | R2-018 |
| Fisher, Krishnan, Netessine | 500-shop retailer | $4 to $28 of sales per extra payroll dollar | No, association; second hand | R2-048 |
| Ton 2009 | One large retailer | More labour, more profit, through orderly stock handling | No, association | R2-047 |
| Kesavan, Staats, Gilland 2014 | 445 shops | Part-time share helps, then hurts | Association | R2-049 |

**The reverse-causation trap.** Shops schedule more people when they expect more sales. Plain data therefore show staff and sales rising together even if staff do nothing. The better studies use accidental gaps between planned and actual hours, or experiments. The simulator should reproduce the trap: scheduled hours must follow expected traffic, so that a naive reading of the simulated history overstates the value of an hour.

**What it changes.** Do not extrapolate the chain curve to one person on a quiet Tuesday. For small shops, model people waiting: each fitting occupies a salesperson, shoppers react to the number waiting rather than the speed of the line (R2-070, mechanism), and some leave. Cutting hours should also slow putting goods out and raise misplaced stock (R2-047, R2-018).

### 2.4 Individual salespeople

- Spread: mean $105 an hour, standard deviation $38, gap from bottom to top tenth $86, across 3,776 department-store staff (R2-034, measured-adjacent, 1989 to 1992 data).
- Learning: about 0.15 to 0.31 dollars an hour per quarter for experienced stayers; weaker sellers declined before leaving, and about 55% of permanent staff left within ten quarters (R2-035).
- An owner's ramp: $100 an hour at two to three weeks, later $120 to $170; two or three good hires in ten (R2-036, retailer-estimate).
- Product knowledge: +1.8% sales per hour for each training module taken (R2-019, measured-adjacent).
- Turnover: 10% more turnover cost small sales teams about as much as a 0.6% pay rise, and only 25% of departures left a gap (R2-050, mechanism). A shop with three staff has no reserve, so its gap will be longer.
- Pay: owners are split between commission, and hourly pay with bonuses or spiffs on second pairs and old stock (R2-052, practice). Claims about its effect are opinion (R2-053).
- Fitting time: running shops tell customers about 30 minutes, 45 to 60 on a first visit (R2-031, practice). That is customer time, not staff time.

**What it changes.** Give each salesperson a skill that affects the chance of offering an alternative, the add-on rate and the return rate. Suggested: a full fitting 20 to 45 minutes, one fitter handling 2 to 4 customers an hour with overlap, a quick sale 5 to 15 minutes (engineering estimates).

### 2.5 Returns to a physical shop

| Source | In shop | Online | Class | Claim |
| --- | --- | --- | --- | --- |
| British Footwear Association survey | median 5%, range 0.55% to 21% | 19% | measured-adjacent | R2-020 |
| Independent running chain, Connecticut | about 4% | not separated | retailer-estimate | R2-021 |
| All US retail 2024 | 8.72% | 24.52% | measured-adjacent | R2-022 |
| All US retail 2023 | 10.02% | 17.6% | measured-adjacent | R2-023 |
| US family shoe chain, from its accounts | about 2.5% to 5% | mostly shop sales | our inference | R2-056 |

- Timing: a chain of nearly 300 running shops cut its window to 30 days after finding most returns came within it (R2-025). Returns bunch after Christmas (R2-059), when over a third of gift recipients planned to return or exchange something (R2-060).
- Outcome: one owner says "the lion's share" become another pair (R2-026, anecdote).
- Law: Ontario does not require a shop to accept returns (R2-063).
- Generosity: longer windows went with fewer returns, not more, across many studies (R2-061, mechanism, read in a university summary).
- People: returns vary by shop and salesperson, and competence went with fewer returns (R2-057). The best sellers may also have the most returns because they sell the most (R2-058).
- Fraud: 9% to 15% of the value of returns by large retailers' estimates (R2-024). Minor for an independent.

**What it changes.** Rate centred on 5%; online orders, if any, 15% to 30% and separate; median delay 7 to 14 days; 50% to 75% exchange or credit; some goods come back worn or without a box; store credit is a debt the shop owes.

### 2.6 Repeat customers

- 59.25% of one million people on file at 30 footwear retailers had bought once (R2-038). About 68% of one Ontario owner's winter customers were on file, fewer in summer (R2-039). Loyalty members make 78% of a US family chain's comparable sales (R2-040), though joining is not the same as returning.
- Children need a new size every 2 to 3 months from 12 to 30 months of age, every 4 months to age four, and every 6 months from four to six (R2-065; a second study agrees in direction, R2-066).
- One star more on a review site was worth 5% to 9% of revenue to independent restaurants and nothing to chains (R2-069, mechanism, not retail).
- A clothing supplier that filled orders more reliably got 11% more orders per point of fill rate (R2-067). Those buyers were shops, so this supports direction only.

**What it changes.** Keep a finite pool of local customers with their own visit rates. After an unmet visit, multiply that person's future visit rate by about 0.80 to 0.97. Good service should help mainly by avoiding losses; we found no measurement of its gain in shoe shops, so keep any gain small and vary it.

### 2.7 Showrooming and webrooming

- In 2013, 6% of recent US shoppers had looked in a shop and bought online on that occasion; 40% had ever done so (R2-076).
- In Canada, 60% of small firms believed it happened to them, about a third of those said it hurt a lot, and 55% of adults had done it at least once (R2-077).
- Looking online first is ordinary: over 80% of active shoppers check a shop's site at least sometimes (R2-032).
- Responses are mostly talk, such as a creditable fee for the fitting (R2-078, anecdote).

**What it changes.** A small share, 3% to 12% of served visitors, uses staff time and buys elsewhere. More for national brands sold online below the shop's price.

### 2.8 Holds, special orders and name-taking

Practice exists; numbers do not. One boot shop advertises special orders and a dealer search (R2-080). Another shop refuses returns on special orders (R2-079). We found no figure for how many shoppers accept a special order, or how many never collect it. The draws in R2-079 are engineering estimates. Layaway: nothing usable found for this kind of shop.

### 2.9 Missions and groups

- Families planned $174 on shoes and $250 on clothing for school in 2026, and 62% had started by early July (R2-073).
- 69% of parents planned to buy school shoes in person, 55% at two pairs a child (R2-074).
- Talk within a group changes where people go, whether they buy and how much they spend (R2-072).

**What it changes.** Count parties, not heads. A children's trip is several linked needs, and one missing size may lose them all.

## 3. What contradicts what

1. **Neighbouring-size share.** 24.9% (R2-003), 28.6% (R2-004) and 51.7% (R2-001). The last two are the same study at different stages. The full text was behind a paywall, so this is unresolved.
2. **Does service quality pay?** Yes in R2-014 and R2-018; not detectable in R2-047. The likely difference is self-service retail against assisted selling. Keep both kinds of shop.
3. **Staff elasticity.** 0.34 (R2-013) against about 0.6 (R2-014).
4. **Steadier schedules at Gap.** The published paper says +3.3% (R2-017); the widely repeated 7% is a median from an earlier report.
5. **Poor staffing match.** We saw about 9% of sales in the university's account (R2-015) and 6% in other second-hand pages.
6. **Lost customers.** Trade veterans say they are gone for good (R2-041); measured harm in mail order was 22% fewer items (R2-010).
7. **One in three sales lost to a missing size** is an online seller's claim with no method (R2-055). The 65% survey figure counts anyone it has ever happened to and nearly doubled in a year (R2-006). Neither is a rate per visit.

**Audit statements, tested against this evidence**

| Audit statement | Verdict |
| --- | --- |
| Returns of 0% to 40% look like an online figure | Supported. Even online shoe returns had a median of 19%; no shop figure above 21% was found |
| Cutting hours should lose sales | Supported, but the loss is small near normal staffing and may be near zero in an over-staffed hour |
| No repeat customers, no gain from service | Half supported. Repeat custom and harm from failure are evidenced; a gain from good service is not measured for these shops |
| Price does not change how many buy | Supported as a fault: promotions change entry and purchase (R2-071) |
| No half sizes | Supported as a fault: the best footwear study depends on half sizes (R2-003) |
| A third of shops want every size equally | This lane found nothing in favour and did not study size demand directly |
| The owner never hears of missing requests | Supported in part. Staff often do not offer an alternative (R2-054), but no source measures how often a request reaches the owner. Do not replace "never" with "always" |

## 4. What was not found

| Open question | Smallest real observation that would settle it |
| --- | --- |
| Conversion in an independent shoe or clothing shop | One shop, two weeks, a tally of parties entering and buying by hour |
| How often a size is missing per serious request, and what happens next | The same shop: a tick sheet with asked, had it, offered something, bought, ordered, left |
| Share of requests that reach the owner | Compare that tick sheet with what the owner says at the end of each day |
| Sales lost when one person works alone on a Saturday | Four Saturdays, noting people waiting and walking out |
| Uptake and collection of special orders and holds | Twenty past special orders from one shop's book: collected, late, never |
| Return rate, delay, and exchange against refund at an independent | Twelve months of till records from three shops |
| True repeat share | Customer history from two shops, three years or more, sales with no name counted separately |
| Neighbouring-size share, 25% or 50% | The full text of Li and others (2023); then the tick sheet |
| Whether good service brings people back | Not cheap to settle. Keep it as a varied assumption and report results with it switched off |
| Canada against the US | All the behaviour studies are US, UK, Chinese or similar. Canadian evidence is three retailers, one coach, one clothing shop in an older promotion study (R2-071), two polls and one province's guidance |

## 5. Things the brief did not ask about

- **Extra pay for selling old stock** is a clearance tool besides a markdown (R2-052).
- **A naive ranking of staff by returns punishes the best seller** (R2-058).
- **Weak sellers fade before they quit** (R2-035), so falling sales per hour can warn of a departure.
- **Fresh goods in early January turn refunds into exchanges** (R2-059), so an empty January buy has a hidden cost.
- **Summer visitors differ from winter regulars** (R2-039). In a tourist town, repeat share is seasonal.
- **Counting heads overstates buyers** when families shop together (R2-072).
- **What staff say matters.** Telling a customer the missing item is very popular saved as many orders as 10% off (R2-011, mechanism). This applies only if it is true.
- **Too much selling annoys some shoppers** (R2-033), so add-on pushing should not be free.
- **Fitting staff can move a customer to another size.** Many people do not wear their correct size (R2-051), so the size asked for is not always the size sold.

## 6. Search log

All searches and fetches were made on Dec 31, 2026. Terms are paraphrased; none held project details.

| Searched for | What it gave |
| --- | --- |
| Size substitution, footwear stock-outs, broken assortment | R2-001 to R2-005, R2-046. Smith and Achabal (1998) seen only as a citation |
| Out-of-stock response, Corsten and Gruen, Emmelhainz, Campo, Zinn and Liu, Sloot | One open review table (R2-007, R2-008). A 2002 PDF at a university site failed. Originals not opened |
| Musalem 2010; Kök and Fisher; Anupindi, Dada and Gupta | Not opened. They cover grocery and vending machines and would not settle the shoe question |
| Stock-outs and later purchases | R2-009 to R2-011 in full. Jing and Lewis refused access (R2-068, no number used) |
| Conversion in shoe, running and clothing shops (four searches) | Vendor pages only. No shoe-shop measurement. A Waikato thesis on running-shop buyers and non-buyers is offline until Jan 5, 2027 |
| Staffing, labour, traffic and sales | R2-012 to R2-018, R2-047 to R2-049, R2-081. The Mani paper and several repositories were closed to us |
| Salesperson productivity, ramp, commission, training | R2-019, R2-034 to R2-037, R2-050, R2-052, R2-053. A "12 weeks to ramp" figure had no method and was dropped |
| Return rates and policies | R2-020 to R2-028, R2-056 to R2-063. One Edmonton shop's return page refused automated reading |
| Repeat customers, loyalty, children's foot growth | R2-038 to R2-042, R2-064 to R2-069. Search for a shoe or clothing panel linking satisfaction to later spending: nothing usable |
| Showrooming, US and Canada | R2-076 to R2-078. A 2023 survey putting it at 57% of active shoppers was seen only in a search listing and is not used |
| Special orders, holds, deposits, layaway, "want book" | R2-079, R2-080. No uptake or collection figures. A column mentioning a $25 non-refundable shoe deposit refused access and is not used |
| One person alone on a shop floor | Safety guidance only, nothing on lost sales |
| Back-to-school, groups, gifts | R2-060, R2-072 to R2-074 |
| Mileage-based replacement of running shoes | "300 to 500 miles" seen only in search listings; not recorded as a claim |

Sites that refused or failed: NBER, SAGE, core.ac.uk, UNC's thesis store, INSEAD, SEC EDGAR, RetailWire, Star Tribune, RLA, issuu text, an SGB article behind a login. None was worked around.
