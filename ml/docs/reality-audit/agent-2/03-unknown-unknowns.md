# What nobody asked about

**Agent 2, simulator reality audit, Dec 30, 2026.** The brief calls this the most important part of my job: find what neither the founders nor the builders thought to ask. This file holds those findings, the reverse list (things the simulated world has that a retailer would dispute), and the score of the twenty predictions I wrote down before opening the code.

## How "nobody asked" was established

A finding belongs here only if it passed three checks. I ran each one; none is taken from a summary.

| Check | What I did | Result |
| --- | --- | --- |
| The code does not have it | Searched every code file in the simulator for the words that would have to appear (script and word lists in `05-coverage.md`), then read the surrounding lines for any word that did appear | Stated per finding |
| The builders' papers do not discuss it | Searched all 109 papers in `ml/docs/` and the 9 project papers in `docs/` for the same topics, then read each hit | Stated per finding |
| The founders did not ask an owner about it | Read the full list of 24 questions put to the shop owner, all the answers, and the founders' list of 26 reasons shops struggle | Stated per finding |

Each finding is then put in one of three groups, because they call for different responses:

- **Group A, never raised.** No trace in code, papers or questions.
- **Group B, noticed as a detail, consequence not followed.** A paper mentions it in a line, and nobody worked out what it does to a test of Jambo.
- **Group C, left out on purpose, and I think the reason no longer holds.** The builders decided it would "look like fewer people buy" or belonged to a later product. I say why I would look again.

**What is fact and what is not.** "Real shops do this" rests on the picture in `01-independent-reality.md`, where each line says whether it has a published source, is common trade knowledge, or is my reasoning. No retailer was interviewed for this audit. Every finding below is a hypothesis until a retailer confirms it, and each ends with the question that would settle it.

---

## The twelve findings, most important first

### N-1. The owner that Jambo is measured against is invented, and nobody has checked how good that owner is (Group A, P0)

**What the simulator does.** Jambo's worth is measured by swapping the simulated owner's way of buying for another way, in the same world with the same shoppers, and comparing dollars (`decision_table.py`). So every result is "better or worse *than the simulated owner*".

**What nobody asked.** How good is a real owner at buying? The simulated owner's skill is a stack of assumptions: how far back they look, how wrong their guess of footfall is (anything from half to double the truth), how good their "eye" is (from no idea to good, evenly), how often they depart from their own rule, and whether they see a season coming at all. On that last point, 3 simulated owners in 10 expect every coming month to be like the last few weeks, Christmas included (`world/season_view.py`, `SEES_NOTHING = 0.3`). The results of that stack are striking. In the builders' own counts the middle shop sells 54% of a season's buy by the end of the season, a third of seasonal sizes sell nothing in their season, and a quarter to a third of shoppers do not get their first choice. The one owner who was asked expects to sell 70% and mark down 30%.

**Why it matters.** If simulated owners buy worse than real ones, any sensible method will beat them by a wide margin and Jambo will look better than it is. If they buy better, Jambo will look useless when it is not. This sets the size of every headline number Jambo will ever quote from the simulator. It is the single largest unknown in the project, and it is not on any list I found.

**What would settle it.** Three numbers from each of several real shops: of ten pairs bought for a season, how many are left at the end; of ten customers who ask for a shoe, how many leave without it because of size; and how often a re-order turns out to have been too much or too little. The first is already the builders' open question for the founders.

**Evidence.** `decision_table.py` (how policies are compared); `world/merchant.py` and `world/buying.py` (the owner's rule: recent sales pace over the wait for a delivery, from the shop's own records only); `docs/world/WHY-MISSED.md` (the 54%, the third, and the 27 and 55 in 100); `docs/realism/OWNER-ANSWERS.md` question 3 (70% and 30%). Papers searched for any comparison of simulated owner skill with a real owner's: none found.

### N-2. Advice is carried out exactly, at once, by an owner who never says no (Group A, P0)

**What the simulator does.** A buying method is plugged in as the owner's rule. It is followed in full from the first day. Nothing in the code represents an owner receiving a suggestion, changing it, delaying it, or ignoring it after a bad call. The word search for recommend, advice and approve found nothing in the simulator's world.

