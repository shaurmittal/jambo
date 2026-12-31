# R1: stock records, physical stock and back-room work

Research lane R1. Written Dec 31, 2026. The claims are in `R1-stock-records-and-operations.jsonl` (109 claims, ids R1-001 to R1-110; R1-043 was not used). Rules and evidence classes are in `README.md`.

**How strong this evidence is.** Only 5 of the 109 claims are direct measurements in independent shoe or clothing shops in the US or Canada. Almost everything with a good method comes from chains. No study was found that measures stock records by shoe size in an independent shop. Ranges marked "engineering range" or "engineering guess" are my judgement, bounded by the evidence next to them. They are not findings.

**Terms.** A *size record* is the system's count for one shoe style, colour, size and width in one shop. A record is *overstated* when the system shows more than the shop has, and *understated* when it shows less. *Hidden stock* is in the building but cannot be found when a customer wants it. *Shrink* is stock lost to theft, damage and mistakes, as a share of sales. A *mismate* is a box holding a left and right that do not match.

## 1. Summary

1. **Wrong records are normal.** Chains find 49 to 65% of item records wrong (measured-adjacent; R1-001, R1-003, R1-084). Shoe retailers state about 85 to 95% accuracy, and the basis of that figure is unclear (R1-030, R1-031). For an independent, draw 78 to 95% of size records right on average between yearly counts, with a tail down to 60%.
2. **Errors go both ways and lean towards overstated.** About 61% of wrong records are overstated (39.4% against 25.3% of all records; measured-adjacent; R1-003). In shoes and undergarments the growth in errors split 63 to 37 (R1-033).
3. **Accuracy decays at about a quarter to a third of a point a week.** It fell 4.48 points in 15 weeks for shoes and undergarments, and 3.13 and 4.24 points in 13 weeks for denim (measured-adjacent; R1-033, R1-017).
4. **Errors come from handling.** They rise with stock on hand and with how often an item is restocked (measured-adjacent; R1-005). Named causes are double scans, unscanned size swaps, unchecked deliveries and missed transfers (R1-010, R1-107). Attach errors to events, not to a daily coin toss.
5. **The sales loss is real but modest.** Items frozen by a wrong record cost a chain an estimated 1.1% of sales and 3.3% of gross profit (measured-adjacent; R1-014). Correcting records raised sales by 4 to 8% in a European study (R1-013). Those chains reorder automatically. For an owner who reorders by eye, use 0 to 4% (engineering range).
6. **Hidden stock is a separate problem from wrong records.** At one chain, 16% of items that customers asked staff for could not be found though they were in the store (measured-adjacent; R1-008). Gap said about 40% of not-found items were in the stockroom (retailer estimate; R1-048).
7. **New staff and crowding raise the can't-find rate.** Stores with more staff turnover misplaced more goods, and training cut misplaced goods by 22% (measured-adjacent; R1-105). More stock and variety did the same (R1-049).
8. **Most shops count once or twice a year.** In Canada 76% did, and 6% never did (measured-adjacent; R1-046). A four-shop Florida shoe retailer counted once a year or less (measured; R1-050). One running franchise asks for monthly footwear counts (practice; R1-024).
9. **A count is a big job.** Barcode counting ran at 209 items per person-hour (measured-adjacent; R1-018). A shop with 8,000 pairs needs roughly 15 to 40 person-hours.
10. **A count can add errors.** In one agency about 80% of discrepancies came from the correction process (measured-adjacent; R1-085). A shoe retailer dropped radio tags because unread tags and mislabelled boxes left counts wrong; a 1% misread on 300,000 pairs would mean 3,000 pairs to check by hand (R1-051).
11. **A short, well-chosen count is worth far more than a random one.** Picking busy items found over 2 times the errors. Picking items with a low recorded stock found over 8 times the hidden stock-outs (measured-adjacent; R1-100).
12. **Shrink is about 1 to 2% of sales.** The US chain median was 1.4%, with footwear at 1.5% or less and specialty apparel at 1.9% (measured-adjacent; R1-040, R1-041). Canada was 1.04% in 2011 (R1-044) and a stated 1.5% in 2024 (retailer estimate; R1-086).
13. **Theft arrives in lumps.** In a year, 21% of small independent shops in England and Wales noticed customer theft, and 63% of those had it only once or several times (measured-adjacent; R1-062). Known employee theft hit 1 to 2% of premises a year (R1-063). It runs as an episode: 22 pairs in about seven weeks in one case (anecdote; R1-066).
14. **About a quarter of shrink is not a loss of goods to thieves.** Process errors were 27% of it (measured-adjacent; R1-042).
15. **Space is a hard limit.** A shop with 10,000 pairs overflowed at 2,600 square feet and fitted at 4,500 (measured; R1-071). A normal band is 1.3 to 2.5 pairs per gross square foot (R1-070, R1-096).
16. **Claims expire.** Brands give 14 to 30 days to report a short or wrong delivery (practice; R1-077 to R1-079). A shop that receives in bulk without checking loses the claim and gets a wrong record.
17. **Shop returns run near 10% of sales, not 40%.** US shops alone were 10.02% in 2023, across all goods (measured-adjacent; R1-087). Worn pairs do come back, usually for store credit (practice; R1-088, R1-089).
18. **A sale can be right in dollars and wrong in item.** Independent shoe shops almost always have a class called "unknown" or "missing", at times among the biggest sellers (practice; R1-092).

