# R7. The people: owners, staff and whether advice gets followed

Research lane R7, Dec 31, 2026. Every claim id below is a line in `R7-owners-staff-and-adoption.jsonl`, with its source, how it was read and why it may not transfer.

**How strong this is.** No study found measures owners of independent shoe or clothing shops directly. The three `measured` claims are government figures for all US retail, which is mostly chains. The rest comes from chains, other trades, laboratory work, trade press and 33 podcast transcripts of shoe-shop owners. Directions are usually safe. Sizes usually are not. A range marked "our estimate" is my judgement from nearby evidence, not a finding.

## 1. Summary

The findings that should change the simulator most:

1. **A missed request rarely reaches a written record, even where there is a button for it.** 86% of 150 or so powersports dealers logged fewer than one lost sale per 100 invoices (R7-020). Untrained car-parts departments recorded about an eighth to a quarter of what a trainer expected (R7-021). Start a request log at 0% to 25% complete, not 100%.
2. **The owner does hear some of it, and acts on repetition.** One owner's rule is three requests in a week or two (R7-025). Parts software waits for demand in two or three different months (R7-026). The owner's knowledge is a leaky memory, not a count.
3. **Managers accept about half of good pricing advice as given.** 61.0% in Zara's own stores, 46.4% in franchises, and below 70% after the best improvement (R7-001, R7-004). An owner who accepts every markdown, as today, is far from this.
4. **Refusals are not random.** In a clearance season people went deeper than advised more often than shallower (R7-002). The trade says small owners avoid markdowns in season (R7-041). The direction of an edit depends on the time of year.
5. **Letting people edit advice matters more than how much they may edit.** Use of a model's forecast was 68% to 77% with editing and 32% to 47% without (R7-011).
6. **One visible mistake is expensive.** Reliance fell by 0.11 to 0.27 on a scale of 0 to 1 at the next decision, and was still 0.08 to 0.14 lower on average over four (R7-013). How long full recovery takes was not found.
7. **A longer list lowers the value of each item, but the evidence is mixed.** Clinicians were 30% less likely to accept a reminder for each extra one shown (R7-033). In Zara's own stores each extra decision raised overriding by 2.64 points, and in franchises it lowered it by 1.5 (R7-003).
8. **Edits are worth different amounts by product.** Overriding a stocking tool cost 5.77% of profit on average, yet people beat the tool on new products (R7-005). An owner who overrides on a new style is often right.
9. **Owners are short of time, but by how much is disputed.** 54 hours a week for Canadian owners, retail included, and 39 for the smallest US businesses (R7-050, R7-051). Being short of staff adds about 8 hours.
10. **Staff leave often on average and very unevenly.** US retail separations ran at 3.8% a month in 2025 (R7-080). In a UK clothing chain turnover was 56.5% of heads but 24% weighted by hours (R7-085). Some single-door shops lose almost nobody (R7-091).
11. **Someone is missing from a shift often enough to plan for.** 3.4% of full-time retail staff are absent in a week (R7-081). At small hourly businesses 8% of shifts were missed and 18% started late (R7-082).
12. **An average extra staff hour sells little. A peak hour sells a lot.** 10% more hours went with 1.55% more sales over a year (R7-084), while fixing a short-staffed three-hour peak was put at 6.15% of sales (R7-086).
13. **Discounts at the till are real, small and mostly unseen by the owner.** Small firms gave one in 46% of attempts, median 10%, but only about 6% of shoppers ask (R7-110, R7-111).
14. **Owners steer by the bank balance.** This is the trade's own description (R7-070). In a US survey 58% had been hurt by a cash surprise within a year (R7-053).
15. **Ordering bias does not wear off with experience.** Experienced purchasing managers were pulled towards average demand as students were (R7-077). The strength ran from 0.20 to 0.79 (R7-046).
16. **After running out, people order too little.** They read low sales as low demand (R7-009). This is the mistake a request log should fix, so the simulated owner needs to make it.
17. **Discipline fades unless somebody keeps using the result.** Hand-washing compliance under monitoring peaked at month 20 and was back to its first-month level by three years (R7-018).
18. **Advice does not help every owner.** An AI adviser had no average effect on 640 Kenyan businesses: about +15% for strong ones and -8% for weak ones (R7-017).