**What real owners do.** Jambo's own first rule is that the owner decides: every suggestion has Approve, Edit and Skip. A real owner will follow some advice, trim most of it toward what they would have done anyway, skip what offends their taste, and trust the system less after one visible mistake. (Reasoning, not a published figure for shoe shops.)

**Why it matters.** The measured benefit is the benefit of a shop *run by* the method, which is the most Jambo could ever deliver, and never what it will deliver. The gap between the two could be most of the number. It also hides an effect that cuts the other way: an owner who edits a suggestion with knowledge the system lacks (the school is closing, the rep promised a swap) can make it better.

**What would settle it.** No retailer question settles this before a pilot. What can be done now: report every simulator result as an upper limit, and run the comparison again with an owner who follows only part of each suggestion (for example, moves halfway from their own order toward the suggested one, and skips a share entirely). That needs no new world, only a blended buying rule.

**Evidence.** `assembly_buying_rules.py` (rules "see what the owner sees" and are executed as given); `docs/06-ml-plan.md` line 379 mentions only logging "whether the owner accepted the result".

### N-3. What customers asked for and could not buy is never written down by anyone in the shop (Group A, P0 for the product's central claim)

**What the simulator does.** It knows every request, met or not, and keeps that in hidden tables that no model may read. On the shop's side there is nothing: the till line is "what was sold, never what was first asked for" (`observations/observed.py`). Half of shops take a name when a size is missing, but that list is not a record a model receives either.

**What nobody asked.** Jambo's description says it "captures the demand a POS never sees (what customers asked for and couldn't buy)". In a real shop that capture will be a tired seller tapping a button, or not. It will be partial and skewed: logged more on quiet days than on the Saturday when most asks happen, more by one seller than another, rarely for a size the seller assumes the shop never carries, and almost never for the customer who looked at the wall and left without speaking. (Reasoning.)

**Why it matters.** The simulator can test forecasting from sales. It cannot test the one input that sets Jambo apart, because no simulated shop produces it. Worse, a model could later be handed a clean version of this log built from the hidden truth, and would look far better than it can be with a real, patchy log.

**What would settle it.** Ask retailers: when a customer asks for something you do not have, does anyone note it, where, and what share of asks do you think get noted? Then a "request log" could be added to what a shop records: a share of true requests, lower on busy days, different by shop.

**Evidence.** `observations/observed.py` lines 31 and 277; the table list there has sales, adjustments, orders, receipts, supplier answers, postings and returns, and no log of requests. Papers searched for a request log kept by staff: none found.

### N-4. A shoe comes in seven sizes, and that was noted three times without anyone following where it leads (Group B, P0)

**What the simulator does.** Seven whole sizes on one scale for shoes, five for clothes. A third of shops want every size equally, a third have one peak, a third have two.

**What real shops have.** Half sizes through most of the range, widths in comfort, work and children's shoes, and separate runs for men, women and children. A single colour of one style is commonly 13 to 20 or more separate boxes to stock. (Published sizing and trade sources; file 01, R-003 and R-140.)

**What was noticed.** Three of the builders' papers say in one line each that there are no half sizes. None connects it to three consequences:

1. **Each size sells about twice as often as it would if the same demand were spread over twice as many boxes.** The builders measured their items selling 1.9 times as often as in a real 40-store chain and accepted that as a known gap. The size structure alone could explain a gap of that size. So forecasting a size here is easier than in life.
2. **The cost of carrying a style is understated.** One pair of each size is 7 pairs here and 13 or more in a shop. That changes how many styles a shop's money can cover, which is the trade-off Jambo advises on.
3. **"Take the next size" is a different act.** A half size up is a common, comfortable switch. A whole size up is usually a poor fit and more likely to come back as a return.

The flat size curve in a third of shops adds to this: in those shops the end sizes sell as well as the middle ones, so the most typical leftover in a real shop (the 6 and the 13) does not pile up.

**What would settle it.** Ask retailers: for a typical style, how many size-and-width boxes do you stock, and what share of its sales come from the three best sizes? Then compare the simulator's share.