## 2. Findings by question

### 2.1 How often records are wrong, and by how much

| Finding | Class | Id |
| --- | --- | --- |
| 65% of nearly 370,000 records wrong in 37 stores of a US chain | measured-adjacent | R1-001 |
| UK grocery, 11 stores: 35.3% right, 39.4% overstated, 25.3% understated | measured-adjacent | R1-003 |
| Mean error about 6 units; 90% of errors within 10 units | measured-adjacent | R1-004 |
| Global retailer: 51% right on average | measured-adjacent, cited | R1-084 |
| Radio-tag projects: 65 to 75% accurate before the project | retailer-estimate | R1-019 |
| Dutch shoe chain: about 85%, counting once or twice a year | measured-adjacent | R1-030 |
| New store, not yet open: already 29% wrong | measured-adjacent, cited | R1-035 |
| Drift of 3 to 4.5 points in 13 to 15 weeks | measured-adjacent | R1-017, R1-033 |
| Till users say counts are off again within months | anecdote | R1-053 |

**What it changes**

- Start each shop with wrong records. Use 5 to 30% wrong at opening or after a change of system.
- Shoe sizes hold 0 to 2 pairs each, so grocery error sizes do not carry over. Most shoe errors should be one pair. Even in grocery, a miss of exactly one unit was the most common single error (R1-004).
- A one-pair error matters more in shoes. It turns "in stock" into "gone" for that size.
- Let understated records exist. They cause needless reorders and tell a customer "no" about a pair that is there.

### 2.2 What causes errors, and whether they bunch

- **Handling and stock level** (measured-adjacent, correlational): error rises with stock on hand and restock frequency (R1-005).
- **Sales and exchanges** (measured-adjacent, described but not sized): one pair scanned twice, or a size swapped without scanning both (R1-010).
- **Receiving** (practice): one franchise guide tells shops not to use the "receive full order" button, because it hides short and wrong shipments (R1-026).
- **Transfers** (practice): one shop short and another over by the same amount is common (R1-107). A transfer can take up to three days to show (R1-029).
- **Selling before receiving** (practice): this drives a till below zero (R1-083).
- **Look-alikes** (anecdote): in a shoe stockroom, brand and size are easy to read, but model and colour are hard (R1-106). Errors should therefore swap neighbours within a brand.
- **Staff:** more full-time staff goes with fewer errors, and part-time staff shows no such gain (R1-015). New floor staff misplace more (R1-105). Against this, a randomised trial in 238 grocery stores cut staff quits by a fifth to a quarter with no change in shrink (mechanism; R1-109).
- **Busy times:** two field experiments show that goods pile up out of place when fitting rooms are busy, and that a person putting them back raised sales by about 22% (mechanism, extract only; R1-093). This is clothing. It shows direction, not a size for shoe shops.

