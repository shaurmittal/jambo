# How the simulated world works

This is the whole simulator in one sitting, for a reader who will not open the code. Every statement comes from the assumption register in `02-assumption-register/`, which was written from the source code. The codes in brackets, such as (OWN-006), are register entries where the detail, the exact numbers and the evidence are.

**What is described:** the simulator on branch `shaurya/simulation` at commit `b289c9c` (30 Dec 2026), with the settings list called `EVERYTHING`. That is the world of the 128 shops the founders were asked to judge. A different settings list gives a different world (OFF-001).

Figures "in the 128 shops" are what those shops drew. Figures "in nine shops run" come from nine of them played through all 480 days for this audit. They show what happens, not how often across all 128.

---

## 1. The world on one page

- **A run is a batch of shops, each alone in the world.** No two shops share a customer, a street or a competitor. They share only the weather of their time zone, a regional fashion mood, and their suppliers' bad fortnights (RUN-001, ENV-002).
- **A shop sells either shoes or clothes**, has one owner, one bank account and no employees. Staff exist as a wage bill (SHOP-001, OWN-001, FIN-007).
- **A run lasts 480 days**, from Monday 5 January 2026. Time moves a day at a time. Each day has an opening, customers, a closing, and the owner's evening (RUN-003, RUN-006).
- **Customers are anonymous single visits.** Each buyer arrives wanting one exact item in their size. If it is on the shelf they buy it. If not, they may take a substitute or leave (CUST-001, RUN-009).
- **What customers want does not depend on what is on the shelf**, and no discount, window or reputation brings an extra person in, with two narrow exceptions (RUN-019, CUST-005, TRAF-006).
- **The owner sees only the shop's records**, never the truth. Every evening the owner pays bills and, with what is left, reorders by fixed personal rules (OWN-002, OWN-006, OWN-014).
- **Suppliers are brands** with a promised wait of 3 to 45 days, packs, minimums, late and short boxes, gaps in their own stock, bills with terms, and limited patience (part 06).
- **Money is the only constraint.** Nothing takes time or labour. A shop whose rent or wages stay unpaid for one to three months closes for good (FIN-015).
- **The stock record and the shelf are two numbers**, and they drift apart in six ways (part 08).
- **Everything is written to two sets of tables**: what the shop's systems would show, and the hidden truth. A model sees only the first (OBS-001).
- **Nearly every number is the builders' choice.** Of 262 assumptions, 40 rest wholly or partly on a founder's estimate and one on a shop owner's own words. None was measured from real sales data.

---

## 2. A shop, as it is drawn

Each shop is created once, from a starting number, by drawing its traits from ranges. Most traits are drawn independently of each other (SHOP-012).

| Trait | Range | In the 128 shops | Entry |
| --- | --- | --- | --- |
| Kind | Shoes or clothes | 78 shoes, 50 clothes | SHOP-001 |
| Place | Toronto, New York, Los Angeles or Vancouver time. Nothing else about place | 42, 34, 27, 25 | SHOP-002 |
| Hours | One opening and closing hour, every day | 6 to 13 hours open | SHOP-004 |
| Visitors a week | 30 to 2,400 | 49 to 2,390, middle 595 | SHOP-005 |
| Share of visitors who want to buy | 5% to 65% | middle 36% | CUST-002 |
| Yearly sales | Kept between about $120,000 and $3 to 5 million | | SHOP-009, SHOP-010 |
| New or existing | 10% to 30% new | 31 new, 97 existing | SHOP-011 |
| Styles | 50 to 100 (smaller), 85 to 170 (mid-sized), a few far outside | 16 to 298 | CAT-001 |
| Colours per style | 1 to 5 | | CAT-003 |
| Cost of an item | $3 to $150 | middle of a shop's range: $40 | PRC-001 |
| Markup | 1.2 to 4.0 times cost | middle 2.3 | PRC-002 |
| Suppliers | 1 to 60 | middle 8 | PRC-004 |
| Opening stock | 3 to 40 weeks of expected sales | 169 to 38,000 units, middle 2,740 | CAT-005 |
| Rent | 5% to 12% of usual sales; 1 in 10 owns the building | | FIN-004 |
| Wages | 15% to 25% of usual sales; 1 in 10 is family-run | | FIN-006 |
| Cash on day one | 1 to 16 weeks of spending | $3,400 to $829,000, middle $75,000 | FIN-002 |