**Evidence.** `world/business.py` (7 or 5 sizes; `shape = choice(flat, peaked, split)`); `docs/world/NEXT-SIZE.md` line 74, `RUNS-SMALL.md` line 64, the data card line 958 (the three mentions); `docs/realism/WEAKNESSES.md` (the 1.9 times). Widths, and separate men's, women's and children's runs: no mention in any paper.

### N-5. Most of what a supplier offers a shop does not exist, including two of the three offers Jambo's roadmap says it will judge (Group A, P1)

**What the roadmap says.** Jambo will evaluate supplier offers: "is this volume discount, pre-order deal or early-payment term worth it" (`docs/05-roadmap.md`, line 156).

**What the simulator has.** One of the three: a quantity discount on mixed-size cartons. There is no reward for ordering before the season and no discount for paying early. The search of code and papers found neither.

**The rest of the supplier relationship that is missing, none of it discussed in any paper I found:**

| Real practice (file 01) | Why it changes decisions |
| --- | --- |
| A discount, longer time to pay, or free freight for booking the season early (R-161) | It is the reason owners commit months ahead. Without it, "book less, re-order more" always looks right. |
| "Dating": goods arrive in July, the bill falls due in October (R-168) | It is how shops survive the gap before their best season. Without it the simulated cash squeeze has the wrong shape. |
| 1% to 2% off for paying within ten days (R-168, R-217) | "Which supplier to pay first" has a real answer only if some payments earn a discount. |
| A brand's lowest advertised price (R-171) | A markdown suggestion may be forbidden. No simulated markdown is ever forbidden. |
| The sales rep: suggested orders, swaps of slow stock, a word when a hit is running short (R-170) | Much of an owner's buying is a response to a person, not to stock levels. |
| Sending defective or unsold goods back for credit (R-175) | An exit for bad stock that costs no markdown. |
| Closeout offers from brands and other shops (R-150) | A real "supplier offer" that arrives uninvited and must be judged in a day. |
| A brand dropping the shop, or opening a rival account nearby (R-125) | One of the largest shocks an independent can suffer. It cannot happen here. |

**Why it matters.** Three of Jambo's nine planned tasks (supplier offers, payment priority, and markdowns on branded goods) would be tested in a world where the thing to be decided mostly does not exist. A test would pass because the question was easy.

**What would settle it.** Ask retailers which of these they see in a normal year and how large each is. Early-payment and early-booking discounts are small to build and change the owner's sums the most.

### N-6. Nothing is a boot, and winter starts on the same day every year (Group B, P1)

**What the simulator does.** A style has no kind. It is not a boot, sandal, trainer or dress shoe, not men's, women's or children's. A seasonal style is wanted from a fixed date. Weather multiplies how many people come in and does nothing else; I confirmed by search that the weather figure is used only on visits.

**What was noticed.** One of the builders' papers says of a comparison with real data: "What is left: products that stop, and products with seasons of their own, such as sandals and boots. We did not test the second" (`docs/realism/GAP.md`, line 223).

**What nobody followed.** In a real shop the season for a kind of shoe moves with the weather by weeks, and all boots move together. That shared, weather-driven swing is the main risk in a seasonal order: the order is placed in spring for an autumn nobody can forecast. Here each seasonal style has its own fixed dates, so after one year a model can know when demand starts. The hardest forecasting problem in the trade has been replaced by one of the easiest.

**Why it matters.** Seasonal buying is where the builders' own count says most missed sales come from (41% of misses were a seasonal shoe bought once). A model will look good at exactly the task where real uncertainty is highest.

**What would settle it.** Ask retailers: how many weeks does the start of boot season move between a warm and a cold autumn, and how much does a warm autumn cut the season's total? Then give styles a kind and let the region's weather move each kind's season.

### N-7. The shop is exactly as competent on its busiest day as on its quietest (Group A for the link, P1)

Four gaps that look separate are one gap. In a real shop, the Saturday before Christmas is when sales are highest and also when everything else is worst: deliveries sit unopened, nobody counts, pairs go back in the wrong box, the new seasonal hire rings the wrong size, customers leave because no one is free, and the owner has no evening to place orders. In the simulator:

| On a busy day, a real shop | In the simulator | Evidence |
| --- | --- | --- |
| Serves a smaller share of the people who come in | The share who buy does not depend on how busy it is | No service limit in any file; search for queue and capacity found none |
| Leaves deliveries boxed for days | A box is for sale the moment it arrives | `core/store_run.py`: "deliveries come first" |
| Makes more record mistakes | Each mistake has a fixed rate per shop | `record_habits.py`, `wrong_rings.py` |
| Has an owner too busy to order, re-price or check bills | Every task is done in full on the evening it is due | No limit on the owner's time in any file |
| Loses sales when hours are cut | "The shop is open as long as before and nobody is served differently" | `assembly.py`, note on `cuts_hours` |

**Why it matters.** Errors that are spread evenly cancel out over a month. Errors that pile up in the best weeks do not: they bend the record of the very weeks a forecast leans on most. And Jambo has a staff schedule in its product; in this world staffing has no effect on sales at all, so nothing about the schedule can be tested, and a system could "learn" that hours are free to cut.

**What was decided before.** The founders' list of reasons shops struggle includes "weak training, staff who leave" and "messy shop and back room". Both were left out with the reasoning that in the records they "would all look like fewer people buy". I think that reasoning misses the point above: the issue is not the average level, which shops already differ in, but that it gets worse *at the same time as* sales rise.

**What would settle it.** Ask retailers: on your busiest days, what share of people who would have bought leave unserved? How long does a December delivery wait before it is on the shelf? When are your stock records at their worst?

### N-8. Every simulated shop keeps the kind of records that only the best-equipped real shops keep (Group A, P0 for what may be claimed, P1 for the first pilots)

**What the simulator does.** Each shop has an itemised till, a stock figure for every size every night, and complete records of orders, deliveries, bills and price changes, with one clean code per item. What is *in* the records can be wrong in realistic ways (wrong counts, wrong size rung, late entry). The *form* is always perfect.

**What real shops have.** Many small shops track stock on paper, in a spreadsheet, or not at all, and published surveys of small businesses say so (file 01, R-240). Those with a till system have the same shoe under two codes, a "miscellaneous" button, a system changed three years ago with the old history lost, and supplier lists whose names do not match the till's.

**Why it matters.** Two things. First, every result should be stated as holding "for shops that already run an itemised till system", because that is the only kind of shop in the world it came from. Second, the founders' next phase begins with a shop's own files and a founder-run stock audit. The first weeks of any pilot will be spent on exactly the mess the simulator cannot produce.

**What would settle it.** Ask retailers what they actually have: which system, since when, what is tracked by size, and what lives on paper. This is also a sales question, so it is worth asking early.

### N-9. The one shop behind the founders' numbers should be confirmed as a North American shop (Group A, P1)

The record of the owner's answers describes "a bigger shoe shop in the USA with two showrooms". Several details in the same record are unusual for a US shop, and I raise them only as a question:

- The sizes were given as UK sizes and converted.
- The shop is "open on festivals", including Dec 25. Very few US shops open on Christmas Day.
- The words "showrooms" and "festival" are not how US retailers usually speak.
- The shop has about 5,000 styles, far larger than the shops being simulated.

The record itself is careful: it says each answer is one person's estimate, that some answers may be the founder's and not the owner's, and that questions 6 to 14 are still open, as is "a second and a third shop".

**Why it matters.** Returns, payment terms, seasons, sizes, opening days and customer habits differ a great deal between countries. If the one real anchor is from another market, then the US and Canadian world has no real anchor at all, only the founders' judgement. That may still be the best available, and it should be known.

**What would settle it.** The founders know where Shop A is. If it is outside North America, the first two or three retailer conversations should be with US or Canadian independents, using the questions in `04-questions-for-retailers.md`.

**Evidence.** `docs/realism/OWNER-ANSWERS.md`, lines 7, 22, 101, 160 and 319 to 320.

### N-10. Half the customers of the shop that answered have bought there before; in the simulator nobody has (Group C, P1)