**What it changes.** Give each event a small chance of error: a sale, an exchange, a receipt, a transfer, a count. Raise that chance when the shop is busier than its staff can handle, for new staff and when the stockroom is over-full. No source measures those multipliers for entry errors. The suggested 1.2 to 2 times for new staff and 1.5 to 3 times for crowding are engineering ranges.

### 2.3 What wrong records and hidden stock cost

| Finding | Class | Id |
| --- | --- | --- |
| Frozen items cost 1.1% of sales and 3.3% of gross profit (a calculation, not a field test) | measured-adjacent | R1-014 |
| Correcting records: +4 to 8% sales | measured-adjacent | R1-013 |
| One storewide count: about +11% for two months (one treated store) | measured-adjacent | R1-011 |
| All of that lift came from overstated records | measured-adjacent | R1-012 |
| Outside audits in 60 stores raised sales (randomised) | measured-adjacent | R1-016 |
| Ten retailers: +1.5 to 5.5% sales from radio tags | retailer-estimate | R1-019 |
| 3 points of accuracy worth about 1% of sales | retailer-estimate | R1-037 |

**The path matters.** In a chain, an overstated record stops the automatic reorder, and the shelf stays empty. Few small shops reorder automatically. There the loss runs through three smaller paths:

1. The owner looks at a report and does not reorder a size that is gone.
2. Staff promise a pair, spend minutes looking and the customer leaves.
3. The web shop sells a pair that is not there.

**What it changes.** The audits' complaint that wrong records barely change sales is fair. The fix should be modest: about 1 to 4% of sales in a badly kept shop and near zero in a tidy one. A bigger effect would make "count your stock" win too easily.

### 2.4 What is special about shoes

- **Mismates** are described as a common issue by a retailer of 40 years, with no rate (practice; R1-022). The advice is a mismate bin checked weekly. Hopeless singles are sold cheaply, and some brands give credit (R1-023).
- **Displays:** a luxury shoe department had 10% of styles missing from the floor (measured-adjacent; R1-038). Macy's reported 30 to 35% of display styles missing before a fix (R1-039). Lord & Taylor credited fuller displays with +4% sales (retailer estimate; R1-047). A style with no display shoe hardly sells, whatever the record says.
- **Depth:** 5 to 18 pairs stand behind each display shoe (practice; R1-074). A 2003 mall chain held about 15 pairs per style (R1-096).
- **Single-shoe theft** happens: over 100 right shoes went from one Cincinnati shop (anecdote; R1-068). Thieves also leave empty boxes, so a box count looks right (R1-067).
- **Damage from trying on:** no rate found.

### 2.5 Shrink: how much, from what, and in what pattern

- **Level:** US chains averaged 1.6% with a median of 1.4% (R1-040). Footwear was 1.5% or less and specialty apparel 1.9% (R1-041). A consultant to independents calls anything under 2% respectable (retailer-estimate; R1-108). In a software-seller survey, 68% of small and midsize US retailers put theirs above 1.5% (R1-102, low confidence).
- **Split in US chains:** outside theft 36%, employees 29%, process errors 27%, unknown 6%, other 1% (R1-042).
- **Split in Canada:** 43% outside, 33.4% employees, 19.9% paper errors. This is a share of incidents, so it cannot be put next to the US figures (R1-045).
- **Small shops:** crime of any kind hit 24% of premises with 1 to 9 staff, against 42% with 10 to 49 (R1-104).
- **Employee theft** is rare per shop and serious when present. The median case ran 12 months, and a third were found within six (R1-064). In retail cases, 39% involved goods, 20% cash taken before it was rung up and 11% false refunds or voids (R1-065). The last two damage the sales history, not only the stock.
- **Discovery:** in a Michigan shoe shop a coworker noticed the gap, not the till (anecdote; R1-103).

**What it changes.** Replace a steady percentage with four streams:

1. Rare single thefts in most shops.
2. A repeat thief in a small share of shops.
3. An employee episode with a start and an end, in 2 to 8% of shops with paid staff a year (engineering range, above the known 1 to 2%).
4. Mistakes, which cancel in part.

Burglary sits apart as a rare large loss. A shop with only the owner has no employee stream. The owner learns the total at a count, never the cause.

### 2.6 Counting

- **How often:** Canada in 2012: 76% once or twice a year, 6% never (R1-046). See also R1-024, R1-030 and R1-050.
- **When:** end of January or end of July, when stock is lowest, closing at 5 p.m. (practice; R1-055).
- **How fast:** 209 items per person-hour by barcode (R1-018). A Dutch shoe chain counts 20,000 to 25,000 items with the whole team in one day (R1-032). A counting firm sends two to three people for 3,000 units (R1-061). Use 150 to 600 pairs per person-hour.
- **What is counted:** one well-known guide has shops count by price point, not by size (R1-056). This gives a dollar total and fixes no size record.
- **Quality:** counts can add errors (R1-027, R1-051, R1-085, R1-099). In one system, a wrong step at the start can set the whole stock file to zero (R1-027). Selling during a count spoils it.
- **Price of outside help:** 0.02 to 0.10 USD an item, with minimum bills of 1,500 to 5,000 USD (retailer-estimate, unsourced; R1-059, R1-060). Most small shops will do it themselves.
- **Frequency works:** stores audited twice a year had far lower error than stores audited yearly (measured-adjacent; R1-006). A randomised experiment supports the direction (R1-016).

**What it changes.** Offer three count types: full by size, full by value and a short list. Each has hours, lost evening trade, a miss rate (1 to 3% wrong after a careful count, 3 to 8% after a rushed one; engineering range) and a decay afterwards.

### 2.7 Receiving

- **Errors:** 69% of orders from brands to large retailers had some error (R1-036). These are huge orders, and the authors say the sample was not representative. For a small shop use 5 to 20% of deliveries with at least one wrong or missing pair (engineering range).
- **Claim windows:** 30 days at BILLY (R1-077). At Allbirds goods count as accepted after 14 days (R1-078). Kerrits gives 14 days and takes a 20% restocking fee on other returns (R1-079).
- **Open orders:** a default setting that back-orders short items leaves old orders open, so "on order" is overstated too (R1-080).
- **Direct deliveries:** goods sent straight from a vendor had more accurate records than goods through the chain's own warehouse (R1-007). Most independents receive direct, which points to fewer errors than chain figures suggest.
- **Time from door to shelf:** nothing usable found. See section 4.

### 2.8 Back room and space

| Shop | Pairs per gross sq ft | Note | Id |
| --- | --- | --- | --- |
| Mast Shoes, 2,600 sq ft | 3.8 | overflowed to a warehouse | R1-071 |
| Mast Shoes, 4,500 sq ft | 2.2 | everything fitted | R1-071 |
| Shoe Carnival, self-serve | 2.3 | 15% of space off the floor | R1-070 |
| Finish Line, 2003 | 1.7 | mall stores | R1-096 |
| Chiappetta | 1.3 | very large, with a repair shop | R1-072 |

- Foot Locker keeps 41% of US store space off the selling floor, and 39% in Canada (R1-069).
- Overflow goes to a basement, storage unit or container (R1-076, R1-090, R1-098). Carried-over winter stock sits there for a season.
- Lack of space already limits order size in one New York shop (anecdote; R1-075).
- More stock still raised sales overall in the one chain study (R1-049). Crowding should be a drag on that gain, not a reversal below capacity.

**What it changes.** Give each shop a floor area, a back-room share and a comfortable capacity near 2.5 pairs per gross square foot. Above it, raise fetch time and the can't-find rate. Past about 3.5, make the owner rent space or refuse goods.

### 2.9 Returns handling