### Ranges a builder could start from

The second column says how much of each range is evidence.

| Quantity | Basis | Starting range | Claims |
| --- | --- | --- | --- |
| Share of size misses that floor staff hear | Our estimate | Full-service shoes 0.7 to 0.95; self-service clothing 0.1 to 0.4 | R7-028 |
| Share of heard misses that are written down, no habit | Other trades | 0 to 0.10 | R7-020 |
| The same, with a tool and nobody chasing | Other trades | 0.10 to 0.25 | R7-021 |
| The same, in a good shop; in the best | Other trades, stretched | 0.3 to 0.5; 0.5 to 0.8 | R7-020 |
| Busy-hour multiplier on logging | Cause sourced, size ours | 0.3 to 0.7 | R7-022 |
| Logged requests with a usable style and size | Our estimate | 0.4 to 0.8 | R7-027 |
| Double entries | Cause sourced, size ours | 0.02 to 0.15 of rows | R7-023 |
| Remembered requests before the owner acts | One owner and parts software | 2 to 5 within 7 to 30 days | R7-025, R7-026 |
| Approve a markdown exactly as given | Chain managers | 0.35 to 0.70 | R7-001 |
| Drop in reliance after one visible error | Laboratory | 0.05 to 0.30 | R7-013 |
| Recovery | Not found | Test 3 to 20 decisions | R7-013 |
| Attention multiplier per extra item on the list | Clinicians, softened | 0.70 to 1.0 | R7-033 |
| Whole days the owner is away | US poll | 0 to 25 a year, median about 10; 0.2 of owners none | R7-051 |
| Leavers per head a year | All retail, lowered for independents | 0.10 to 0.80, centre 0.35, persistent by shop | R7-080, R7-085, R7-091 |
| Shift missed; shift started late | Small hourly businesses | 0.02 to 0.08; 0.05 to 0.18 | R7-081, R7-082 |
| New seller | Practice, size ours | Starts at 0.4 to 0.8; useful in 2 to 8 weeks; full ability in 3 to 12 months | R7-089, R7-095 |
| Tickets with a negotiated discount | Vienna, lowered | 0.5% to 5%, usually 5% or 10% off | R7-110, R7-111 |
| Weight on average demand when ordering | Laboratory | 0.2 to 0.8 | R7-045, R7-046 |

Two sums that follow, assuming independence. A shop with six staff at the all-retail rate (46% a year) loses 2.8 people a year; at the UK hours-weighted rate (24%) it loses 1.4. With four people due in a day, the chance that at least one shift is missed is 13% at 3.4% a shift and 28% at 8%.

## 2. Findings by question

### 2.1 What the owner knows informally about missed demand

- **Logging is rare where it has been measured.** Of about 150 powersports dealers, 86% logged fewer than one lost sale per 100 invoices, 11% logged 1 to 5 and 3% logged 5 to 15 (R7-020, measured-adjacent, read second-hand, published in 2007). A trainer found new clients recording 1.2% of cost of sales against a guide of 5% to 10% (R7-021, retailer-estimate).
- **The causes are known.** The US car dealers' association names forgetfulness, workload and no shared definition (R7-022, practice). A trainer adds too many steps and the fear of counting one customer twice (R7-023, practice).
- **Where the customer does not speak, nobody knows.** Shoppers who cannot find an item rarely say so (R7-028, retailer-estimate, supermarkets). In a sit-and-fit shoe shop the seller fetches the size, so staff do hear. Hearing is high there and recording is still low.
- **Shoe shops do not seem to talk about it.** In 33 episodes of a shoe-retailer podcast nobody discusses writing down missed sizes (R7-031, anecdote). One consultant's public library of shoe-shop forms has a reorder form and stock logs, but no form for a missed request (R7-038, anecdote). Absence in two places is weak evidence.
- **Where a log exists, monthly review is the advice given** (R7-032, practice, an accounting firm).
- **Special orders are the best informal record.** One two-shop independent ships over 1,000 pairs a year direct from the maker (R7-029, anecdote). Shops ask for a deposit and make the sale final (R7-030, practice). A shop with a special-order book therefore has a partial list of missed sizes, limited to people willing to wait.