**What was noticed.** The owner said "50% repeat customer". The builders wrote: "Our stores know no customer by name, so nothing can be compared yet", and listed "regular customers" as a request for later.

**Why I would look again.** Regulars are not only a loyalty effect. They are a *demand pattern*: the same person replaces the same shoe in the same size every several months, a parent returns each August, a nurse buys the same clog twice a year. That is the most forecastable demand a small shop has, and it is tied to a size. It also changes the cost of an empty shelf, as the builders noted: a let-down regular costs years of sales, a let-down passer-by costs one.

**What would settle it.** Ask retailers: of ten sales, how many are to someone you recognise? Do regulars buy the same model again? How often?

### N-11. Money that is in the bank and is not the shop's (Group A, P2)

No paper or code mentions sales tax, gift cards, store credit, deposits on ordered goods, or the delay before card takings arrive. In a US shop, sales tax of several percent on most sales sits in the account for a month or a quarter and then leaves in one payment. Income tax on profit is mentioned once, in a comment. Refunds here are always money back.

**Why it matters.** Jambo is to advise on cash: whom to pay, whether an offer is affordable. A simulated bank balance that contains only the shop's own money is calmer and more honest than a real one. An owner who looks at a real balance and sees a cushion that is partly the state's is a known way small shops get into trouble. (Trade knowledge.)

**What would settle it.** Ask retailers and one bookkeeper how much of the balance on a typical day is owed to the tax office, and when it leaves.

### N-12. A price paid that matches no price on the tag (Group A, P2)

Every simulated sale is at the published price, with a recorded discount when a campaign is on. No paper mentions staff discounts, a price agreed at the counter, matching a brand's online price, ten percent off a damaged box, or a family-and-friends price. In real till data these appear as sales at odd prices with no reason attached, and a system that reads price as a cause of demand has to cope with them.

**What would settle it.** Ask retailers: of a hundred sales, how many are at a price different from the tag, and why?

---

## Shorter findings

These are real and smaller, or already half-known. One line each on what it is and why it matters.

| ID | Finding | Group | Priority |
| --- | --- | --- | --- |
| S-1 | **Dates in the trade's calendar that nobody asked about:** tax-refund weeks in February and March, school start dates that differ by district by up to a month, paydays, state sales-tax holidays. The simulated back-to-school peak is Aug 18 everywhere. | A | P2 |
| S-2 | **The same shoe is never in two shops.** Style numbers are local to a shop. So a model can never learn from one shop that a model is hot and use it in another, and a brand never has a good or bad year. This matches today's decision that each shop's data serves only that shop. It will matter the day that changes. | B | P3 now |
| S-3 | **Stock that is in the shop and cannot be sold:** pairs on hold for a customer, the display shoe that becomes the faded last pair, mismatched pairs, defectives waiting to go back. Counting pairs overstates what can be sold. | A | P2 |
| S-4 | **Shops sell more than their main goods.** A shop is all shoes or all clothes. Socks, insoles and care products are a small, high-margin share of a real shoe shop's sales and are how a good seller lifts the ticket. The builders considered socks and set them aside. | C | P2 |
| S-5 | **No kinds of shop.** There is no recognisable running shop, comfort shop, children's shop or work-boot shop, each of which has its own season, repeat rate and supplier power. Differences exist and are drawn separately. | A | P1 |
| S-6 | **Carrying stock over to next year is automatic, never a decision.** A real owner chooses: mark the unsold boots down now, or box them up and bring them out next autumn. In the simulator a seasonal style is wanted again on the same date a year later and "a season begins at the full price, whatever was left of the last one" (`docs/world/CORE-STYLES.md`). So the choice Jambo would advise on is made by a rule, and the 480-day runs barely reach the second season where it shows. | B | P2 |
| S-7 | **The run is too short to see a season twice.** The audited runs are 480 days from Jan 5, 2026, so they hold one Christmas and one back-to-school. "Same week last year", the most common comparison an owner makes, cannot be made. Two-year runs were made on older code, so this is a setting and not a limit. | B | P1 |
| S-8 | **Canada is the US with another currency.** Half the shops are Canadian. Holidays and Boxing week differ. Nothing else does: no exchange-rate swing on goods bought from US brands, no GST or HST. | A | P3 |
| S-9 | **Which simulated shops look like Jambo's first customers?** A shop that buys Jambo already has a till system and an owner who wants help. The simulated population includes shops that lose money from the first month and owners who never look at their books. Results should be reported for the shops that resemble adopters as well as for all. | A | P1, costs nothing |
| S-10 | **Late payment is never a choice.** A simulated owner pays every bill on its due day if the money is there. Real owners stretch suppliers on purpose, pay the one who is shipping next, and pay the rep who complains. So there is no existing behaviour to compare a payment suggestion with. | A | P1 |
| S-11 | **The owner's view of profit is exact.** The simulated owner looks at the books every 4 to 13 weeks, or never, and sees the truth. A real owner's books are a month behind and partly wrong. | A | P2 |
| S-12 | **Nothing good ever happens to a shop from outside.** A rival closing, a new employer nearby, a brand going viral in its favour: none exists. Lasting changes in footfall are losses only. | A | P2 |