- US shop-only returns were 10.02% of sales in 2023, against 17.6% online (R1-087). A fitted shoe shop should sit at or below this: 3 to 12% of units (engineering range).
- Worn pairs are accepted by some chains, mostly for credit (R1-088, R1-089). They seldom go back at full price.
- Clothing executives said 47% of returned items resell at full price, 42% at a discount and 12% not at all (retailer-estimate; R1-081). That is mostly mail returns. A shop that inspects at the counter should do better: 75 to 92% back at full price (engineering range).
- One franchise keeps separate sellable and non-sellable stock, sends vendor returns in monthly batches and warns that the piles get mixed (practice; R1-028).

### 2.10 Things the brief did not list

- **Owners meet both kinds of error.** Their stories describe a system showing two pairs where the shelf has one (anecdote; R1-052), and small shops finding more on the shelf than in the system (anecdote; R1-054).
- **Display gaps** matter as much as stock gaps. A style can be in the back room and invisible (R1-038, R1-039).
- **The "unknown" class and dummy stores** (R1-092, R1-057). A sale without an item reduces no size record. It leaves an overstated record and a gap in that style's sales history.
- **Short lists beat full counts per hour** (R1-100). Which list is best depends on the goal: busy items for wrong records, low recorded stock for hidden stock-outs.
- **Errors cluster by product** (R1-101) and swap look-alikes (R1-106).
- **"On order" is a third wrong number** (R1-080).
- **Stock by location may not exist.** A 27-shop Quebec chain saw one total for all shops (R1-094).
- **Late syncing** between till and web makes errors with no human mistake (R1-095).
- **Employee fraud corrupts the sales file** as well as the stock (R1-065).
- **Many owners do not look into the difference.** One consultant says most stores take a casual approach to count results (R1-108). Advice to investigate may be ignored.

## 3. What contradicts what

| Point | One side | Other side | How to treat it |
| --- | --- | --- | --- |
| How accurate shoe records are | 35 to 51% right in chains (R1-001, R1-003, R1-084) | 85 to 95% in Dutch shoe chains (R1-030, R1-031) | Different units: a record can be wrong by one while total pairs are nearly right. Keep the range wide. |
| Do understated records hurt? | The European study reports the same harm from both directions (R1-013; full report not opened) | In the UK study only overstated records cost sales (R1-012) | Give understated records a small cost: a false "no" and a needless reorder. |
| Do busy periods cause errors? | Fitting-room traffic hides stock (R1-093) | Promoted items had fewer errors in grocery (R1-005) | Attention matters as well as volume. Tie the effect to staff hours per customer. |
| Does staff turnover raise losses? | More misplaced goods (R1-105), more shrink (R1-082, weak) | No effect in a randomised trial (R1-109) | Act on finding and entry errors, not on theft. |
| How common is theft in small shops? | 68% of small US retailers claim shrink above 1.5% (R1-102) | Most small English shops noticed none in a year (R1-062) | The first is a vendor survey, the second counts only noticed theft. Most of a small shop's shrink may be error. |
| Canadian shrink | 1.04% in 2011 (R1-044) | 1.5% in 2024 (R1-086) | The later figure has no method. Use a median of 1.1% with a wide tail. |
| Tidy stockroom | Crowding hides stock (R1-049) | The untidy stores sold more (R1-091, anecdote) | Tidiness costs staff time. Do not reward it by itself. |
| "65% accuracy" | Vendor blog: average accuracy is 65% (R1-020) | The study found 65% **in**accurate (R1-001) | The vendor turned the number round. Do not use it. |
| Radio tags in small shops | A Florida shoe retailer praised them in 2010 (R1-050) | The same retailer dropped them by 2015 (R1-051) | Do not assume independents have them. |

**On the audits.** Three statements need care:

- "Wrong stock records barely change sales" is a real gap, but the evidence supports a small effect for a shop without automatic reordering.
- "Buy more always wins" is rightly called wrong. The evidence for a space limit is good, yet more stock did still raise sales in the chain study (R1-049). The penalty should start near capacity.
- "Returns of 0 to 40%" is too wide for a shop. The upper end has no support in what I found for shops.

## 4. What was not found