*What it changes.* Split each miss into four steps: did staff hear it, did they tell the owner or write it down, is the entry usable, did the owner remember it when ordering. Each loses some. Without software the owner should hear their own customers' misses, some of their staff's, and act on repeats.

### 2.2 How owners buy

- People order between average demand and the best quantity (R7-045, R7-046), and experience does not cure it (R7-077). They also chase the last season. After the 2021 shortages one shop loaded up on running shoes, while another owner cut over 40 brands and kept strictly to a budget (R7-130, anecdote).
- After a stockout, people order less than an automatic system proposes (R7-009, mechanism).
- Owners say buying is always part gut (R7-042) and that no one can hold ten reports in their head (R7-043). One thought a supplier his best on $1 million of sales until he saw he bought $800,000 to get there.
- Buying budgets exist and get broken. A 73-store shoe group calls setting them constant work (R7-131). A consultant blames trade shows and falling in love with product (R7-132).
- Some of the size gap is chosen. One large shoe retailer buys fewer end sizes for shoes it will not refill (R7-133).
- In Canada more is ordered ahead, up to 12 months for one brand (R7-044). US retailers say the same shift is under way as makers hold less stock (R7-134).
- Owners do not see their dead stock. One said "not many" pairs were in the sale room and counted 900 (R7-040, anecdote).

*What it changes.* Give each owner an anchor on average demand, a pull from the last season, and a forecast usually not corrected for days out of stock. Being overstocked should partly be invisible to them.

### 2.3 Following, editing and refusing advice

- **Baseline.** Zara country managers followed markdown advice 61.0% and 46.4% of the time (R7-001). Warehouse workers departed from packing advice on 5.8% of packages (R7-010). High stakes and strong opinions bring more overriding.
- **Direction.** At season end edits went deeper more often than shallower, usually by marking down something the software would leave alone (R7-002). Forecasters' upward adjustments help much less than downward ones, and small ones often hurt (R7-007).
- **Extra work kills advice.** Vending workers ignored product suggestions mainly because they added work (R7-006). Supermarket managers moved orders to quiet days to spread the shelf-filling (R7-008). In hotels the number of price suggestions outran what managers could act on (R7-037).
- **What raises following.** Editing rights (R7-011), having edited before (R7-012), and showing the result against last year's, which added 9.4 to 9.6 points for franchises and most for those who followed least (R7-004). Showing the target figure alone did nothing.
- **Bad advice.** Automated and human advice start about level, and a visible error hurts the automated one more (R7-013, R7-014).
- **Owner-operators.** About 23% of sampled Airbnb properties took up a free pricing tool in two years, fewest among hosts who seldom changed prices (R7-035). Adopters earned 8.6% more a day, though studies disagree on whether hosts' profit rose (R7-036).
- **Being seen to rely on it.** Workers used AI less when someone judging them could see (R7-015). This may apply to staff more than to an owner.
- **Value.** A data dashboard raised eBay sellers' revenue 3.6% (R7-016). Another was put at 4% to 10% in the published paper and 13% to 20% in the draft, only for those who used it, and about one in ten never logged in (R7-126).

*What it changes.* Model four outcomes (as given, edited, skipped, never reached) and let them depend on trust, familiarity with the item, list length, extra work and season. "Never reached" comes from the time budget, not from distrust.

### 2.4 The owner's time

- Canadian owners average 54 hours, in retail too. Those short of staff work 56 against 48, and 73% fill gaps themselves (R7-050).
- US microbusiness owners report 39 hours, and 20% took no holiday (R7-051). That poll includes many businesses with no shop to open.
- 85% of owners in a vendor survey work on holiday (R7-052). Approving by phone is plausible. Counting shelves is not.
- In single-door shops the owner is almost always on the floor (R7-054). Entering orders takes a seller off the floor (R7-055).
- What slips is what is uncomfortable, by one coach's account (R7-056): markdowns, staff problems, difficult suppliers.
- An absent owner hears the wrong things: calls about trifles, silence on serious trouble (R7-057).

