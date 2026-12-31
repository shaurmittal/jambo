# 08. Finance and cash flow

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on. "Baseline" means the run made for this audit: seed 42, 32 shops, 480 days (about 16 months). All money in the shop's own currency; US and Canadian dollars are never added in the simulator and are shown side by side here only as counts of shops.

## The short answer

The simulator has a real cash loop, and it is worth having: money comes in from the till the moment a sale is made, goes out for stock, rent, wages, a loan, card fees and freight, and when it runs out the owner cannot buy, suppliers tighten credit, and after 30 to 90 days of unpaid rent or wages the shop closes for good.

Three things about it would not survive a conversation with a shop's bookkeeper:

1. **The cost list is short.** There is no sales tax, no payroll tax, no income tax, no utilities, no insurance, no marketing, no software, no accountant, no repairs. In a real shop those are roughly a tenth of sales.
2. **Bills are paid like clockwork.** 97% of supplier bills are paid on the exact due date, never early, never in part. There is no choosing whom to pay. So "which supplier do I pay first?", one of Jambo's planned AI tasks, is a question the simulator cannot pose.
3. **Most shops cannot pay their owner.** Even with the short cost list, in 23 of 32 baseline shops the owner took out more cash than the shop produced. Twelve shops paid out more than they took in before the owner took anything.

## Category by category (brief section K)

| Topic | Status | What the simulator does | What it cannot represent | Evidence |
| --- | --- | --- | --- | --- |
| Cash balance | Active | One bank balance per shop, written down every day | Cash in the till vs money at the bank. Card money that arrives two days later. Float | `assembly_back_office.py` `StoreBooks` |
| Opening cash | Active | Drawn from the shop's expected costs (months in the bank) and stock. Half of owners have 1 to 12 months of own money to add later | Where the money came from (savings, family, a second mortgage) and what that does to the owner's nerve | `world/fixed_costs.py` |
| Rent | Active | 5% to 12% of expected sales, monthly, rising 1% to 10% a year in 80% of shops. 10% of owners own the building. Baseline: 0% (the owner owns the building) to 18.5% of actual sales | Percentage rent, common-area charges, a rent holiday, a lease ending | `world/costs_of_sales.py`, `world/other_costs.py` |
| Payroll | Active as a bill | 15% to 25% of expected sales, every 7 or 14 days, within 10% of usual. 10% of shops are family-run with no wages. Baseline: 0% to 41% of actual sales | Payroll that follows the schedule. Payroll taxes. Holiday pay. Overtime in December | `world/costs_of_sales.py`, `world/fixed_costs.py` |
| Utilities, insurance, marketing, software, professional fees, repairs | Absent | Nothing | About a tenth of sales in a real shop | Concept search: "insurance" and "utilities" appear only in a comment about the assumed holding rate |
| Sales tax, GST/HST | Absent | The till takes exactly the price | Money that sits in the account and is not the shop's. A classic cash trap when the quarterly remittance falls due | Concept search: "tax" has no hit in a money path |
| Payroll and income taxes | Absent | - | - | Same |
| Supplier payments | Active, rigid | Each bill is paid in full from its due day on, once the cash covers it. Rent, wages, the bank and the carrier come first, then supplier bills oldest first. Marked INTERIM in the code | Part payments. Paying the supplier you need next season first. Paying early for a discount. Stretching the big brand that will not notice | `assembly_back_office.py` `_pay_bills` |
| Credit terms | Active | Net 0 to 60 days per brand | Dating terms for season orders | `world/supplier_habits.py` |
| Late payments | Active | Emerges when cash is short. Suppliers then tighten. Baseline: 3.1% of supplier bills paid late, by 10 days on average, 75 at most. 4.2% never paid by the end | Habitual lateness that has no consequence, which is common | `world/supplier_credit.py` |
| Loans | Active | 40% of shops start with a loan. In a rescue the owner may ask the bank (yes 55% of the time, 20% if a bill is already late). Baseline: 5 new loans in 32 shops | A standing overdraft or line of credit (the `credit_line` setting exists and is off in the audited set). Merchant cash advances at painful rates, which are what small shops actually get | `world/rescues.py`, `world/other_costs.py` |
| Interest | Partial | On rescue loans (about 15% a year in the one I read) | Interest on a card balance, late fees from suppliers | `world/rescues.py` |
| Card fees | Active | 1% to 3.5% of all sales, billed on the first of the month | Cash sales with no fee. Chargebacks | `world/other_costs.py` |
| Freight | Active | 1% to 8% of the cost of goods at 70% of shops | Freight minimums | `world/other_costs.py` |
| Seasonal cash pressure | Emerges | Season orders arrive and fall due before the season sells | The known annual cycle a bank manager expects (deep in the red in March and September, flush in January) | `world/season_orders.py` |
| Owner withdrawals | Active | Three styles: a steady pay, "into stock" first, or "as it comes". $1,000 to $15,000 a month, capped by a plan made from expected sales. 75% stop in a loss | An owner who takes what the family needs whatever the shop can bear. An owner with a second income | `world/owner_pay.py` |
| Emergency expenses | Absent | - | A broken furnace, a flood, a break-in, a legal bill | Concept search |
| Cash shortages affect ordering | Active | Orders are trimmed and put off. Baseline: 342,060 order lines put off for money | - | `assembly_back_office.py` `_decide` |
| Cash shortages affect staffing | Partial | `cuts_hours` lowers the wage bill. Service does not change | - | Document 05 |
| Cash shortages affect markdowns | Active | A rescue sale, clearing old stock | - | `world/rescues.py` |
| Cash shortages affect supplier relations | Active | Cash on delivery, then no deliveries | - | `world/supplier_credit.py` |
| Closing the shop | Active | Landlord or staff unpaid for 30 to 90 days, or the owner closes on purpose after 182 days of trying (20% of owners). Baseline: 4 of 32 closed | Selling the business. A closing-down sale that takes three months. Bankruptcy protection | `world/fixed_costs.py`, `world/rescues.py` |