---

## The reverse list: what the simulated world has that a retailer would likely dispute

The brief asks for things that happen in the simulator and rarely in reality. These are my candidates. Each is a hypothesis; a retailer's "no, that's normal" would remove it.

| What the simulator has | Where | Why a retailer might dispute it |
| --- | --- | --- |
| A third of shops where every size is equally wanted, and a third with two separate peaks | `world/business.py` | No real shop sells as many 6s and 12s as 9s. Two peaks could stand for men and women on one scale, but real scales are separate. |
| Half of shops where the ordinary shopper never takes a different shoe when theirs is missing (58 of the 128, by Agent 1's count) | `world/shopper.py`, noted by the builders | The owner who answered said 3 to 4 in 10 take another. "Never, in half of all shops" looks too many. The builders asked this themselves and it is open. |
| Most shops where a markdown moves the ordinary shopper not at all (it does in 51 of the 128 audited shops, by Agent 1's count) | `world/shopper.py`, `world/product.py` | Every trade source treats markdowns as the standard way to move old stock. |
| About 4 shops in 10 where Friday to Sunday is quieter than midweek | 53 of the 128 audited shops by Agent 1's count; 96 of 320 in the builders' earlier count | True of a business-district shop. Three or four in ten of all independents seems high. The founders looked and chose to keep it. |
| 14 pairs in 100 returned in the middle shop, up to 40 | Builders' count | Return rates that high belong to online selling. For a shop where the customer tried the shoe on, I would expect low single figures. I found no published figure for small shops, so this is my judgement against theirs. |
| Shops with one or two suppliers | Drawn with `many_suppliers` (`world/catalog_habits.py`), 1 to 60 a shop; the lowest tenth of shops in the builders' count has 2 | A shoe shop with one or two suppliers is close to a brand's own store. |
| The same opening hours every day of the year, Sundays included | `world/business.py` | Almost every shop has shorter Sunday hours and longer December hours. |
| A shop that is all clothes or all shoes | `world/business.py` | Most independents mix, at least with accessories. |
| About 4 shops in 10 losing money before the owner is paid | Builders' count, 51 of 128 | A founder said 1 to 2 in 5. The builders know this is above it and call it their largest open gap. |
| 3 owners in 10 who do not see any season coming, December included | `world/season_view.py` | Every retailer knows when their busy season is. How *strong* it will be is the unknown, and the other 7 in 10 simulated owners do have that kind of doubt. |
| An owner who rounds, doubts and forgets by fixed habit for 16 months | `world/habits.py` | Real habits bend with the season and with the last thing that went wrong. |

---

## My twenty predictions, scored

Before opening any code I wrote down what I expected to find wrong (`01b`, section 17). Scoring them is a check on my own bias: where I was wrong, the simulator is better than a sceptic would assume.

| # | I predicted | Result | Verdict |
| --- | --- | --- | --- |
| P-01 | Demand is a smooth formula with noise | Footfall is a product of factors (week, hour, season, weather, shocks) as predicted. But it also has momentum, shoppers who stay away after being let down, and choice among what is on the shelf. | Half right |
| P-02 | Customers are not people | "A visitor comes once and nobody knows them again." | **Right** |
| P-03 | Staff are not people | Staff are a wage bill only. | **Right** |
| P-04 | The owner follows a rule the same way every time | Habits are fixed for the run. A share of orders departs from the rule at random. | Mostly right |
| P-05 | Records equal the shelf, or differ by a random trickle | Wrong on the first half: records and shelf differ a great deal, for stated causes (wrong boxes, wrong rings, typing errors, theft, counts). Right that none is tied to busyness. | Half wrong |
| P-06 | Suppliers deliver what was ordered | They are late, short, out of stock, stop styles, set minimum orders and cut credit. | **Wrong** |
| P-07 | No buying months ahead of the season | It is there, 4 to 8 months ahead, with a closing date. | **Wrong** |
| P-08 | No brand price floors | None. | **Right** |
| P-09 | A missing size is a clean loss or a clean switch | Shoppers can take the next size, come back later, leave a name, or stay away afterward. No order placed for a customer, no seller steering. | Mostly wrong |
| P-10 | Returns put a perfect pair back | One in ten is written off, and exchanges exist. The rest go back at full price. | Half wrong |
| P-11 | Money is simpler than life | No sales tax, card delay or gift cards, as predicted. But owner's pay, the owner's own money, loans and a cushion all exist. | Half right |
| P-12 | Shops are independent of each other | Shops in a region share weather, trends and price mood, and all share their suppliers' bad spells. | **Wrong** |
| P-13 | Receiving is instant | It is. | **Right** |
| P-14 | Time and labour limit nothing | They do not. | **Right** |
| P-15 | Something can see true demand that a shop never could | The truth is kept in separate hidden tables, exports contain only what a shop records, and the builders run leak checks. I did not test the checks. | **Wrong**, as far as I read |
| P-16 | Shops close at a threshold | Owners try a personal list of rescues over months, landlords wait, and one in five chooses to close with a closing sale. | Mostly wrong |
| P-17 | Things reset each year | Stock, debts, lost credit, lost shoppers and wrong records all carry forward. I found no reset. Not tested by a run. | Wrong, as far as I read |
| P-18 | The numbers are engineering judgement | The code says so itself in nearly every file. About 25 numbers come from a founder or the one owner. | **Right** |
| P-19 | Advice is carried out exactly and at once | It is. | **Right** |
| P-20 | Rare shop-changing events are missing or small | Present: a lasting loss of up to 60% of visitors, tariff years, a supplier stopping credit. Missing: losing a brand, losing a key seller, anything good. | Half right |

**Count:** 7 right, 5 wrong, 8 in between. The pattern is clear. I was wrong where the builders had a founder or an owner to ask (suppliers, seasons, shops in trouble). I was right where the subject is a *person* in the shop (customers, staff, the owner's limits) or a *rule from outside the shop's own books* (price floors, taxes, the owner's reaction to advice). That pattern is the best guide to where the remaining unknowns are.

## The answer to the brief's last question

*If an experienced independent footwear retailer saw every part of this world, what would they recognise, dispute, and say was forgotten?* My best estimate, to be tested by asking one:

**Recognise:** broken size runs and the sale lost to one missing size; buying a season months ahead and being wrong; boxes late and short; minimum orders; the supplier who stops shipping when bills are late; stock records that are wrong in most lines at the yearly count; holding the price too long, then cutting in steps; the customer who waits for the sale; the bad months when the owner takes no pay; the last-resort sale; the closing sale.

**Dispute:** shoes without half sizes or widths; shops where every size sells alike; so many returns; markdowns that move nothing in most shops; a quiet weekend in four shops in ten; a shop with one supplier; hours that never change; four shops in ten losing money.

**Say we forgot:** the staff, and that the shop falls apart a little whenever it is busy; the rep, the early-order discount and the early-payment discount; the brand that sets the lowest price or drops the account; that boots sell when it gets cold and not on a date; the regulars; the tax money sitting in the bank; the notebook, the spreadsheet and the shoebox of invoices that stand where the simulator has perfect records; and that no owner does exactly what they are told.
