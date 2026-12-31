# Register part 07: money

Prefix in this part: **FIN** (the bank account, rent, wages and other running costs, what the owner takes out, and what an owner does when the money runs short).

How to read an entry is in `00-README.md`. File paths are under `ml/src/jambo_ml/simulate/`. Supplier bills, credit from suppliers and suppliers losing patience are in part 06 (SUP). How tonight's free money is shared out between orders is OWN-014.

"In the 128 shops" means the 128 audited shops, built and read, not run (`checks/dump_owner.py`, `checks/sum9.py`). "In nine shops run" means the nine shops taken through all 480 days for this audit (`checks/run_few.py`, `checks/sum10.py`); see part 06 for which.

---

## The short version

Each shop has **one bank balance**. Money comes in the evening a sale is entered and goes out when a bill is paid. Every evening, in this order, the owner:

1. books the day's sales and refunds;
2. checks supplier bills and takes any credits (SUP-026 to SUP-028);
3. receives the day's new bills: rent, wages, card fees, freight, loan repayments;
4. pays what is due, rent and wages first, suppliers after, each bill in full or not at all;
5. on set evenings, looks at how the shop is doing and may start a rescue;
6. takes their own pay, if anything is left;
7. is closed down if the landlord or the staff have been unpaid too long;
8. only then decides what to order, with what is left.

Three things about this part matter most to a reader:

- **Staff exist only as a wage bill.** There are no people, no rota, no hours of the day, and cutting hours costs the shop nothing in sales (FIN-008). Jambo's Schedule page has nothing to learn from this world.
- **The founders' own numbers were used for rent, wages and owner's pay**, more directly than anywhere else in the simulator (FIN-005, FIN-007, FIN-017).
- **Many ordinary costs do not exist**: sales tax, income tax, insurance, utilities, fittings, an accountant (FIN-033).

The builders' own count for the 128 shops, not re-run for this audit: **26 of the 128 shops close for good within the 480 days**, 17 of the 97 existing shops and 9 of the 31 new openings (`ml/docs/realism/HANDOFF.md`). Of the nine shops run for this audit, one closed, on day 96.

---

## The bank account

### FIN-001 · All takings are in the bank the same evening, and there is no sales tax

- **Assumes:** A sale is money in the bank on the evening it is entered at the till. A refund is money out on the day it is given.
- **How it works:** One balance per shop. A sale adds exactly what the customer paid. A refund subtracts what is refunded, even if that takes the balance below zero. There is no distinction between cash, card and other ways of paying, and nothing waits to be settled. A sale that staff enter late (part 08) reaches the bank on the evening it is entered.
- **Numbers:** None. In nine shops run the balance went below zero on two evenings, both in the shop that closed.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural.
- **Where:** `world/finance.py` · `Ledger.post`; `assembly_back_office.py` · `evening`, `_post`.
- **Example:** The shop takes $1,840 on Saturday. On Saturday evening the bank is $1,840 higher.
- **May be unrealistic:** Card money arrives one to three days later, net of fees. Cash is counted, banked and sometimes short. In most of the US and Canada the customer also pays sales tax, which sits in the shop's bank until it is remitted and is a classic cash trap. None of this exists.
- **Cannot represent:** Card settlement delay, cash handling and till shortages, sales tax collected and remitted, gift cards and store credit, deposits and layaway, an overdraft with fees.
- **If wrong, affects:** Any cash forecast. The simulator's bank balance is a little too high and too smooth.
- **Validate:** Medium.
- **Ask:** "How long after a sale is the money actually in your account? How much of what is in the bank at any time is sales tax you owe?"
- **Status:** Active.

### FIN-002 · What is in the bank on day one is the owner's "cushion", plus the money for any missing stock

- **Assumes:** A shop that already exists starts with some weeks of its outgoings in the bank, more because it is just after Christmas, plus whatever it would cost to bring thin shelves up to 20 weeks of stock. A new opening has only the cushion.
- **How it works:** Each owner draws a cushion in weeks. Opening cash is that many weeks of what the owner *plans* to spend in a week (goods at cost, rent, wages, loan). Because every run starts on 5 January, an existing shop gets 1.7 times that. If the opening stock is worth less than 20 weeks of planned sales at cost, the difference is added in cash. A new opening, and an owner who takes money "as it comes" (FIN-017), get the cushion only. The opening stock itself is fully paid for: no shop starts with supplier bills owing.
- **Numbers:** Cushion: 1 to 16 weeks, with half as likely as double (middle of the 128 owners 3.8). After-Christmas factor: 1.7. Shelf target: 20 weeks. In the 128 shops, opening cash runs from $3,400 to $829,000 (middle $75,000). Measured in months of that shop's rent and wages: from 1 to over 100 (middle 8).
- **Variation:** By owner and by the shop's size.
- **Over time:** A starting value only.
- **Basis:** Founder: estimate for the cushion (Ishnoor, 29 December 2026: a typical shop could pay everything for 3 to 6 weeks, a tight one 1 to 3, a comfortable one 8 to 12 or more; 6 to 10 after the holidays). The 1.7 and the 20 weeks are engineering judgement.
- **Where:** `world/owner_pay.py` · `CUSHION_WEEKS`, `FULLER`, `SHELF_WEEKS`, `opening_cents`, `shelves_short_cents`; `assembly.py` · `world_store` (near line 2005).
- **Example:** An existing shop plans to spend $6,000 a week and its owner's cushion is 4 weeks: 4 × 1.7 × $6,000 = $40,800 on day one, plus a top-up if the shelves are thin.
- **May be unrealistic:** Every shop starts debt-free to its suppliers on 5 January, when a real shop is carrying the bills for its Christmas stock. Three older settings are still drawn and shown in the shop's settings but no longer affect the bank: "months in the bank" (FIN-014), the owner's "start weeks" and a floor for the opening cash. They now set only the pack size suppliers allow (SUP-005). Anyone reading a shop's settings could be misled by them.
- **Cannot represent:** Opening payables, an opening overdraft, money tied up in a lease deposit or fittings.
- **If wrong, affects:** How soon cash becomes the reason against a buy, and how many shops fail in the first months.
- **Validate:** Medium.
- **Ask:** "In early January, how many weeks of bills could you pay from the bank? How much do you still owe suppliers for Christmas stock at that point?"
- **Status:** Active.

### FIN-003 · The bank can go below zero only through refunds, and nothing happens when it does

- **Assumes:** A shop cannot pay a bill it does not have the money for. Only a refund can overdraw it.
- **How it works:** A bill is paid only if the balance covers it in full. A refund is always paid. There is no overdraft limit, fee or interest.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural.
- **Where:** `assembly_back_office.py` · `_pay_bills`, `evening`.
- **Example:** With $40 in the bank, a customer brings back a $90 shoe. The bank shows minus $50 that evening and no bill is paid until sales cover it.
- **May be unrealistic:** Harmless in itself. What it hides is the real overdraft, which small shops use routinely and pay for.
- **Cannot represent:** An arranged overdraft, bounced payments, bank charges.
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** None.
- **Status:** Active.

---

## What the shop owes whatever it sells

### FIN-004 · Rent is 5% to 12% of what a shop of its size usually sells, and one owner in ten owns the building