*What it changes.* The owner needs a time budget that shrinks on busy days and while short of staff. Unfinished tasks should carry over by comfort as well as by value. A few unplanned absences belong in the world (R7-061, anecdote; the rate is ours).

### 2.5 Books and the view of the numbers

- "We always measure our success in retail … by looking at our bank balance" (R7-070, practice). A former chain owner says most shoe retailers do not engage with ratios, and run personal costs through the business (R7-071).
- In Ireland 51% of small-firm owners did not read their accounts monthly and 34% used them to decide (R7-072, all sectors).
- In the US 62% lacked a real-time view of cash and 16% still used pen and paper with their accountant (R7-053, vendor survey). The median small business holds 27 days of cash (R7-075).
- Simple rules changed habits where an accounting course did not (R7-076, Dominican Republic). This supports a short list with plain reasons.
- One survey found 8% of small businesses did not track stock at all and 14% did it by hand (R7-047, second-hand, 2017).

*What it changes.* Let most owners limit spending by the bank balance, before bills they have forgotten. Let book profit and stock value be wrong in ways the owner does not know about.

### 2.6 Staff

- **Leaving.** 3.8% a month in 2025, down from 5.4% in 2021 (R7-080). New hires are many heads and few hours: 35.3% of people and 5.4% of hours in one UK chain (R7-085). Median time with the employer is 3.2 years (R7-083).
- **What leaving costs.** In one set of small sales teams only a quarter of departures left the shop short, and 10% higher turnover cost about as much as a 0.6% wage rise (R7-090). Some turnover went with better results than none (R7-085). Turnover hurts most where routines are loose (R7-102). A small shop is probably loose, which is my inference.
- **Ability.** Trained sellers sold 46% more an hour, about half of it due to training (R7-088). Peak ability in flooring takes at least a year, by dealers' own estimate (R7-095). A good running shop gives 80 hours of training (R7-089).
- **Hours and sales.** Small average effect (R7-084), large at peak (R7-086), and no staffing mix that wins everywhere (R7-087).
- **Pay.** Commission starts squabbles and discourages jobs that are not selling (R7-092). That includes logging requests, receiving and counting.
- **Rules.** Most US advance-notice laws start well above a small shop's size (R7-093). Unstable chain schedules (R7-094) should not be copied into a five-person shop.

*What it changes.* Draw a turnover level per shop and keep it, so that stable shops exist. Let a leaver cost the busy-hour capacity and knowledge they had. Trimming idle hours should cost close to nothing.

### 2.7 Staff and records errors

- At one chain staff could not find 16% of items customers asked for help with, though the items were in the store. Stores with more staff and manager turnover had more misplaced goods (R7-100, association).
- Awareness and training cut misplaced items by 22% (R7-101). At a second chain over 65% of stock records were wrong.
- A small shop gave up scanning its yearly count and went back to paper (R7-103, anecdote).

*What it changes.* "In stock but not found" is a separate loss from "out of stock". It should be more likely with a new person on the floor. The size in a small stockroom is unknown, so our centre (0.04) is well below the chain's figure.

### 2.8 Discounts at the till

- Trained askers in about 300 Vienna shops got a discount in 40% of 751 attempts: 46% in small firms and 27% in large. The median was 10% and the most 25% (R7-110).
- Only about 6% of real shoppers had asked. Staff checked with a manager in 6 of 751 cases. Discounts were larger when the shop was empty and rarer on sale goods (R7-111).
- They tend to vanish into a lower sales figure (R7-112, practice, jewellers).

*What it changes.* A small share of tickets should show an odd lower price, usually with no reason. Anything that learns how price affects demand will see this noise. No North American rate was found.

### 2.9 Selective logging, gaming and decay

- Fear of invented entries stops at least one shop setting a logging target (R7-024, anecdote). Commission discourages logging (R7-092).
- Monitored hand washing rose, peaked and slid back over three years, and fell below its starting level where monitoring stopped (R7-018).
- **The evidence on decay conflicts.** Response to one hospital alert fell from about 50% to about 35% in 36 weeks (R7-034), but the paper reporting this found no steady decline for its own alerts (R7-033).