A shop has no floor area, stockroom, neighbourhood, competitors, website or staff (SHOP-013).

---

## 3. One day, start to finish

**Before opening.** Everything the owner arranged happens at the instant the doors open (RUN-005): boxes that are due arrive and are on the shelf and in the system at once (REC-005); price changes take effect; the sizes chosen for counting are counted, perfectly (REC-013); leftovers of dropped styles go to a jobber (OWN-032).

**During opening hours.** Visitors arrive at random moments, more at the shop's busy hours. Each is dealt with at once, however many come (RUN-010). A buyer asks for an item. If a unit is physically there, it is sold at the till price of the day (RUN-011). If not, the customer goes down their own list of substitutes or leaves. The shop's systems record the sale and nothing else (OBS-010). Returns come in and are refunded in full (RUN-012). Now and then a unit vanishes unnoticed, a sale is rung up as the wrong size, or a pair goes back in the wrong box (part 08).

**At closing.** The stock system's figure for every size is noted, and so is the true figure, in separate tables (OBS-003).

**The owner's evening**, in this fixed order (part 07):

1. Book the day's sales and refunds into the bank.
2. Check supplier bills against what was typed in; take credits.
3. Receive today's bills: rent, wages, card fees, freight, loan.
4. Pay what is due. Rent and wages first, suppliers after. Each bill in full or not at all.
5. On set evenings, look at how the shop is doing. Start or stop a rescue step.
6. Take the owner's pay, if anything is left.
7. Close for good if the landlord or staff have been unpaid too long.
8. Decide what to order, what to mark down, what to count tomorrow.

On a day the shop is shut nobody comes and nothing goes missing, but the owner still has an evening and boxes still arrive (RUN-008).

---

## 4. Who comes in

**How many.** A shop's weekly visitors are spread over the days by its own pattern, then moved by:

| What moves footfall | Size | Entry |
| --- | --- | --- |
| A yearly wave peaking on a random day | 10% to 65% up and down, in two shops in three | TRAF-002 |
| Day of the week, hour of the day | The shop's own pattern. In the 128, weekends are busier in 67 shops and quieter in 53 | SHOP-007, ENV-011 |
| Five trading seasons | In the middle shop: Christmas run-up 1.7 times, Black Friday 1.45, Boxing week 1.9, back-to-school 1.35, quiet winter 0.81. One shop in five does not feel a given season | ENV-008, ENV-009 |
| Weather | One number per time zone per three days; can cut or raise visits by up to 90% | ENV-001 |
| Seven public holidays | Each shop decides once which it closes for | ENV-003 |
| One-day shocks, with no stated cause | On up to 6% of days, from one twentieth to eight times normal | ENV-007 |
| Good and bad runs of weeks; slow growth or fading | Middle shop about 40% and 12%. No cause | ENV-012 |
| A lasting loss of 15% to 60% of visitors, no reason given | Drawn by 38 of the 128 shops | ENV-014 |
| A new shop building up | Starts at 30% to 100%, full in 3 to 18 months | ENV-015 |
| The shop's name for sending people away empty-handed | Two shops in three; wears off | CUST-020 |

Nothing else moves footfall: not the shop's stock, prices, window, service or marketing (TRAF-006). There is no economy and no local life (ENV-016, ENV-017).

**Who they are.** A visitor has a size and, in most shops, one of up to five "kinds": ordinary, bargain hunter, wants-one-exact-shoe, easy-going, or returns-a-lot (CUST-010). There are no named or repeat customers, no families, no budgets, no ages (CUST-030).

**What they do.**