| Open question | Smallest real observation that would settle it |
| --- | --- |
| Size-level accuracy in an independent shoe shop | One full count by size, set against the till's export from the same evening |
| How errors split between overstated and understated in such a shop | The same count |
| Whether entry errors bunch on busy days or with new staff | Till export with staff id and time, plus count corrections, for one shop over six months |
| Time from carton arrival to sellable | Arrival time and receipt time for 20 deliveries, half of them in season |
| Share of small deliveries with a wrong or missing pair | 30 deliveries checked pair by pair against the packing slip |
| Share of shops that receive in bulk without checking | Ask ten owners to show their last delivery being entered |
| Pairs counted per person-hour in boxes on shelves | Time two people on one wall of about 500 boxes |
| Rate of mismates | Open 500 boxes during a count |
| Damage from trying on | One shop's damaged and marked-down list for a season |
| Time to fetch a pair, and how often the customer leaves | Watch 100 requests on a Saturday |
| Shrink by cause in US or Canadian independents | Two yearly counts from each of five shops. Cause will stay partly unknown. |
| Share of shop returns resold at full price | Tag 50 returned pairs and follow them |
| Independents that never count | A question in owner interviews |

No Canadian source separates independents from chains. Canadian settings here rest on one 2012 survey, one 2024 statement and a few single cases.

## 5. Search log

All searches ran on Dec 31, 2026.

| Search topic | Result |
| --- | --- |
| DeHoratius and Raman record inaccuracy; "execution, the missing link" | Abstract, a magazine summary and a table in a later open paper. Full papers not opened. |
| Ton and Raman, phantom products | Abstract only |
| Rekik and co-authors, UK grocery | Full text on arXiv. Best single source for error shape and causes. |
| ECR Retail Loss record accuracy report | Project page read. The report itself refused automated access. |
| Kang and Gershwin | Cited in another report. Its freezing effect was seen only in a search extract, so it is not recorded as a claim. |
| Chuang and Oliva; Chuang, Oliva and Liu | Abstract and table entries |
| Hardgrave radio-tag studies, shoes and denim | University news pages. The working-paper links now lead to a home page. |
| Beck, ten retailers | Short guide and full report read (web archive) |
| American Apparel radio-tag claims | Company claims only. Not used. |
| Shabani; low stock and sales | No usable figure |
| Count prioritisation | Abstract only. The open copy did not connect. |
| Mismates in shoe shops | One retailer's pages. Nothing with a rate. |
| Reddit and shop-staff forums | Blocked. No forum evidence from there. |
| US shrink surveys, footwear figures | 2023 survey read. The 2017, 2018 and 2020 files returned "not found". |
| Canadian shrink | 2012 survey and 2025 article read |
| Theft in small shops | UK government surveys read. No US equivalent for small shops found. |
| Employee theft cases in shoe shops; examiners' 2026 report | Local news: two employee cases and two thefts by outsiders. Report read. |
| Pairs counted per hour, shoes | Nothing |
| Manual count error rate | Nothing beyond R1-051, R1-085 and R1-099 |
| Counting-service prices | Vendor guides only |
| Dock-to-floor time in small shops; receiving-day routine | Nothing usable, searched twice |
| Vendor shortage and claim terms | Several brand pages read |
| Stockroom size; pairs per shop; off-site storage | Company filings, trade press and local news |
| Returns resale; shop-only return rate | Industry release read. Resale split is from a vendor survey. |
| Staff turnover with shrink or accuracy | One randomised trial read (R1-109). A US chain study (Ton and Huckman) links turnover to lower margin, less so where stores follow set routines. It does not report stock accuracy, so it is not a claim. |
| Shoe-retailer podcast transcripts | 25 episodes searched for stock terms. Two useful remarks. |
| Shrink benchmark for independent shoe shops | No survey. One consultant's goal (R1-108). |

**Refused or missing pages, not worked around:** the Cardiff University repository, Scribd, SupplyChainBrain, CORE, Retail TouchPoints, PRWeb, Loss Prevention Media, the University of Modena repository and the Press Herald.