*What it changes.* Log completeness should vary with the hour, the person and the weeks since launch. A quiet log must not be read as no demand.

### 2.10 How owners talk about stock software

These are complaints from one-star reviews, so they show what goes wrong and never how often.

| Objection | Example | Claim |
| --- | --- | --- |
| Wrong on seasonal goods | Recent sales carried forward, large over-orders | R7-120 |
| Blind to empty shelves and new styles | Clothing boutique left after two months | R7-121 |
| Contradicts what the owner knows | Warned of overstock on goods that would not stay in stock; back to a spreadsheet after three months | R7-122 |
| Stock figures stop updating; price rises; slow support | Weeks of stale data | R7-123 |

Stated trust is no guide. One vendor survey found 47% do not trust AI with finances and another reported 88% trust (R7-124). Actual use was about 14% of US retail businesses (R7-125).

### 2.11 Things the question list did not ask about

- **Owners do not know easily found facts.** Nearly half of small personal-care businesses did not know a rival's prices, and many changed theirs once told (R7-019). Telling an owner something true may be worth as much as optimising.
- **Many owners are leaving.** 51% of US owners of firms with staff are 55 or over (R7-059). In Canada 63% plan to go within ten years, and 17% of retailers expect simply to close (R7-060). Good advice for a shop with 18 months left differs.
- **History gets lost.** Breaches, ransomware and system changes erase months (R7-074). Some shops had no point-of-sale system until recently (R7-073).
- **Delegation splits shops.** One owner of 15 shops counted six calls in a week as a holiday (R7-058).
- **An adviser can learn to exaggerate.** If owners only partly follow, a system rewarded for the result has a reason to overstate (R7-037). Score advice on honesty as well as on outcome.
- **More sales is not the owner's goal.** A tool that raises sales and adds work can be refused for good reason (R7-036).
- **The rival is a chatbot.** One established shoe retailer built his buying budget with one for spring 2027 (R7-043).

## 3. What contradicts what

| Question | One side | Other side | How to use it |
| --- | --- | --- | --- |
| Owner hours | 54 a week (R7-050) | 39 a week (R7-051) | Different populations. A shop with opening hours sits nearer 54. Keep it wide |
| Direction of markdown edits | Deeper (R7-002) | Owners avoid markdowns (R7-041) | Season end against in season; managers against owners spending their own money. Draw both |
| Longer lists | Each item gets less (R7-033; own stores in R7-003) | Franchise managers overrode less (R7-003) | Do not fix the sign. Keep the time limit certain |
| Decay | Fades (R7-018, R7-034) | No steady decline (R7-033) | Include shops with no decay |
| Overrides | Cost 5.77% (R7-005) | People better on new products (R7-005); three of four firms' adjustments helped (R7-007) | Depends on item and direction |
| Turnover | More misplaced stock, lower margin (R7-100, R7-102) | Some turnover better than none; cheap in one chain (R7-085, R7-090) | No large automatic penalty |
| Staff hours | 10% more hours, 1.55% more sales (R7-084) | Peak fix worth 6.15% (R7-086) | Both hold if the effect sits in busy hours |
| Dashboard value | 4% to 10% published | 13% to 20% in the draft (R7-126) | Prefer the lower |

**Statements in the audits and briefs that the evidence does not support as written:**

- *"A small shop replaces about half its floor staff every year"* (Agent 2, R-041). The 45% is right for all US retail jobs. It is not a small-shop figure, and by hours the UK chain's turnover was less than half its headcount rate. No independent-shop rate was found.
- *"My staff tell me the same afternoon"* (Agent 3, about missed requests). It can happen. The only recording rates found, all from other trades, point to most misses never being passed on in writing. Verbal reporting was not measured anywhere.
- *"Only about 57% take holidays"* (Agent 2, R-022). Two other surveys put owners who take none at 20% and 12% (R7-051, R7-052).
- *"Most shops do not do open-to-buy"* (Agent 2, R-024, marked there as an inference). Still an inference. No count was found.
- *December is when shops stop counting and logging* (Agent 3). Reasonable, and workload is a named cause (R7-022), but nothing measures it in shops. One study found amount of work had no separate effect on accepting reminders (R7-033).
- *The owner accepts every markdown the policy proposes* (a simulator setting marked interim). Contradicted by every adherence study found.