| Behaviour | Numbers | Entry |
| --- | --- | --- |
| Only try something on, never buy | None in a quarter of shops; elsewhere 5% to 60% of non-buyers | CUST-015 |
| Want a second item | Shoes 0% to 30% of buyers, clothes 5% to 75% | CUST-016 |
| Accept a substitute when their choice is gone | Never in half of shops; elsewhere 10% to 95% | CUST-006 |
| Take the next size of the same shoe | A few | CUST-017 |
| Respond to a markdown | Not at all in half of shops' ordinary customers | CUST-007 |
| Wait for a markdown | In two shops in three, some | CUST-021 |
| Come back for a size that was gone | In two shops in three, up to 60% of the empty-handed | CUST-022 |
| Bring a purchase back | 0% to 40% of sales by shop, middle 18%; three shops in ten take nothing back | CUST-023, CUST-026 |
| Returned goods that cannot be resold | About a quarter, refunded in full | CUST-025 |

---

## 5. What is wanted

Every style in a colour has a fixed, hidden **appeal**. In a typical shop the best tenth of items is wanted about 17 times as much as the worst tenth (DEM-002, DEM-003). Two colours of one style are unrelated (DEM-004). Appeal is then shaped by:

- **A life story**, one of four: a basic that never ages, a fad that halves again and again, a slow starter, or a seasonal item with one peak a year (DEM-005 to DEM-009).
- **Core or seasonal.** About four styles in ten are core. The rest have a season of three to seven months and are wanted little outside it (DEM-012).
- **Trends**, in half the shops: for one to six weeks a group of styles is wanted 1.5 to 8 times more, or less (DEM-011).
- **A regional price mood** that favours cheaper or dearer items for months (DEM-010).
- **Size.** Customers' sizes follow the shop's own mix, and some styles sell their small or large sizes better (SHOP-008, DEM-015).

A new item is wanted at full strength from its first minute (DEM-017). Weather and holidays change how many people come, never what they want (DEM-019). A wider range makes more visitors want something; a range that shrinks loses none of them (DEM-013). No two shops sell the same product (DEM-020).

---

## 6. The owner

One person decides everything, alone, by rules that are fixed for the run (OWN-001). The owner is never ill, away or tired (RUN-007). Owners differ by a hidden "careful" score that bends about fifteen habits together, and by many separate traits (OWN-005).

**What the owner knows.** The shop's own records: sales, the stock figure, orders, deliveries, bills. Plus two things somebody saw: what was cleared out, and shelves found empty when the till said otherwise (RUN-020). The owner judges how fast an item sells from the last two to eight weeks, allowing for days out of stock up to a point (OWN-003, OWN-004).

**Reordering.**

| Rule | Numbers | Entry |
| --- | --- | --- |
| How often the owner looks | Every 1 to 21 days (middle 4), skipping up to 40% of those | OWN-008 |
| When orders go to a brand | A fixed evening of the week for most | OWN-009 |
| How much | Enough to cover the supplier's wait and the gap to the next look, plus a margin | OWN-006 |
| Caution | Nine owners in ten refill lightly until an item has sold steadily for about two weeks | OWN-010 |
| By hand | Three owners in four change some orders to a round number or a pack more or less | OWN-012 |
| When money is short | Tonight's free money is shared out in a fixed order of urgency | OWN-014 |

**New styles and seasons.** New styles arrive in collections, 0 to 6 a year (CAT-009). The owner buys a new style sight unseen, by what the shop sells of that size and their own belief in it (OWN-016, OWN-017). A seasonal style is mostly bought once, before its season, at 50% to 110% of what is expected to sell (OWN-019). Orders for a season go in four to eight months ahead (OWN-023). Owners chase a seasonal hit, the more so the bigger it is (OWN-022).

**Markdowns.**

| Rule | Numbers | Entry |
| --- | --- | --- |
| When | After 20 to 180 days without a sale (middle 52) | OWN-025 |
| How much | First cut 5% to 30% up to 70% (middle 18% to 43%). About a quarter of items are never cut | OWN-026 |
| Deeper | Three owners in four cut again after 14 to 60 days, down to 40% to 80% off | OWN-027 |
| Ends | Only when the record says the last pair is gone | OWN-028 |
| Short offers | Every 14 to 56 days, on a random item or the whole shop | OWN-030 |
| Leftovers | Dropped styles are sold to a jobber after one to six months for 5% to 50% of cost | OWN-031, OWN-032 |