## What the baseline shows

### Bill-paying is too tidy

| Payee | Bills | Paid late | Never paid by the end | Payments per bill |
| --- | --- | --- | --- | --- |
| Suppliers | 80,122 | 3.1% | 4.2% | 1.006 |
| Staff | 1,628 | 3.3% | 1.5% | 1.0 |
| Landlord | 455 | 3.4% | 3.1% | 1.0 |
| Bank | 732 | 3.3% | 1.9% | 1.0 |
| Carrier | 340 | 2.1% | 0% | 1.0 |

Of supplier bills that were paid, 96.9% were paid on the due day itself and none before it.

A real small retailer's payables ledger is a scatter: a few bills paid early, most a little late, some very late, a handful in instalments by agreement. That scatter is the raw material for any "cash-flow management" or "payment prioritisation" advice. The simulator has two states only: paid on the day, or not paid because there is no money.

### The owner's side of the money

Cash over the 480 days, thousands, eight example shops (the full table is produced by the script named at the end):

| Shop | Net sales | Paid to suppliers | Rent | Wages | Bank and fees | Left before the owner | Owner took | Cash at start | Cash at end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| store-1000009 | 571 | 643 | 48 | 128 | 25 | **-300** | 20 | 501 | 219 |
| store-30 | 816 | 638 | 70 | 235 | 13 | **-183** | 32 | 197 | 3 |
| store-0 | 164 | 111 | 17 | 45 | 18 | **-31** | 29 | 58 | 8 |
| store-6 | 172 | 64 | 17 | 46 | 6 | 36 | **106** | 81 | 10 |
| store-8 | 555 | 397 | 37 | 120 | 18 | -30 | **189** | 312 | 106 |
| store-19 | 1,675 | 1,066 | 0 | 0 | 267 | 341 | **672** | 501 | 172 |
| store-10 | 2,277 | 864 | 170 | 325 | 34 | 884 | 94 | 170 | 960 |
| store-4 | 5,581 | 1,557 | 1,034 | 819 | 713 | 1,349 | 1,249 | 393 | 497 |

("Left before the owner" also leaves out freight and one-off costs shown in the full table.)

Across all 32 shops:

- **12 shops paid out more than they took in**, before the owner took a cent. store-1000009 paid its suppliers $643k against $571k of net sales: it bought more than it sold for 16 months.
- **In 23 shops the owner took more than the shop made in cash.** They were living off the opening balance.
- **16 shops began at least one rescue effort.** Four did so within the first two weeks of the run (15 to 19 January), which means they were drawn already in trouble.
- **4 shops closed.**

I cannot say from data how many real independent shoe shops are in this state in a given 16 months. A retailer would probably say "plenty are tight, but not half of them in formal trouble at once." This is flagged **plausible in kind, unvalidated in amount**, with one firm point: the simulated shops are in this much trouble *without* paying tax, insurance, utilities or marketing. Add those and the picture is worse.

### Why this matters for evaluating AI

If two thirds of the shops in the test world cannot pay their owner, then most of what an AI is judged on is behaviour in distressed shops: orders already trimmed by cash, suppliers already on cash-on-delivery. Advice that is good for a healthy shop (carry a little more depth in the best sellers) cannot be acted on. Advice that is good only for a dying shop (buy nothing, clear everything) will look excellent on average.

## One story from the run: store-22

Read from the run's own tables. A clothes shop in Canada, 91 styles, rent $1,540 a month, wages about $2,116 a fortnight, an owner drawn to take $8,180 a month.

- 5 January to 30 June 2026: 28,789 visits. Only 8% of visitors asked for anything (the shop's drawn conversion). Of 2,336 requests, 29% got their first choice.
- Sales in those six months: about $34,000 gross, 815 items.
- The owner took out $23,840 in three payments.
- Cash hit zero on 10 March. The owner's pay was cut on 8 April. The shop closed on 1 July.

Every step follows a rule. Taken together it is a shop that was never a business: an owner drawing a manager's salary from a shop selling five items a day. Nothing in the generator stops such a shop being drawn, and it then counts as one of the "shops that failed" an AI might be credited with saving or blamed for losing.

## What a retailer would recognise, dispute and say is missing

| Recognise | Dispute | Missing |
| --- | --- | --- |
| "Rent and wages come whatever the weather" | "Where's the tax man?" | Sales tax held in the account |
| "Season stock is due before it sells" | "I never pay everybody on the due date. I juggle" | Insurance, utilities, marketing, software |
| "When I'm short I stop paying myself" | "No bank lends to a shop with a late bill" | The line of credit, the credit card, the cash advance |
| "Pay late and you're on COD" | "Half of us in formal trouble? Tight, yes" | A bad month from one big repair |
| "The landlord's patience runs out" | "My draw is what my family needs, not a formula" | Selling the business |

Script for the full table: `ml/data/_tools/audit3/a7_cash.py` (from the baseline run's `postings` and `cash` tables).