## 4. What was not found

| Open question | Smallest real observation that would settle it |
| --- | --- |
| What share of misses do staff hear, tell the owner about, and write down in a shoe shop? | One person on the floor of two shops for two Saturdays and two weekdays, tallying misses against what the owner says that evening |
| How often do owners, not chain managers, approve, edit, skip or not reach advice? | The decision log of the first three to five shops over eight weeks |
| How fast does trust return after a bad call? | The same log: use in the ten decisions after an error the owner noticed |
| How many independents keep a request list or a buying budget? | Ten owner interviews, asking to see the list or the budget |
| How long until a new shoe seller is good? | Sales per hour by seller for one shop with seller codes and two or more hires |
| How often is a till price below the tag, and is a reason recorded? | Three months of ticket lines from three shops |
| Which tasks slip in peak weeks, and for how long? | A two-week owner diary in August or December and one in February |
| Does request logging fade? | Entries per week for six months after launch, against a one-day tally each month |
| How late are a small shop's books and order entries? | Entry dates against document dates for one month of bills and orders |
| Turnover and absence in independents | Start and end dates and missed shifts for staff in ten shops |

Two gaps are about the method. Several key papers (R7-020, R7-086, R7-035) were read second-hand because the sites refused the download. No source separates Canadian independents' staff behaviour from US figures.

## 5. Search log

All searches ran on Dec 31, 2026: 91 queries, all in general terms. The search tool returns written summaries, so anything known only from them is marked `secondary`.

| Theme and typical terms | What it gave | Dead ends |
| --- | --- | --- |
| Overriding automated orders and prices ("store managers override order advice", "managers' adherence to price recommendations") | R7-001 to R7-010 | No override rate for independent shops |
| Algorithm aversion and trust after error | R7-011 to R7-015 | No study of recovery beyond four trials |
| Owner-operators and advice ("smart pricing adoption hosts", "hotel price recommendations accepted") | R7-035 to R7-037 | A hotel vendor's claim that over half of advice is overridden has no data behind it; not used. The hotel paper would not download |
| Small-business data tools and AI advisers | R7-016, R7-017, R7-125, R7-126 | One 2026 retail survey page refused access |
| Lost-sale logging ("want book", "want slips", "lost sales log", "request book") in shoes, books, toys, hardware, parts | R7-020 to R7-032, R7-038 | Seven phrasings for shoe and clothing shops found no measured rate. Books had only cards for noting titles |
| Buying habits, open-to-buy, overbuying at shows | R7-040 to R7-047, R7-130 to R7-134 | Share of independents using a buying budget: three searches, nothing |
| Newsvendor (single-season ordering) experiments | R7-045, R7-046, R7-077 | |
| Owner hours, holidays, age, succession | R7-050 to R7-061 | The US Census interface needed a key; no retail split |
| Bookkeeping, cash, late bills | R7-053, R7-070 to R7-076 | No US retail figure on how late books are |
| Turnover, absence, training, schedules | R7-080 to R7-095 | No learning curve for shoe sellers. Job-review sites refused access |
| Staff and record errors | R7-100 to R7-103 | Nothing on small shops |
| Haggling and till discounts ("ask for a discount", "price override reason") | R7-110 to R7-112 | No North American rate |
| Decay and gaming ("discipline declines after launch", "ups not logged") | R7-018, R7-033, R7-034 | No measured decay for shop logs. A furniture-trade page on salespeople under-logging visitors refused access |
| Owners on stock software (app-store reviews) | R7-120 to R7-124 | Reddit is closed to the search tool |

Sites that refused automated reading and were not retried include INFORMS, NBER, SBA, SCORE, Powersports Business, RetailWire, Glassdoor, Capterra, Toast and NPR. The podcast is sponsored by the US shoe-retailer association and picks willing, engaged owners, so its picture is probably rosier than the average shop.