The owner does not choose which new styles to take: every style in a collection comes, and the only choice is how many. The owner never changes a full price, never negotiates, never returns goods to a supplier, never moves stock to another shop, never takes a special order, advertises only as a rescue step, and never changes their habits (OWN-035).

---

## 7. Suppliers

A supplier is a brand, the same for every shop that buys from it. Across the 128 shops there are 1,041 of them (SUP-001). Each is one of three kinds: established (55%), small (40%) or badly run (5%), and the kind sets how often it lets a shop down (SUP-002).

| What | Numbers | Entry |
| --- | --- | --- |
| Promised wait | 3 to 45 days, middle 11 | SUP-004 |
| Packs | Single-size packs of 1 to 12, mostly cut to single pairs for a small shop | SUP-005 |
| Smallest order | $100 to $1,000 for four brands in five | SUP-008 |
| Minimum pairs of a new style | Half of brands: 6 to 12, or 24 to 36 | SUP-009 |
| Late boxes | Established 5% to 26% of boxes, small 14% to 44% | SUP-014 |
| Short boxes; orders never sent | Some; about 2% of lines never sent | SUP-018, SUP-019 |
| Out of a size between production runs | About 8% of the time | SUP-022 |
| Stops making a shoe | Up to 40% of its line a year, and tells nobody | SUP-023 |
| Time to pay | 0 to 60 days, middle 31 | SUP-025 |
| Wrong bills | About 1 in 16 | SUP-026 |
| If paid late | Cash on delivery, then no more boxes, then slow forgiveness | SUP-030 |

In nine shops run, of 30,163 order lines 42% arrived on the promised day, 25% early, 19% late and 15% never. A quarter of all promised days fall on a day the supplier does not deliver, so about half of "early" and "late" is that rule alone (SUP-013).

What a supplier has in stock never depends on what shops want. A hit is no scarcer than a dud (SUP-024; the rule that would change this is built and switched off, OFF-003). Between order and box the shop is told nothing (SUP-020). There are no reps, trade shows, returns to the supplier, faulty goods, discounts for volume beyond a rarely used carton, or suppliers that fail (SUP-031).

---

## 8. Money

One bank balance per shop. Takings arrive the evening a sale is entered. There is no sales tax, no cash-versus-card, and nothing waits to settle (FIN-001).

**Going out:** goods; rent; wages; card fees of 1% to 3.5%; freight of 1% to 8% of goods received in seven shops in ten; repayments on an old loan in four shops in ten (FIN-004 to FIN-011). Nothing else. No tax, insurance, utilities, software or accountant (FIN-033).

**The owner's pay** is $1,000 to $15,000 a month, comes after every bill, and stops in a losing shop. Once or twice a year the owner takes home everything above their cushion: in six of nine shops run, $18,700 to $947,500 in the run (FIN-017, FIN-018).

**When money runs short** the owner first orders less. Each owner then notices trouble at their own speed (four tempers) and works through a personal list of two to five steps, in order (FIN-019, FIN-020): cut their own pay, cut staff hours, ask for a bank loan, run a sale, freeze buying, buy lighter for next season, narrow the range, clear old stock, ask the landlord and suppliers for time, try to win customers back, ask for lower rent, or close on purpose with a closing sale (FIN-008, FIN-021 to FIN-031).

**Closing.** A shop whose rent or wages stay unpaid for 30 to 90 days closes for good and its data simply stops (FIN-015, RUN-016). The builders count 26 of the 128 shops closing within the 480 days: 17 of 97 existing shops and 9 of 31 new ones. One of the nine shops run for this audit closed, on day 96.

Cutting staff hours lowers the wage bill and changes nothing else: not sales, not service, not mistakes (FIN-008).

---

## 9. Records, and the data that comes out

**How the stock record goes wrong** (part 08): unnoticed loss (103 of the 128 shops), a delivery mistyped (104), an afternoon's sales keyed in next morning (75), a sale rung up as the wrong size or colour (90), a pair put back in the next size's box (110), and a till that is already wrong on day one (the 97 existing shops).