- **Assumes:** An existing shop signed a lease that fits its sales. A new opening signed for the sales its owner *hoped* for.
- **How it works:** The simulator works out what a "usual" shop with this footfall, conversion, prices and return rate would take in a week: 62% of everything customers ask for at full price (the builders' figure for how much a typical shop of this world actually sells). The rent share is drawn from a bell curve centred between 5% and 12%, with one draw in twenty outside. Monthly rent is that share of a month's usual sales, in whole tens of dollars. For a new opening, "usual sales" is replaced by the owner's hope: everything asked for, times the owner's guess of footfall (CAT-006). The rent is fixed before the shop trades and never looks at what it really sells.
- **Numbers:** Share: 5% to 12% for 95 of 100 shops (centre about 7.7%). No rent: 10% of shops (10 of the 128). In the 128 shops, monthly rent runs from $380 to $68,000 (middle $2,655). In nine shops run, rent as a share of actual net sales was 6% to 10% in six shops and 36% in the one that closed.
- **Variation:** By shop.
- **Over time:** Rises once a year in most shops (FIN-005). A landlord may lower it for a shop in trouble (FIN-030).
- **Basis:** Founder: estimate ("rent takes 5 to 12 of 100 dollars sold", Ishnoor, 29 December 2026, for both founders). The 62%, the bell curve and the share of owners with no rent are engineering judgement.
- **Where:** `world/costs_of_sales.py` · `RENT`, `SELLS`, `NO_RENT`, `usual_week_cents`, `a_share`, `costs_of_sales`.
- **Example:** A shop expected to take $8,000 a week draws 8%: 8% × $8,000 × 52 ÷ 12 = $2,770 a month.
- **May be unrealistic:** Rent here scales smoothly with sales. Real rent is set by square footage and street, so two shops with the same sales can pay very different rents, and a shop's rent tells you about its location more than its takings. The builders' own paper warns that rent "still says something about how busy a shop is" and should be kept out of what a model sees.
- **Cannot represent:** Rent per square foot, percentage rent on sales above a threshold, common-area charges and property tax passed on by the landlord, a rent-free period for a new tenant.
- **If wrong, affects:** Which shops struggle, and the realism of any "can I afford this" reasoning.
- **Validate:** High.
- **Ask:** "What is your rent as a share of sales? What else does the landlord charge on top?"
- **Status:** Active.

### FIN-005 · Rent is due on a fixed day each month, and in four shops in five it goes up once a year

- **Assumes:** Most rents fall due on the first. Most leases have a yearly increase.
- **How it works:** Each shop draws its rent day and the month its lease renews. On the first day of that month each year, the rent rises by the shop's own percentage.
- **Numbers:** Rent day: the 1st for 70% of shops (88 of the 128), otherwise a day from the 2nd to the 28th. No yearly rise: 20% of shops (23 of the 128). Others: 1% to 10% a year (middle 5.6%).
- **Variation:** By shop.
- **Over time:** One step a year.
- **Basis:** Engineering judgement. Both founders asked for "other costs" as a group (28 December 2026); the numbers are the builders'.
- **Where:** `world/fixed_costs.py` · `FIRST_OF_MONTH`, `bills`; `world/other_costs.py` · `NO_RISE`, `RISE_BPS`, `rent_now`.
- **Example:** A $2,655 rent with a 5.6% rise in June becomes about $2,800 from June.
- **May be unrealistic:** A 10% yearly rise is steep for a lease in force. Real rises are usually 2% to 4%, or tied to an index.
- **Cannot represent:** A lease ending, a renegotiation at renewal, a move to cheaper premises.
- **If wrong, affects:** Little within 16 months.
- **Validate:** Low.
- **Ask:** "Does your rent go up each year? By how much?"
- **Status:** Active.

### FIN-006 · Wages are 15% to 25% of usual sales, and one shop in ten is family-run with no wages

- **Assumes:** Staff cost is a share of what the shop usually sells. In a family shop nobody draws a wage.
- **How it works:** As for rent (FIN-004), a share is drawn and applied to the usual week's sales, for existing shops and new openings alike ("staff is hired as one goes"). Wages are paid every 7 or 14 days. Each payday varies by up to 10% either way, standing for hours that are never quite the same.
- **Numbers:** Share: 15% to 25% for 95 of 100 shops (centre about 19%). No wages: 10% of shops (10 of the 128). Paid weekly in 68 shops, fortnightly in 60. In the 128 shops a month's wages run from $1,400 to $52,000 (middle $6,600). In nine shops run, wages were 14% to 27% of actual net sales in six shops and 57% in the one that closed.
- **Variation:** By shop.
- **Over time:** Changes only when the owner cuts or restores hours (FIN-008).
- **Basis:** Founder: estimate ("staff 15 to 25 of 100 dollars sold", same answer as FIN-004).
- **Where:** `world/costs_of_sales.py` · `STAFF`, `NO_STAFF`; `world/fixed_costs.py` · `PAY_EVERY`, `HOURS_SWING`, `bills`.
- **Example:** A shop expected to take $8,000 a week draws 19%: about $1,520 a week in wages.
- **May be unrealistic:** The owner's own labour is free and unlimited: a family-run shop is exactly as productive as a staffed one. Wages do not rise in December or with a busy week (the 10% swing is random, not tied to footfall).
- **Cannot represent:** Payroll taxes and benefits on top of wages, minimum-wage rises, seasonal staff, overtime, commission.
- **If wrong, affects:** Shop viability, and everything in FIN-007.
- **Validate:** High.
- **Ask:** "What do you spend on staff as a share of sales, including taxes on wages? How much does it move between a quiet month and December?"
- **Status:** Active.

### FIN-007 · Staff are a bill and nothing else: there are no employees in the simulator

- **Assumes:** Nothing about who works in the shop, when, or how well.
- **How it works:** The only trace of staff is the wage bill of FIN-006 and the hours percentage of FIN-008. A search of every file finds no employee, rota, shift (in the staffing sense), overtime, sickness, hiring, quitting, training, commission or skill. Opening hours, footfall, the share of visitors who buy, try-ons, theft, receiving mistakes and till mistakes do not depend on how many staff there are or how many hours are paid.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural (verified by search on commit `b289c9c`).
- **Where:** Searches over `ml/src/jambo_ml/simulate/`: "employee", "roster", "overtime", "sick", "quit", "turnover", "bonus", "commission" find nothing; "hire" appears twice in comments.
- **Example:** A shop that halves its paid hours sells exactly as much as before.
- **May be unrealistic:** This is the whole of category C of the audit brief ("employees"), and it is absent. In a real shoe shop the person on the floor decides whether a browser becomes a buyer, whether the back room is searched for the size, whether a second pair is suggested. Understaffed Saturdays lose sales; a good seller is worth several points of conversion.
- **Cannot represent:** Any link between staffing and sales, service quality, shrinkage or record accuracy; scheduling; the cost of a bad hire or a resignation.
- **If wrong, affects:** **Jambo's Schedule page and any staffing recommendation.** Nothing in this world can train or test them. It also removes a real cause of day-to-day variation in sales that a forecaster would meet in life.
- **Validate:** High.
- **Ask:** "How much do your sales on a given day depend on who is working and how many of you there are?"
- **Status:** Absent.

### FIN-008 · Seven owners in ten cut staff hours after a losing period, at no cost in sales

- **Assumes:** Every one to three months most owners compare what the shop earned with what it owed. After a loss they cut hours by a step; when the shop could afford them again they give a step back. Three in ten never look.
- **How it works:** "Earned" is sales less refunds less the cost of the goods sold. "Owed" is rent, wages and the other running bills (not goods). If earned is below owed since the last look, paid hours drop by the owner's step, down to the owner's floor. If the surplus would pay for one more step of hours, a step is restored. The wage bill is the usual wage times the hours percentage. Nothing else changes (FIN-007).
- **Numbers:** Never looks: 30% (36 of the 128 owners). Others look every 28 to 91 days (middle 61). Step: 5% to 30% of usual hours (middle 19%). Floor: 30% to 90% of usual hours (middle 63%).
- **Variation:** By owner.
- **Over time:** Hours move in steps at each look.
- **Basis:** Engineering judgement. The builders' paper records that the founders were asked and that whether to switch it on was "the founders' decision"; it is on in the audited set.
- **Where:** `world/cuts_hours.py` · `cuts_hours`, `hours_from_now_on`, `with_hours`; `assembly_back_office.py` · `_look_at_the_books`, `_costs_now`.
- **Example:** After a losing quarter an owner with a 19% step pays 81% of the usual wages from the next payday.
- **May be unrealistic:** Because fewer hours cost nothing in sales, cutting hours is a pure gain here, and the only puzzle is why three owners in ten never do it. In life an owner cuts hours, serves worse, and often sells less.
- **Cannot represent:** The trade-off between labour cost and sales, which is the whole content of a staffing decision.
- **If wrong, affects:** The survival of weak shops (too easy), and any labour advice.
- **Validate:** High, with FIN-007.
- **Ask:** "When you have cut staff hours, what happened to sales?"
- **Status:** Active in some shops (92 of 128).

### FIN-009 · Card fees take 1% to 3.5% of every sale, and are not given back on a refund

- **Assumes:** Every sale carries a card fee, the few cash sales included.
- **How it works:** On the first of each month "the bank" bills the shop its fee rate times all sales entered since the last bill. Refunds do not reduce it.
- **Numbers:** 1% to 3.5%, every value equally likely (middle of the 128 shops 2.2%). In nine shops run the fee came to 1.2% to 4.0% of *net* sales; the 4.0% was a shop that refunded 42% of what it sold.
- **Variation:** By shop.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/other_costs.py` · `CARD_FEE_BPS`, `other_bills`.
- **Example:** $40,000 of sales in March at 2.2% is an $880 bill on 1 April.
- **May be unrealistic:** Processors return most of the percentage fee on a refund in some arrangements and none in others; the rule here is the harsher one. Fees are normally netted off each day's settlement, not billed monthly.
- **Cannot represent:** Cash sales with no fee, different rates by card type, monthly terminal fees, chargebacks.
- **If wrong, affects:** Margins by a point or two.
- **Validate:** Low.
- **Ask:** "What do card fees cost you as a share of sales? Do you get them back on a return?"
- **Status:** Active.

### FIN-010 · Seven shops in ten pay freight, 1% to 8% of the cost of everything they receive

- **Assumes:** Freight is one percentage for the shop, the same for every supplier and every size of order.
- **How it works:** On the first of each month "the carrier" bills the shop its freight rate times the cost of all goods received since the last bill.
- **Numbers:** No freight: 30% of shops (40 of the 128). Others: 1% to 8% (middle 4.4%).
- **Variation:** By shop. Not by supplier or order.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/other_costs.py` · `NO_FREIGHT`, `FREIGHT_BPS`, `other_bills`.
- **Example:** $30,000 of goods received in a month at 4.4% is a $1,320 freight bill.
- **May be unrealistic:** Freight is really per shipment: costly on a two-pair fill-in, free above a brand's threshold. That is what makes small frequent orders expensive, and it is the natural partner of the minimum order (SUP-008). As a flat percentage it gives no reason to batch orders.
- **Cannot represent:** Per-shipment charges, free-freight thresholds, freight that differs by brand, return shipping.
- **If wrong, affects:** The cost side of "order little and often" against "order in bulk".
- **Validate:** Medium.
- **Ask:** "How is freight charged by your main brands? Is there an order size above which it is free?"
- **Status:** Active in some shops (88 of 128).

### FIN-011 · Four shops in ten start the run with a loan to repay

- **Assumes:** Some shops are paying off an old loan in fixed monthly instalments.
- **How it works:** Each shop draws whether it has a loan, the monthly instalment as a share of the margin its owner *expects*, the day of the month, and how many instalments remain. No interest is modelled separately: the instalment is the whole cost.
- **Numbers:** Has a loan: 40% (57 of the 128 shops). Instalment: 3% to 20% of the expected monthly margin, in whole tens of dollars; in the 128 shops from $250 to $61,660 a month (middle $3,220). Instalments left: 6 to 60 (middle 33). In nine shops run, the old loan cost between 2% and 26% of actual net sales in the six shops that had one.
- **Variation:** By shop.
- **Over time:** Ends when the instalments run out.
- **Basis:** Engineering judgement.
- **Where:** `world/other_costs.py` · `HAS_LOAN`, `LOAN_SHARE`, `LOAN_PAYMENTS`, `other_costs`, `other_bills`.
- **Example:** An owner expecting to keep $20,000 a month after goods draws 12%: $2,400 a month for 33 more months.
- **May be unrealistic:** The instalment is sized on the owner's *hoped* margin, which for an over-optimistic owner is far above the real one. In one of the nine shops run the old loan took a quarter of net sales, more than its wages. What the loan was for is not modelled, and it buys nothing.
- **Cannot represent:** A loan secured on stock or on the owner's home, refinancing, a payment holiday, a covenant.
- **If wrong, affects:** Which shops are short of cash, and so how often "no money" is the reason against a recommendation.
- **Validate:** Medium.
- **Ask:** "Does the shop carry a loan? What do the repayments come to as a share of sales?"
- **Status:** Active in some shops (57 of 128).

---

## Paying, and failing to pay

### FIN-012 · Rent, wages, the bank and the carrier are paid before any supplier, and every bill is paid in full or not at all

- **Assumes:** An owner pays the bills that cannot wait first, then suppliers oldest first. Nobody pays early or in part.
- **How it works:** Each evening the unpaid bills are gone through in order: rent, wages, loan instalments, card fees and freight first, then suppliers in order of age. A bill is paid if its due day has come and the bank covers the whole of it. One that cannot be paid waits, and a smaller one behind it may still be paid. The undisputed part of a supplier bill is what counts (SUP-027).
- **Numbers:** In nine shops run: 99.4% of supplier bills were paid on their day (SUP-030); rent, wages or another first bill was paid after its day 10 times, in three shops.
- **Variation:** None between owners.
- **Over time:** No.
- **Basis:** Placeholder. The code marks the payment rule INTERIM.
- **Where:** `assembly_back_office.py` · `_pay_bills`, `_comes_first`, `_owe_rent_and_wages`; the rule text is written into every shop's settings as `payment_rule`.
- **Example:** With $3,000 in the bank, a $2,655 rent and two supplier bills of $900 and $300 are due. The rent is paid, the $900 bill waits, the $300 bill is paid.
- **May be unrealistic:** Every owner has the same discipline. Real owners juggle: part-pay the loudest supplier, pay the brand they need stock from next, let the landlord wait a week. The supplier a shop most needs is not favoured.
- **Cannot represent:** Part payments, paying a key supplier ahead of older bills, paying early for a discount, post-dated cheques.
- **If wrong, affects:** The pattern of late payment in the data, which here is almost empty.
- **Validate:** Medium.
- **Ask:** "When money is tight, who gets paid first and who waits? Do you ever pay part of a bill?"
- **Status:** Active.

### FIN-013 · The owner keeps money back from buying for the next rent and payday

- **Assumes:** Before ordering, an owner sets aside a personal share of the next rent and the next wages, on top of everything already owed.
- **How it works:** Tonight's money for stock is the bank balance plus any credit the owner counts on (SUP-029), less every bill owed, less money already committed to orders on their way, less the set-aside, less the owner's personal buffer (OWN-014).
- **Numbers:** Set-aside: 0% to 100% of one rent plus one payday, every value equally likely (middle of the 128 owners 50%).
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/fixed_costs.py` · `SET_ASIDE`, `FixedCosts.set_aside_cents`; `assembly_back_office.py` · `_ask_the_world`.
- **Example:** Rent $2,655, payday $1,500, set-aside 50%: about $2,080 is not available for orders.
- **May be unrealistic:** Reasonable in kind.
- **Cannot represent:** Saving up over months for a big seasonal bill.
- **If wrong, affects:** Little by itself.
- **Validate:** Low.
- **Ask:** "Before you place an order, what do you make sure is left in the bank?"
- **Status:** Active.

### FIN-014 · Half of owners can cover a missed rent or payday from their own pocket, for a while

- **Assumes:** When the shop cannot pay a rent, wages, loan or freight bill on its day, the owner pays it personally if they still have enough of their own money. Half of owners have none.
- **How it works:** Each owner draws a personal reserve as a number of months of rent and wages. A first-rank bill that the bank cannot cover on its due day is paid from the reserve if the reserve covers all of it. In the shop's books it appears as a credit, not as cash. The reserve is never topped up and is never used for stock or suppliers. A separate older setting, "months in the bank", is still drawn and shown but no longer has any effect (FIN-002).
- **Numbers:** No own money: 50% of owners (73 of the 128). Others: 1 to 12 months of rent and wages (middle 5.9).
- **Variation:** By owner.
- **Over time:** Only goes down.
- **Basis:** Engineering judgement.
- **Where:** `world/fixed_costs.py` · `NO_OWN_MONEY`, `OWN_MONEY_MONTHS`, `own_money_cents`, `out_of_pocket`; `assembly_back_office.py` · `_pay_bills`.
- **Example:** The bank holds $900 on rent day and the rent is $2,655. An owner with a reserve pays the whole $2,655 personally; the $900 stays in the shop.
- **May be unrealistic:** The reserve works only on the exact due day and only for a whole bill. Money never goes the other way except as pay (FIN-017): an owner cannot lend the shop money for stock before a good season.
- **Cannot represent:** An owner's loan to the business for stock, a partner or investor, family money, remortgaging.
- **If wrong, affects:** How long failing shops last.
- **Validate:** Low.
- **Ask:** "Have you put your own money into the shop in the last two years? For what?"
- **Status:** Active in some shops (55 of 128).

### FIN-015 · A shop whose rent or wages stay unpaid for one to three months closes for good

- **Assumes:** A landlord and staff wait a set time for their money. Then the shop is finished.
- **How it works:** Each evening after payments, the oldest unpaid first-rank bill (rent, wages, bank, carrier) is checked. If it is older than the shop's "patience", the shop closes that night. The run of that shop simply stops: no more days, no closing-down sale, no selling of the stock, no settling of debts. Supplier bills, however old, never close a shop.
- **Numbers:** Patience: 30 to 90 days, every value equally likely (middle 64). The builders' count for the 128 shops, not re-run here: 26 close within 480 days, 17 of 97 existing shops and 9 of 31 new openings. Of nine shops run for this audit one closed, on day 96, having taken about $610 a week net of refunds against about $520 a week of rent and wages alone.
- **Variation:** By shop.
- **Over time:** A one-way event.
- **Basis:** Engineering judgement for the patience. For how many shops should close, a founder's estimate exists (11 to 14 of 100 existing shops, 16 to 27 or more of 100 new openings, `ml/docs/world/COSTS-OF-SALES.md`); the builders have asked the founders whether 17 of 97 is too many.
- **Where:** `world/fixed_costs.py` · `PATIENCE_DAYS`, `closes_down`; `assembly_back_office.py` · `_closes_for_good`; `core/store_run.py` (the run ends).
- **Example:** Wages due on 3 March are still unpaid on 6 May, 64 days later. The shop's records end that evening.
- **May be unrealistic:** Shops rarely die on a fixed day set by a creditor's patience. They run down: stock thins, the owner works unpaid, a closing sale converts stock to cash, and the end is the owner's decision more often than the landlord's. Only one owner in five here can decide to close (FIN-031). A model sees a shop's data stop dead with full shelves.
- **Cannot represent:** A wind-down, a sale of the business, insolvency proceedings, a landlord locking the doors and seizing stock, reopening.
- **If wrong, affects:** What the last months of a failing shop look like in the data, which is exactly when a manager's advice would matter most.
- **Validate:** High.
- **Ask:** "Of shops you have known that closed, how did the last six months go? Who decided, and what happened to the stock?"
- **Status:** Active.

---

## What the owner takes out

### FIN-016 · Owners come in three kinds: steady pay, everything back into stock, and "as it comes"

- **Assumes:** Six owners in ten pay themselves a steady monthly sum, two in ten plough the surplus into stock, and two in ten take money whenever they feel like it.
- **How it works:** The kind decides three things: when pay is taken (FIN-017), what happens to a surplus (FIN-018) and how careful the owner is about bills still to come. The "as it comes" owner looks only at bills already overdue; the other two take off everything owed, everything on order and the cost of filling the shelves before calling anything spare.
- **Numbers:** Steady 60%, into stock 20%, as it comes 20%. In the 128 shops: 78, 21 and 29.
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Founder: estimate for the three kinds and their behaviour (Ishnoor, 29 December 2026: most take a modest steady pay and take home what is over once or twice a year; some put it into stock; some take money whenever they need it "and forget next month's supplier bill. That breaks weak shops"). The 60/20/20 split is engineering judgement.
- **Where:** `world/owner_pay.py` · `KINDS`, `owner_pay`, `pay_tonight`, `over_cents`.
- **Example:** See the next two entries.
- **May be unrealistic:** The kind is unrelated to the owner's "careful" type (OWN-005) and to how they buy: a careful buyer can be an "as it comes" spender.
- **Cannot represent:** An owner whose household needs change, two partners who disagree, an owner with another income who takes nothing by choice (other than the 10% of FIN-017).
- **If wrong, affects:** How much cash stays in shops, and so how binding money is on buying.
- **Validate:** Medium.
- **Ask:** "How do you pay yourself: a fixed amount, whatever is left, or as you need it?"
- **Status:** Active.

### FIN-017 · The owner's pay is $1,000 to $15,000 a month, comes last, and stops in a losing shop

- **Assumes:** Pay hardly depends on the size of the shop. It is taken only from money that is not owed and not needed for next month's bills. Most owners stop taking it when the books have shown a loss for some months.
- **How it works:** Each owner draws what they live on, capped by what their own plan leaves after rent, wages and loan. One owner in ten lives on something else and takes nothing. A steady or into-stock owner takes pay on a fixed day of the month, limited to the bank balance less all bills owed less one month of fixed costs. An "as it comes" owner takes a varying amount about once a month, limited only by the bank less overdue bills. Three steady or into-stock owners in four take nothing while the last 13 weeks show a loss (judged only after the first 8 weeks). A new opening's owner waits some months for a first pay.
- **Numbers:** Pay: $1,000 to $15,000 a month, with half as likely as double; in the 128 shops middle $3,875, and 10 owners take none. "As it comes": one day in 30 on average, 0.3 to 2.5 times the monthly figure. Stops in a loss: 80 of the 128 owners. New openings: 30% are paid from the first month, the others wait 60 to 365 days. In nine shops run, pay taken over the run ranged from nothing (two shops) to 35% of net sales (one small shop whose owner lives on $4,770 a month).
- **Variation:** By owner.
- **Over time:** Varies with the bank balance each month.
- **Basis:** Founder: estimate ("in a healthy shop an owner takes home 3,500 to 6,500 dollars a month, with a wide spread, and hardly more in a large shop. In a shop that loses money it often falls to nothing", Ishnoor, 29 December 2026). The range is deliberately wider than the answer.
- **Where:** `world/owner_pay.py` · `PAY_DOLLARS`, `NO_PAY`, `AS_IT_COMES`, `STOPS_IN_A_LOSS`, `pay_tonight`, `takes_nothing`; `world/new_openings.py` · `takes_a_pay`; `assembly_back_office.py` · `_pay_the_owner`.
- **Example:** A steady owner wants $3,900 on the 14th. The bank has $9,000, bills owed are $4,000 and a month of rent and wages is $4,200. Only $800 is free, so they take $800.
- **May be unrealistic:** The pay is in the shop's own dollars with no difference between the US and Canada (SHOP-003). It is not treated as a cost when the owner judges whether the shop makes money, so a shop that "breaks even" pays its owner nothing.
- **Cannot represent:** An owner on the payroll, a spouse's wage, personal expenses run through the business, tax on the profit.
- **If wrong, affects:** Cash left for stock, and the survival of small shops (one of the nine run paid its owner more than a third of its sales).
- **Validate:** High.
- **Ask:** "Roughly what do you take out of the shop in a normal month? What happens to that in a bad year?"
- **Status:** Active.

### FIN-018 · Once or twice a year the owner takes home everything above their cushion

- **Assumes:** After the holidays, after tax time, or both, an owner sweeps the surplus out of the shop's account.
- **How it works:** "Surplus" is the bank balance less everything owed, everything on order, the cost of bringing the shelves up to 20 weeks of stock, and the owner's cushion (so many weeks of what the shop has really been spending). On the owner's day or days, all of it leaves. An "as it comes" owner subtracts only overdue bills, so takes more. An into-stock owner never does this; they buy deeper for each season instead, 1.1 to 1.6 times the usual depth, whenever there is a surplus. No one takes a surplus while a rescue is under way, while the books show a loss (for those who stop in a loss), or in a new opening's first year.
- **Numbers:** Day drawn between 10 January and 28 February (half of owners), between 16 April and 31 May (a quarter), or one in each (a quarter). In the 128 shops: 76 owners have one day, 31 have two, 21 (into stock) none. In nine shops run, six owners took a surplus home: from $18,700 to $947,500, between 11% and 31% of the shop's net sales for the whole run.
- **Variation:** By owner.
- **Over time:** One or two days a year.
- **Basis:** Founder: estimate for the timing and the habit (same answer as FIN-016). The definition of "surplus" is engineering judgement.
- **Where:** `world/owner_pay.py` · `HOME_DAYS`, `HOME_WHEN`, `MORE_STOCK`, `over_cents`, `goes_home`, `more_for_a_season`; `assembly_back_office.py` · `_pay_the_owner`, `_take_out`.
- **Example:** On 2 February the bank holds $520,000. Bills, orders and shelf needs come to $70,000 and the cushion to $40,000. The owner takes $410,000 home that evening.
- **May be unrealistic:** The amounts are very large in the bigger shops: one owner of nine took out $947,500 in a single evening, a quarter of 16 months' sales. That is what is left after costs in a world with no income tax, no depreciation, no insurance and no utilities (FIN-033), so profits are overstated and the sweep is how they leave. A real owner would also keep more back before the next season's bills.
- **Cannot represent:** Tax on the profit, retained earnings for a refit or a second shop, a dividend policy.
- **If wrong, affects:** The bank balance through the year (a sawtooth with one or two cliffs), and the apparent profitability of independent retail.
- **Validate:** High.
- **Ask:** "After all costs and your own pay, what is left of every $100 of sales in a normal year? When do you take it out?"
- **Status:** Active.

---

## When the money runs short

### FIN-019 · Owners notice trouble at very different speeds: four tempers

- **Assumes:** A few owners act on the first bad sign, most act when cash is short, and some only when a bill is already late.
- **How it works:** Each owner draws a temper, which sets how often they "look at the bank" and what makes them act. At a look the owner works out how many weeks of rent, wages and loan instalments the bank would cover once overdue bills were paid, and whether the shop earned less than it owed since the last look. They act if the weeks are below their threshold, or if the books were bad at every look for their number of months. Careful owners (OWN-005) lean towards the earlier tempers. Each batch draws its own mix of tempers.
- **Numbers:**

| Temper | Share on average | In the 128 | Looks every | Acts when cash covers fewer than | Or after bad books for |
| --- | --- | --- | --- | --- | --- |
| Paranoid | 8% | 12 | 7 to 14 days | 8 to 20 weeks of bills | one bad look |
| Early | 20% | 16 | 7 to 28 days | 4 to 10 weeks | 2 to 3 months |
| When they must | 57% | 83 | 28 to 35 days | 1 to 4 weeks | 3 to 6 months |
| Late | 15% | 17 | 28 to 91 days | zero: only when a bill cannot be paid | never by the books |

- **Variation:** By owner. The shares vary by batch (each multiplied by 0.5 to 1.5, then scaled to add up).
- **Over time:** Fixed.
- **Basis:** Founder input for the idea (Ishnoor, 29 December 2026, asked for owners with "different personalities" who each do only a few things). "Every number below is our assumption" (`ml/docs/world/RESCUES.md`).
- **Where:** `world/rescues.py` · `WAYS`, `shares`, `rescues`, `looks_at_the_bank`, `weeks_left`, `look`; `assembly_back_office.py` · `_look_at_trouble`.
- **Example:** A "when they must" owner looks once a month. With $9,000 in the bank, $2,000 overdue and $2,800 a week of fixed bills, the cash covers 2.5 weeks. Their threshold is 3 weeks, so they act tonight.
- **May be unrealistic:** The owner sees only the bank and the books, never the cause, so a rescue is not matched to the problem: an owner with too much dead stock is as likely to ask the bank for a loan as to clear it. Trouble is judged against fixed bills only, not against supplier bills coming due.
- **Cannot represent:** Diagnosis; an owner warned by an accountant, a spouse or a supplier; trouble noticed from the shop floor instead of the bank statement.
- **If wrong, affects:** When and how distress shows in the data, and so whether an "early warning" feature could be tested here.
- **Validate:** Medium.
- **Ask:** "What was the first sign, the last time money got tight? What did you look at to decide it was serious?"
- **Status:** Active.

### FIN-020 · Each owner has a short personal list of two to five things to try, in a fixed order

- **Assumes:** Nobody tries everything. An owner has one or two quick fixes and one to three harder ones, tries them one at a time with a wait in between, and stops when two looks in a row are calm.
- **How it works:** The list is drawn on day one: one or two of (cut own pay, bank loan, sale on everything), then one to three of (freeze buying, clear old stock, narrow the range, buy lighter for the season, ask for time, win customers back). At a look that calls for action, the next untried item begins; paranoid and early owners may begin two or three at once. Before the next item the owner waits weeks to months. Nothing is tried again within six months, except a sale. After two consecutive looks with enough cash and no loss, everything that is still running is stopped. An item that would do nothing in this shop tonight is skipped for now.
- **Numbers:** Items on the list in the 128 shops: two (20 owners), three (44), four (41), five (23). How many owners have each: cut own pay 73, bank loan 60, sale 60, clear old stock 49, narrow the range 45, win back 44, lighter season 43, freeze buying 39, ask for time 38. Wait before the next item: 7 to 28 days (paranoid), 28 to 63 (early), 28 to 91 (others). In nine shops run, five owners began at least one item: cut own pay (three shops), bank loan (two), sale (one), freeze (one).
- **Variation:** By owner.
- **Over time:** The list is fixed; where the owner is on it moves.
- **Basis:** Founder input for the idea (as FIN-019). The lists, counts and waits are engineering judgement.
- **Where:** `world/rescues.py` · `QUICK`, `HARD`, `QUICK_EFFORTS`, `HARD_EFFORTS`, `AGAIN_AFTER_DAYS`, `CALM_LOOKS`, `_next`, `look`; `assembly_back_office.py` · `_would_do_nothing`, `_begin`.
- **Example:** Shop 42/0's owner has "loan, own pay, win back". On 4 October 2026 the bank said yes to a loan. On 17 February 2027, still short, the owner cut their own pay.
- **May be unrealistic:** The order is random and unrelated to cost or sense: an owner may take a loan before cutting their own pay. The builders' own note says that most shops here lose money because rent and wages are too high for their sales, "and none of these efforts changes that". The one thing that does (cutting hours, FIN-008) is not on the list and runs on its own timetable.
- **Cannot represent:** Choosing the remedy that fits the problem, doing the cheap things first, advice from outside, renegotiating with a brand, selling stock to another shop.
- **If wrong, affects:** The realism of a struggling shop's behaviour, which is where an "unofficial manager" would earn its keep.
- **Validate:** Medium.
- **Ask:** "When money was tight, what did you do first, second, third? What did you rule out?"
- **Status:** Active.

### FIN-021 · Cutting the owner's own pay

- **Assumes:** An owner in trouble takes a fraction of their usual pay until things are calm.
- **How it works:** While this is running, the pay of FIN-017 is multiplied by the owner's own fraction. It is skipped by owners with no pay.
- **Numbers:** Fraction kept: 0% to 70% of the usual pay (middle of the 73 owners who have this on their list: 36%).
- **Variation:** By owner.
- **Over time:** Runs until two calm looks.
- **Basis:** Engineering judgement.
- **Where:** `world/rescues.py` · `OWN_PAY`; `world/owner_pay.py` · `pay_tonight` (`share`).
- **Example:** An owner who takes $3,900 a month takes $1,400.
- **May be unrealistic:** Pay already shrinks by itself when the bank is low (FIN-017), so this often changes little.
- **Cannot represent:** An owner taking a second job, a spouse's income covering the household.
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** Asked under FIN-017.
- **Status:** Active in some shops (73 of 128 have it on their list).

### FIN-022 · A bank loan: yes a little over half the time, and one time in five if a bill is already late

- **Assumes:** A shop in trouble can ask a bank once. The answer is a throw of the dice. The money arrives the same evening.
- **How it works:** The loan is a number of months of the shop's rent and wages. Repayment is in equal monthly instalments, with interest charged on the whole sum for the whole term. On a yes, the money is in the bank that evening and overdue bills are paid at once. Nobody asks a bank twice in one run. A shop with neither rent nor wages has nothing to borrow against and skips this.
- **Numbers:** Yes: 55% of requests, or 20% if any bill is overdue. Amount: 1 to 4 months of rent and wages (middle 2.5). Term: 12 to 36 months (middle 25). Interest: 5% to 20% a year, flat (middle 12%). In nine shops run: two loans, of $10,958 and $87,308.
- **Variation:** By owner (terms) and by luck (the answer).
- **Over time:** Once per run.
- **Basis:** Engineering judgement. That bills are paid the same evening is marked INTERIM.
- **Where:** `world/rescues.py` · `BANK_SAYS_YES`, `BANK_SAYS_YES_LATE`, `LOAN_MONTHS`, `LOAN_PAYMENTS`, `LOAN_INTEREST`, `bank_says_yes`, `loan`; `assembly_back_office.py` · `_ask_the_bank`, `_back_to_the_bank`.
- **Example:** Rent and wages are $7,000 a month. The loan is 2.5 months, $17,500, at 12% flat over 25 months: $875 a month.
- **May be unrealistic:** A bank's answer in life depends on the shop: its trading history, security, existing debt. Here a shop already carrying an old loan (FIN-011) and losing money gets the same odds as a sound one. The answer and the money are instant.
- **Cannot represent:** A government-backed small-business loan, a merchant cash advance against card takings (common and costly), borrowing from family, a refusal that depends on the accounts.
- **If wrong, affects:** How long weak shops survive.
- **Validate:** Low.
- **Ask:** "If you needed $20,000 next month, where would it come from, and how long would it take?"
- **Status:** Active in some shops (60 of 128 have it on their list).

### FIN-023 · A sale on everything: 15% to 35% off for up to two weeks

- **Assumes:** An owner short of cash discounts the whole shop for a few days, at most three times a year.
- **How it works:** From the next morning every item is discounted by the owner's own percentage for the owner's own number of days. It works through the customer rules of part 02: more of the people who come in buy, and nobody extra comes in (CUST-005).
- **Numbers:** Discount: 15% to 35% (middle of the 60 owners who have it: 26%). Length: 3 to 14 days (middle 7.5). At most three in any twelve months.
- **Variation:** By owner.
- **Over time:** Ends by itself.
- **Basis:** Engineering judgement. The builders' paper notes that "a sale on everything fails because it sells at a loss, and not by a throw of dice".
- **Where:** `world/rescues.py` · `SALE_PCT`, `SALE_DAYS`, `MOST_SALES`, `sale_on_everything`.
- **Example:** 26% off everything from Monday to the following Sunday.
- **May be unrealistic:** A sale that brings no extra people through the door is a weak tool, and a real distress sale is advertised precisely to bring them. Discounting best sellers along with dead stock gives away margin that a real owner would protect.
- **Cannot represent:** A sale on selected lines, advertising it, the footfall it draws, the damage to full-price sales afterwards.
- **If wrong, affects:** Whether promotions can rescue a shop, and all promotion advice (see also OWN-030).
- **Validate:** High, together with CUST-005.
- **Ask:** "When you run a store-wide sale, how many more people come in? Does it raise cash, or just give margin away?"
- **Status:** Active in some shops (60 of 128 have it on their list).

### FIN-024 · Freezing the buying

- **Assumes:** An owner stops buying anything new and refills only what has sold recently.
- **How it works:** While frozen: no new styles, no seasonal buys, and a refill only for an item that sold in the last four weeks. An owner who is closing on purpose buys nothing at all.
- **Numbers:** No numbers of its own.
- **Variation:** Whether an owner has it on their list.
- **Over time:** Runs until two calm looks.
- **Basis:** Engineering judgement.
- **Where:** `world/rescues.py` · `what_to_buy`.
- **Example:** A new autumn collection is due while the owner is frozen. None of it is ordered.
- **May be unrealistic:** Reasonable. In life the freeze is usually forced by suppliers (SUP-030) before the owner chooses it.
- **Cannot represent:** Cancelling orders already placed to save cash (only late orders can be cancelled, OWN-033).
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** "Have you ever stopped buying to save cash? What did you still reorder?"
- **Status:** Active in some shops (39 of 128 have it on their list).

### FIN-025 · Buying lighter for the next season

- **Assumes:** An owner in trouble buys 40% to 70% of what they would otherwise have bought for a season.
- **How it works:** While this is running, the depth of every seasonal buy (OWN-019) is multiplied by the owner's own cut. Refills of a seasonal hit are also held back.
- **Numbers:** Cut to 40% to 70% of the usual (middle of the 43 owners who have it: 54%).
- **Variation:** By owner.
- **Over time:** Runs until two calm looks.
- **Basis:** Engineering judgement.
- **Where:** `world/rescues.py` · `SEASON_CUT`, `what_to_buy`; `assembly_back_office.py` · `_is_refilled_now`.
- **Example:** A usual buy of 24 pairs of a sandal becomes 13.
- **May be unrealistic:** Reasonable.
- **Cannot represent:** Cutting a pre-season order already in a brand's book.
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** "In a tight year, how much do you cut your pre-season orders?"
- **Status:** Active in some shops (43 of 128 have it on their list).

### FIN-026 · Narrowing the range

- **Assumes:** An owner drops the slowest tenth to third of the range in one evening.
- **How it works:** Items on sale for long enough to judge are ranked by how fast they sell, and the slowest are dropped, as in the ordinary range rule (OWN-031) but all at once. New items and the last few items always stay. Dropped items are no longer reordered, and their leftovers leave under the usual rule (OWN-032).
- **Numbers:** Share of items dropped: 10% to 30% (middle of the 45 owners who have it: 19%).
- **Variation:** By owner.
- **Over time:** One evening. Not repeated within six months.
- **Basis:** Engineering judgement.
- **Where:** `world/rescues.py` · `NARROWS_BY`, `narrowed`; `assembly_back_office.py` · `_make_the_range_smaller`.
- **Example:** A shop with 150 styles-and-colours drops its 28 slowest.
- **May be unrealistic:** Reasonable. Customers go on "wanting" a dropped item for the rest of the run (the menu is not filtered: DEM-013).
- **Cannot represent:** Dropping a whole brand to cut the number of minimum orders.
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** "Have you ever cut the range to save cash? How did you choose what went?"
- **Status:** Active in some shops (45 of 128 have it on their list).

### FIN-027 · Clearing old stock at 30% to 70% off

- **Assumes:** An owner marks down, hard, everything that has not sold for some weeks.
- **How it works:** While this is running, every item with stock that has had no sale in any size for the owner's number of days is marked down to the owner's clearing percentage, unless it is already that cheap.
- **Numbers:** No sale for 14 to 60 days (middle of the 49 owners who have it: 35). Discount: 30% to 70% (middle 53%).
- **Variation:** By owner.
- **Over time:** Runs until two calm looks.
- **Basis:** Engineering judgement.
- **Where:** `world/rescues.py` · `CLEARS_AFTER_DAYS`, `CLEARING_PCT`, `cleared`; `assembly_back_office.py` · `_sell_off`.
- **Example:** A boot with no sale for 35 days goes to 53% off.
- **May be unrealistic:** Fourteen days without a sale is normal for most sizes in a small shop (shop 42/1 sells three pairs a day across more than a thousand sizes), so a short threshold would mark down a large part of a healthy range.
- **Cannot represent:** Selling old stock in bulk to raise cash quickly (the jobber of OWN-032 buys only dropped items).
- **If wrong, affects:** Markdown patterns in struggling shops.
- **Validate:** Low.
- **Ask:** "When you need cash, what do you mark down, and how deep?"
- **Status:** Active in some shops (49 of 128 have it on their list).

### FIN-028 · Asking the landlord and suppliers for more time

- **Assumes:** An owner asks everyone they owe for a delay. Landlords mostly refuse; suppliers mostly agree. Whoever has been paid late before refuses more often.
- **How it works:** In one evening the owner asks the landlord and every supplier with a bill due. Each answers by chance: a base chance of "no", plus more for every bill of theirs paid late in the last year. A yes moves all of that party's unpaid bills (and for the landlord, the next rent) later by some days. Nothing is taken off the amount. The same party cannot be asked again for four months to a year. Staff, the bank and the carrier are never asked.
- **Numbers:** Landlord says no: 30% to 90% of the time by shop (middle 60%). Supplier says no: 10% to 70% (middle 30%). Extra chance of no for each late bill: 2 to 20 points. A yes gives 7 days up to the shop's most: 14 to 60 days from a landlord, 14 to 45 from a supplier. Cannot ask again for 120 to 365 days.
- **Variation:** By shop (how its creditors answer) and by luck.
- **Over time:** One evening per trouble.
- **Basis:** Engineering judgement.
- **Where:** `world/asks_for_time.py` · `asks_for_time`, `more_days`, `due_now`; `assembly_back_office.py` · `_ask_for_time`, `_whom_to_ask`.
- **Example:** The landlord says no. Two of three suppliers say yes, for 21 and 30 days.
- **May be unrealistic:** How a creditor answers is a property of the *shop*, not of the creditor: the same supplier may be easy with one shop and hard with another for no reason, which sits oddly beside SUP-001. Only 38 owners in 128 ever ask. In life nearly every owner in trouble asks, and it is usually the first thing they do.
- **Cannot represent:** A payment plan, part payment as a sign of good faith, a creditor asking for something in return.
- **If wrong, affects:** How distress shows up (as late bills, or not).
- **Validate:** Medium.
- **Ask:** "When you could not pay on time, whom did you ask for more time, and what did they say?"
- **Status:** Active in some shops (38 of 128 have it on their list).

### FIN-029 · "Winning customers back" is the only marketing in the simulator, and half the time it does nothing

- **Assumes:** An owner in trouble can pay monthly for messages and small events. In half of shops nobody comes for it. In the rest, at most a tenth more people come, building up over weeks and fading after it stops.
- **How it works:** While running, a bill arrives every 30 days. Footfall is multiplied by one plus the shop's own lift, which builds from nothing over the shop's build-up time and fades to nothing after it ends. The owner never learns whether it works: they see only the bills. It is never used by a shop that is not in trouble.
- **Numbers:** Cost: 1% to 6% of the margin the owner expects in a month, at least $50; for the 44 owners who have it, $80 to $7,450 a month (middle $630). No effect at all: 50% of shops. Others: up to 0% to 10% more visits. Builds over 14 to 60 days, fades over 14 to 90.
- **Variation:** By shop.
- **Over time:** Builds and fades.
- **Basis:** Engineering judgement.
- **Where:** `world/wins_back.py` · `wins_back`, `win_back_bills`, `visits_factor`; `assembly_back_office.py` · `_win_back`, `_come_for_it`.
- **Example:** An owner pays $630 a month for four months. In their shop the lift is 5%: about 5 more visitors per 100 by the second month, gone two months after they stop.
- **May be unrealistic:** This is the brief's "marketing" in its entirety. A healthy shop never markets. There is no social media, no email list, no local advertising, no window, no word of mouth (part 02), and a campaign cannot target lapsed customers because customers have no identity (CUST-001). A ceiling of 10% and a coin-toss of zero is a bleak view of marketing with no source.
- **Cannot represent:** Any routine marketing, measuring what a campaign did, an event that sells a particular brand, a loyalty scheme.
- **If wrong, affects:** Jambo could never recommend or evaluate marketing from this world.
- **Validate:** Medium.
- **Ask:** "What do you do to bring people in? What does it cost, and how do you know whether it worked?"
- **Status:** Active in some shops (44 of 128 have it on their list, and only while in trouble).

### FIN-030 · A landlord may lower the rent for a shop that has paid late

- **Assumes:** A landlord would rather wait than cut the rent, and cuts it only for a tenant who has already paid late, more readily the more often that has happened.
- **How it works:** Only an owner who has "ask for time" on their list (FIN-028), is in trouble, and has paid a rent late in the last year, asks. The chance of a yes is the landlord's own rate times the number of late rents in the last year, up to one in two. A yes lowers the rent by a share, from the next bill, for some months, or one time in five for good. After a no, or once the old rent is back, the owner cannot ask again for a year. The owner goes on budgeting with the old rent (marked INTERIM).
- **Numbers:** Chance of yes per late rent: 0% to 12% by shop, at most 50%. Reduction: 10% to 50% of the rent. For 60 to 270 days, or for good in 20% of cases.
- **Variation:** By shop and by luck.
- **Over time:** Temporary in four cases of five.
- **Basis:** Founder: estimate for the behaviour (Ishnoor, 29 December 2026: "a landlord would much rather wait"; they lower the rent when an empty shop would cost them more, mostly for a time). The numbers are engineering judgement.
- **Where:** `world/lower_rent.py` · `lower_rent`, `asks_for_less`, `rent_due`; `assembly_back_office.py` · `_ask_for_less_rent`, `_costs_billed`.
- **Example:** After three late rents the landlord, whose rate is 8% per late rent, says yes with a 24% chance, and takes 30% off for six months.
- **May be unrealistic:** Only 38 owners can ever ask. The landlord's decision ignores the local market (an empty shop on a dead street against a queue of tenants), which is what really drives it.
- **Cannot represent:** A rent deferral repaid later, moving to a smaller unit, a landlord's eviction notice.
- **If wrong, affects:** Survival of over-rented shops.
- **Validate:** Low.
- **Ask:** "Has a landlord ever reduced or deferred your rent? What did it take?"
- **Status:** Active in some shops (at most the 38 owners of FIN-028).

### FIN-031 · One owner in five will close the shop on purpose, with a closing sale

- **Assumes:** Most owners go on until a creditor closes them (FIN-015). A fifth will choose to close once they have tried everything for half a year and the money is still short.
- **How it works:** Such an owner, having been through their whole list over at least 182 days with cash still below their threshold, announces a closing sale: everything discounted for four to eight weeks, nothing bought, and the shop closes on the last evening.
- **Numbers:** Closes on purpose: 20% of owners (19 of the 128). Closing sale: 30% to 60% off (middle 44%) for 28 to 56 days (middle 41).
- **Variation:** By owner.
- **Over time:** One-way.
- **Basis:** Engineering judgement.
- **Where:** `world/rescues.py` · `CLOSES_ON_PURPOSE`, `TRIES_FOR_DAYS`, `CLOSING_PCT`, `CLOSING_DAYS`, `closing_sale`, `_next`; `assembly_back_office.py` · `_closes_for_good`.
- **Example:** After seven months of trying a loan, a sale and a freeze, the owner puts everything at 44% off for six weeks and closes.
- **May be unrealistic:** As CUST-005: a closing-down sale draws no extra visitors here, so it clears far less stock than a real one. The other four owners in five never choose to stop.
- **Cannot represent:** Selling the business, retiring, closing a profitable shop for personal reasons, a liquidator.
- **If wrong, affects:** The end-of-life data of shops (see FIN-015).
- **Validate:** Medium.
- **Ask:** Asked under FIN-015.
- **Status:** Active in some shops (19 of 128 could).

### FIN-032 · A card or credit line exists in the code and is switched off

- **Assumes:** (When on) seven shops in ten have a line worth one to six weeks of spending, which some owners count on when ordering, at 10% to 30% interest a year, repaid first from incoming money.
- **How it works:** Not active in the audited configuration. The owner's routine has the hooks for it (`_paid_with_the_line`, `_pay_the_line_back`, `_interest`) and they do nothing while the setting is off.
- **Numbers:** As drawn when on: has one 70% (50% of new openings); limit 0.25 to 1.5 months of all the shop pays; 40% of owners never order against it; in debt at most 30 to 60 days before taking no more; interest 10% to 30% a year.
- **Variation:** Not applicable.
- **Over time:** Not applicable.
- **Basis:** Founder input for the idea (the code records that a founder described owners stretching what they owe "for one to two months, also with cards and a credit line"). The numbers are engineering judgement.
- **Where:** `world/credit_line.py`; `audit/dice.py` (not in `EVERYTHING`).
- **Example:** None in the audited shops.
- **May be unrealistic:** Leaving it off removes the most common source of short-term money for a small shop, which makes cash crises here sharper than in life and partly explains why owners defer orders instead of borrowing.
- **Cannot represent:** While off: any revolving credit.
- **If wrong, affects:** How binding cash is on buying decisions.
- **Validate:** Medium.
- **Ask:** "Do you use a credit card or a line of credit to buy stock? How much, and how long do you carry it?"
- **Status:** Built, off.

---

## What does not exist

### FIN-033 · Costs and money matters that the simulator leaves out

- **Assumes:** Nothing. This entry lists what was searched for and not found.
- **How it works:** Each word was searched in every file. "Tax" appears once, in a comment about when owners take money home. "Insurance" appears once, in an unrelated label. "Interest" appears only for the rescue loan and the switched-off credit line.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural (verified by search on commit `b289c9c`).
- **Where:** Searches over `ml/src/jambo_ml/simulate/` for: tax, insurance, utilit, electric, accountant, depreciat, overdraft, gift card, payroll, overtime, bonus.
- **Example:** A shop's only costs are goods, rent, wages, card fees, freight and loan repayments.
- **May be unrealistic:** See the list. Taken together the missing costs are several points of sales, so a surviving shop here is more profitable than a real one (see FIN-018).
- **Cannot represent:**

| Missing | What it would be in a real shop |
| --- | --- |
| Sales tax (US) and GST/HST/PST (Canada) | Collected with every sale, held in the bank, paid over monthly or quarterly |
| Income tax on the profit | The owner's largest bill of the year in a good year |
| Payroll taxes and benefits | Typically a tenth or more on top of wages |
| Insurance | Stock, liability, premises |
| Utilities, phone, internet | Monthly, and seasonal for heating and cooling |
| Software and the POS subscription | Including whatever Jambo would cost |
| Accountant and bookkeeper | Monthly or yearly |
| Fittings, refits and repairs | Occasional large sums |
| Bags, boxes, supplies | Small and steady |
| Advertising in a healthy shop | Only a shop in trouble spends anything (FIN-029) |
| Bank charges and overdraft interest | See FIN-003 |
| Inflation in wages | Wages change only when hours are cut (FIN-008) |
| Exchange rates | A Canadian shop buying US brands (SHOP-003) |
| Owner's capital put in to grow | Money only ever leaves towards the owner (FIN-014) |
| Selling or buying a business, a second shop | Each shop is alone for ever (RUN-001) |

- **If wrong, affects:** The level of profit and cash in every shop, and so how often money is truly the reason against a recommendation.
- **Validate:** High for taxes and for the total of the missing overheads; low for each small item.
- **Ask:** "Leaving out goods, rent and wages, what are your five biggest costs, and what share of sales are they together?"
- **Status:** Absent.