**How it is put right:** a count of the whole shop one to four times a year, mostly in January and February (115 shops); a look at a few suspicious items each evening (90); and staff reporting an empty shelf where the till showed stock.

**The result** in nine shops run: the record was wrong on 0.7% to 47% of size-days depending on the shop. The till showed stock over an empty shelf on 0.3% to 5.6% of size-days (REC-014).

A wrong record misleads only the owner. Staff always look on the shelf, so a till that says "none" never loses a sale (REC-015). A pair in the wrong box is sold as the size on the box and nobody ever notices (REC-008). A count is always exactly right and costs nothing (REC-013).

**The data.** Fifteen "observed" tables hold what the shop's systems would show: sales, returns, a closing stock figure for every size every day, stock adjustments, the product list, orders to suppliers, deliveries, price changes, the books, the daily bank balance, and the shop's hours and open days (OBS-001). They are complete, clean, instantly up to date and never edited (OBS-002, OBS-005). Up to 28 "hidden" tables hold the truth: what every customer asked for, what was really on the shelf, every mistake, what each supplier will really do, and the owner's reasons.

A model is given a cut of the observed tables as of a moment, and nothing else (OBS-011). A forecast is scored against the hidden answer key: what each person first wanted, on the day they first asked (OBS-014).

The shop itself never records an unmet request (OBS-010).

---

## 10. What ties things together, and what does not

The brief's own example chain exists, link by link: bad weather cuts footfall, lower sales squeeze cash, bills go unpaid, suppliers lose patience, shelves empty, customers leave, some stay away. In practice an owner short of money orders less long before a supplier goes unpaid, so the middle of that chain is rare: 153 of 23,973 supplier bills were late in nine shops run (part 09, area M).

Loops that are **not** there:

- Staffing to service, sales or mistakes.
- Discounts or marketing to footfall.
- What is on the shelf to what people want.
- Good availability to a growing following.
- A shop's price level to how much it sells.
- A shop's success to its growth.
- One shop to another.
- What shops order to what a supplier has left.

---

## 11. The auditor's reading: what matters most

This section is judgement, not measurement. Each line is a hypothesis to put to real retailers, and none has been.

**Built with care, and likely to be recognised by a retailer:**

- Shelf and record kept apart, with several distinct ways for them to drift (part 08).
- Suppliers that are late, short, out of stock and impatient, with minimums and payment terms (part 06).
- An owner who works only from records and runs out of money (parts 05 and 07).
- Demand that the shop never sees, kept as a separate hidden truth (OBS-014).
- Wide differences between shops in almost every number.

**Likely to be disputed:**

- A customer always wants one exact item, and no discount brings anyone in (RUN-009, CUST-005).
- In half of shops customers ignore markdowns, at a default nobody chose (CUST-007, OFF-004).
- A hit is no harder to reorder than a dud (SUP-024).
- Weekends are quieter than weekdays in four shops in ten (SHOP-007).
- A shop's traits are unrelated to each other and to its place (SHOP-012, CAT-010).
- Wrong records cost almost no sales (REC-008, REC-015).
- Surviving shops are more profitable than real ones, because many costs are missing (FIN-033, FIN-018).

**Likely to be called missing:**

- People. No staff, so no selling skill, service, rota, lateness or busy-day chaos (FIN-007, part 09 area C).
- Time and effort. Nothing takes any (part 09 area D).
- Place. No neighbourhood, competitor, online rival, tourism or local event (ENV-017, SHOP-013).
- Relationships. No regular customers, no rep, no favour from a supplier (CUST-001, SUP-031).
- Product meaning. An item is a code: no brand name, category, gender or price point that customers recognise (DEM-001).
- Messy data. The simulated files are far cleaner and more complete than a small shop's (OBS-002 to OBS-007, OBS-015).

**For anything trained or tested here**, three assumptions decide the most:

1. The data handed to a model includes a daily stock history, purchase orders and the shop's books (OBS-003, OBS-006, OBS-007). A real pilot shop may have none of these.
2. "True demand" is exact because every customer arrives with one exact wish (OBS-014, RUN-009).
3. The settings list a dataset is made from is the world it describes (OFF-001).
