# R4: shop economics and cash

Research date: Dec 31, 2026. 96 claims in `R4-shop-economics-and-cash.jsonl`. US and Canada are kept apart; "C$" is Canadian money. Class names are those of the folder README. "Computed" means we did the arithmetic on an official file.

How far to trust it. Shop size, payroll share, closures and month shares come from official counts of shoe or clothing shops. Cash, borrowing, late payment, owner hours and closing reasons come from official or bank data on **all retail**, so they are neighbours, not our shops. Nothing usable was found on aged stock, markdown share or styles per shop at independents.

Terms used once: **turn** is yearly cost of goods sold divided by stock at cost. **Gross margin** is sales minus cost of goods, as a share of sales. **Occupancy** is rent plus the extra charges on the lease.

## 1. Summary: what most changes a decision

1. **A typical US shoe firm is small and the spread is wide.** Median sales are about $0.75m; the 10th to 90th percentile runs from about $0.1m to $3m (R4-001, measured, computed). Women's clothing boutiques in one franchise ran from $157,000 to $1.42m, with quarter averages of $224k, $340k, $502k and $853k (R4-052, measured).
2. **Sales, staff and stores move together.** A shop selling $283k has 2.3 staff, $705k has 4.4, $1.31m has 7.0 (R4-002, measured). Do not draw them separately.
3. **Payroll without the owner is 16% to 19% of sales** in small shoe firms, twice the share at big chains (R4-003, measured).
4. **Gross margin is 45% to 51% and most of it is already spent.** US 51.0% in 2022 and 47.5% in 2019 (R4-008); Canada about 50.5% (R4-009). Costs take 38% to 45%, leaving 3% to 7% (R4-011, R4-020, R4-021).
5. **Many shops lose money.** 43% of US retailers in the 2025 Federal Reserve survey (R4-045) and 24% in the 2017 Census survey (R4-072), both measured-adjacent.
6. **Cash is thin: 19 days of outgoings at the median,** 10 days at the 25th percentile and 45 at the 75th (R4-039, measured-adjacent, bank records).
7. **When cash runs short the owner pays first.** 54% use personal money, 48% raise prices, 47% use reserves, 24% pay somebody late or not at all (R4-044). 42% of owners delayed their own pay in a year (R4-043).
8. **Bills are not paid on the due day.** Retailers average 7.5 days late and new firms 12 (R4-049). 46% of small firms paid something late in a year, but only 14% of purchases by value (R4-048).
9. **Stock turns slowly.** US shoe stores 2.7 to 2.9 times a year (R4-035); Canadian shoe retailers fell from 2.13 to 1.85 between 2022 and 2024 (R4-036).
10. **Seasons have fixed dates.** US shoe stores peak in December (11.8% of the year) and August (10.9%) and bottom in January (5.8%); the shares move about 0.3 points a year (R4-030, R4-034). Canada has a weaker August (9.9%) and a much stronger November (R4-032).
11. **Closing is common, falls with age, and is often not failure.** About 47% of new US shoe firms reach year five (R4-037, measured). Of closing retailers 28% named money, 22% retirement and 34% a sale (R4-068).
12. **Sales tax is a second bank balance that is not the shop's.** It leaves in one lump, monthly or quarterly, about the 20th (R4-057). One in four Canadian businesses was late with it in 2007 (R4-061).
13. **Rent jumps, it does not drift.** In one year 41% of Canadian retailers who rent saw rises of 6% to 29%, and 10% saw 30% or more (R4-074).
14. **Debt is normal and personal.** 79% of US retailers owe something; 59% of those signed a personal guarantee (R4-040). Only 38% use a line of credit (R4-041) and only 55% of retail applicants get all they ask for (R4-042).
15. **Emergency credit is brutal.** Cash advances cost 94% a year on average in one sample of 150 contracts (R4-063).
16. **Working owners put in long weeks, and a third have other income.** 43% of retail owners work over 40 hours; the business is not the main income for 37% (R4-069).
17. **Holding stock has no measured cost rate.** The "20% to 30% a year" figure traces to nothing (R4-088). Build it from parts.
18. **The spread between shops is bigger than the trend.** In one state and year 66% of shops grew by 21% on average and 34% shrank by 12% (R4-029).

## 2. Findings by question

### 2.1 What a coherent shop looks like

| Yearly sales of the firm (US shoe, 2022) | Firms | Staff per store | Sales per store |
| --- | --- | --- | --- |
| under $100k | 322 | | |
| $100k-499k | 1,225 | 2.3 | $283k |
| $500k-999k | 930 | 4.4 | $705k |
| $1.0m-2.49m | 1,011 | 7.0 | $1.31m |
| $2.5m-4.99m | 395 | 10.1 | $2.0m |

Source: R4-001 and R4-002 (measured, computed). Another 8,897 US shoe retailers have no staff and average $93,000; most are online sellers, and only 1,597 sell $100,000 or more (R4-073).

- **Running shops** are bigger: Fleet Feet median $1.47m, middle half $1.07m to $2.07m (R4-012, measured-adjacent). A new one sells 42% to 55% of that in year one (R4-013).
- **Trade-body members** are bigger too: 2.5 stores, 6.6 full-time-equivalent staff per store, over $250,000 of stock at cost, $88.60 a pair (R4-094, retailer-estimate, pages could not be opened).
- **Floor area:** Oklahoma clothing shops average 1,474 sq ft (R4-015, measured). Five shoe shops in the trade press run from 1,800 to 5,800 (R4-091, anecdote).
- **Sales per square foot:** $291 on average, $362 for clothing, falling with size (R4-016). Specialty sport shops sold $215 to $267 twenty years ago (R4-019).
- **Pairs:** 5 to 18 in the back for each one shown (R4-092). One very large shop holds about 2.6 pairs a square foot of total floor (R4-096). Selling space is 60% to 90% of the total at chains, by a 2003 note; nothing was found for independents.

**Our worked examples** (engineering estimates, not evidence; built from the claims above):

| | Clothing boutique | Family or comfort shoe shop | Running shop |
| --- | --- | --- | --- |
| Sales | $420k | $750k | $1.4m |
| Floor | 1,400 sq ft | 3,000 sq ft | 2,800 sq ft |
| Gross margin | 48% | 48% | 46% |
| Turn, stock at cost | 3.0, $73k | 2.0, $195k | 3.5, $216k |
| Staff (heads) | 3 | 5 | 8 |
| Payroll without owner | 16%, $67k | 17%, $128k | 17%, $238k |
| Rent and extras | 9%, $38k | 9%, $68k | 7%, $98k |
| Median cash (19 days of outgoings) | $21k | $37k | $69k |

For the shoe shop, margin of $360k less payroll and payroll tax ($140k), rent ($68k), card fees ($19k), and roughly $45k to $65k for everything else leaves about $70k to $90k for the owner, loan payments and tax. That fits the 3% to 7% left after owner pay in R4-020.

*Changes in the simulator:* draw one size, then derive floor, stock, staff, rent and cash from it with modest noise. Reject a shop whose parts do not fit.

### 2.2 Month shares

Percent of the year's sales, average of 2023 to 2025, not seasonally adjusted, computed from official monthly sales (all sizes of store; class measured-adjacent).

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US shoe stores (R4-030) | 5.8 | 6.8 | 8.4 | 7.8 | 8.5 | 7.8 | 9.0 | 10.9 | 7.3 | 7.5 | 8.6 | 11.8 |
| US clothing stores (R4-031) | 6.1 | 6.5 | 8.0 | 7.9 | 8.6 | 8.0 | 8.3 | 8.7 | 7.6 | 8.2 | 9.8 | 12.4 |
| US women's clothing | 6.4 | 7.1 | 9.0 | 8.5 | 9.2 | 7.9 | 8.1 | 8.3 | 7.6 | 7.8 | 9.2 | 11.0 |
| US family clothing | 5.8 | 6.1 | 7.7 | 7.7 | 8.5 | 8.0 | 8.4 | 8.8 | 7.6 | 8.3 | 10.2 | 12.9 |
| US sporting goods | 6.5 | 6.4 | 8.2 | 7.7 | 8.4 | 8.8 | 8.8 | 9.4 | 7.7 | 7.8 | 8.5 | 11.8 |
| Canada shoe (R4-032) | 5.5 | 5.2 | 7.1 | 8.3 | 9.2 | 8.5 | 8.3 | 9.9 | 8.0 | 8.3 | 10.4 | 11.2 |
| Canada clothing (R4-033) | 5.9 | 5.8 | 7.2 | 7.6 | 8.5 | 8.3 | 8.1 | 8.9 | 8.3 | 8.7 | 10.7 | 12.1 |
| Canada sporting and hobby | 6.8 | 6.2 | 7.5 | 7.8 | 8.3 | 8.3 | 8.2 | 8.9 | 8.3 | 7.9 | 9.5 | 12.4 |

Rows sum to 100 within rounding. Chains dominate these totals. Boutiques that also sell gifts put 33% of the year in November and December, against 22% for clothing stores nationally (R4-026). A comfort or work-shoe shop is probably flatter; no data was found.

*Changes in the simulator:* fix seasons to the calendar, use the national row as the centre, and vary the August and December peaks by shop type.

### 2.3 Costs: which ones, how much, when

| Cost | United States | Canada | When it leaves the bank |
| --- | --- | --- | --- |
| Wages, no owner | 16-19% of sales (R4-003) | 17.2%, all sizes (R4-010) | every one or two weeks |
| Wage level | $15.85 an hour in Oklahoma in 2024 (R4-065) | C$18.00 median (R4-080) | |
| Rent and extras | target under 10-12% (R4-023); paid $12-21 a sq ft in Oklahoma (R4-024); strip centres ask $20.85 plus $2-10 (R4-056) | 71% of retailers rent (R4-074) | the 1st, plus one yearly settling-up |
| Card fees | 2.6% + 15c in store (R4-054) | 2.5% credit, 0.75% + 7c debit (R4-078) | taken before the deposit |
| Energy | $1.45-1.77 a sq ft in 2018 (R4-076) | not found | monthly |
| Insurance | $136 a month for the main policy, plus others (R4-077) | not found | monthly or yearly |
| Advertising | half of shops spend nothing; the rest $3,081 a year (R4-066) | not found | irregular |
| Shop software, accountant, repairs | not found with a source | not found | monthly; yearly peak at tax time |

- **Leases** average 3.2 years in Oklahoma: 10% month to month, 29% one year, 29% three, 23% five (R4-025). InvenTrust, a landlord, reported +10.9% on renewals and yearly steps above 3% (R4-075, not opened). No survey of percentage rent or guarantees on shop leases was found.
- **Card money is late and net.** Shopify pays US and Canadian shops after about three days, with Friday to Sunday in one payment, and can hold part of the takings after a risk review (R4-055). Till totals should never equal bank deposits.
- **Surprises on record:** duty bills weeks or months after the goods were sold (R4-064), a street closure that cut sales by 29% (R4-027), an extra bill from the landlord after a snowy winter (R4-056).
- **Staff loss:** US retail separations came to 45% of jobs in 2025, with peaks in January and August (R4-079). Independents report far longer stays (R4-065).

### 2.4 Sales tax

- **United States.** New York files yearly, quarterly or monthly by size, due 20 days after the period (R4-057). Four states exempt most clothing, and three exempt it below a price (R4-058). 18 states run a clothing tax holiday, most starting between Jul 31 and Aug 9 in 2026, often with a $100 cap per item (R4-059).
- **Canada.** Yearly filing up to C$1.5m of sales, quarterly to C$6m; tax paid to suppliers comes back in the same return (R4-060).
- **Is it spent?** Yes, sometimes. 24% of registered Canadian businesses had a late payment in 2007; the tax agency said firms short of cash pay suppliers and themselves first (R4-061, secondary). By value about 5% is late in a normal year (R4-062). No US figure and no retail figure was found.

*Our arithmetic:* at 7% tax, a $750k shop that files quarterly holds up to $13,000 or more of the state's money, about a third of its median cash. An owner who reads the bank balance as profit will overspend just before the due date.

### 2.5 Cash and credit

- **Cash days** (R4-039): 10, 19 and 45 at the quartiles. In dollars $2,800, $9,500 and $33,800, but those firms are smaller than our shops, so scale by days.
- **Canada has no days-of-cash figure.** In the third quarter of 2026, 77% of retailers said they had enough for three months and 7% did not (R4-084).
- **Debt, all US retail** (R4-040): none 21%, up to $50k 24%, $50k-250k 35%, over $250k 21%. Oklahoma shops owe far less: 42% to 44% none, median $10,000 among debtors (R4-028).
- **Price of credit:** US bank loans near 7% (R4-083); Canadian lines 11% and cards 19% in 2023 (R4-082); cash advances 94% (R4-063).
- **Limits:** consultants say lenders advance 50% to 70% of stock value (R4-067); borrowers use about 40% of their lines (R4-083).
- **Seasonal low point:** no measurement found. Our inference: stock for August and for the holidays is paid for in July to October, before the sales, so cash is tightest around July and September-October, and again in February when spring goods land after the weakest months.

*Changes in the simulator:* start with cash in days, not dollars. Give a line of credit to 30% to 40% of shops. Let the owner add money. Keep cash advances as a rare and costly act.

### 2.6 Paying suppliers

- Terms from main suppliers averaged 25 days in 1998 across all trades; 31% offered an early-payment discount, and firms took 57% of those offered (R4-047). See lane R3 for current shoe and clothing terms.
- US retailers average 7.5 days late, moving between 4.9 and 9.95 days by month; about 21% of what they owe is past due, most by under 30 days (R4-049).
- A late charge exists on paper for over 70% of firms, about 1.2% a month (R4-048).
- **Who is paid first:** no retail survey found. The Canadian tax agency's account puts suppliers and owner ahead of the tax agency (R4-061); a Canadian focus-group report puts living costs first, then costs of staying open, then sales tax, then income tax (canada.ca, 2017, qualitative).

*Changes in the simulator:* replace the exact due day with a draw: about 80% on time, 14% up to 30 days late, 6% later, worse when cash is low and in the first year.

### 2.7 Closing down

| Yearly chance of closing | Age 1 | 2 | 3 | 4 | 5 | 6-10 | 11-15 | 16-20 | 26+ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US shoe firms (R4-037) | 19% | 16% | 14% | 10% | 12% | 9% | 8% | 7% | 6% |
| US clothing firms (R4-038) | 21% | 16% | 14% | 13% | 12% | 10% | | 7% | 6% |

- Size protects: clothing firms with 1-4 staff close at 14% a year, 5-9 at 6% to 7%, 10-19 at 4% (R4-038).
- Canada, all industries: 63% of firms starting with 1-4 staff reach year five and 45% year ten (R4-085). No shoe or clothing split.
- Reasons in US retail, 2017: sold 34%, low cash or sales 28%, retired 22%, illness or death about 5% (R4-068, computed; several answers allowed).
- 53% of US retail owners are 55 or older (R4-070).
- The number of small US shoe firms fell from 3,304 to 1,891 between 2008 and 2023 (R4-006).

*Changes in the simulator:* closing needs at least three doors: out of money, retirement (including letting a lease end), and sale to a new owner, which keeps the shop but may change its records.

### 2.8 Owner pay and hours

- Hours, US retail owners: none 12%, under 20 16%, 20-39 14%, 40 15%, 41-59 26%, 60 or more 17% (R4-069).
- Pay: hardware-store owners $64,321 and 50 hours a week in 2017 (R4-050, neighbouring trade, larger shops). Sole owners in clothing averaged $48,000 of sales; 38% made any profit, and those made $18,800 (R4-051).
- 72% of retail owners manage daily operations and 40% do the work of serving or producing (R4-069 data).

### 2.9 Stock: cost of holding, ageing, markdowns

- **Turn** is the best number available (R4-035, R4-036). It covers chains; independents are probably slower. Range to use: 1.5 to 3.0 for shoes, 2.0 to 4.0 for clothing.
- **Cost of holding, from parts** (our estimate): money 7% to 11% a year, or 19% on a card (R4-082, R4-083); insurance and handling 1% to 3%; loss of value by product type. Space costs nothing extra until the shop is full, then a lot, so model a limit and not a rate.
- **Markdowns:** at one national chain 43% of coats sold at full price and 45% at 40% to 80% of it (R4-086). Managers in a 2018 survey guessed 60% of clothing sells at full price (R4-087). A shoe consultant budgets 10% of sales (R4-067). None of these is an independent.
- **Overbuying costs profit.** In the coat study 5% fewer units gave 4.5% more profit (R4-086, model result).
- **Year end:** US stock is not an expense until sold, marked down in public or given away (R4-089). Giving it away saves most small shops only about the tax on its cost (R4-090).

### 2.10 Two or three shops

- Under $1m of sales nearly every shoe firm has one store. At $2.5m to $5m the average is about 1.6 (R4-007, measured). Trade-body members average 2.5 (R4-094).
- How stock and cash are shared between shops: nothing measured. Fleet Feet's public stock guide has a section on store-to-store transfers, so it is routine there (practice; no numbers).

### 2.11 Things the question list did not ask

- **Till system as a data limit.** Square and Shopify run over two thirds of the Oklahoma shops (State of Retail 2025).
- **Family labour.** Couples own 29% of retail firms and run 15% equally (R4-070), so some hours never appear in payroll.
- **Bought and inherited shops.** 34% of owners bought and 15% inherited or were given the business (R4-070). Old stock and old records come with it.
- **Supplier concentration of cost shocks.** 86% of US retailers buy something from abroad and 35% more than half (R4-046).

## 3. What contradicts what

- **How many retailers lose money:** 43% (R4-045, 2025, convenience sample) against 24% (R4-072, 2017, mandatory survey). Different years and definitions. Use both as a bad and a good year.
- **How much they owe:** national retail owes $100k or more in four cases out of ten (R4-040); Oklahoma debtors owe $10,000 at the median (R4-028). National figures include much bigger retailers.
- **Holiday share:** owners say 33%, national data say 20% to 22% (R4-026). Gift-heavy boutiques may really be higher; owners may also overstate.
- **Payroll share:** 16% to 19% from official records (R4-003) against 22% to 26% from a consultant (R4-022). The second includes benefits and probably the owner.
- **Expense ratio:** 38% for all shoe stores (R4-011) against 40% to 45% for independents (R4-020). Compatible: small shops lack scale.
- **Staff turnover:** 45% a year in all retail (R4-079) against 4.5 years of average stay in Oklahoma shops (R4-065).
- **Profit in Canada:** 10.7% operating profit for shoe retailers (R4-010) looks high next to 3% to 7% in the US. It includes chains, and may include unincorporated owners whose pay is not counted as a cost (not checked).
- **Audit statement not fully supported:** "stock costs nothing to hold" is a real fault, but a flat 20% to 30% holding rate has no evidence behind it either (R4-088). A flat rate would push the simulator to under-stock core shoes.
- **Audit statement needing care:** "bills are paid on the exact due day" is wrong, but so would be chronic lateness. About 86% of purchase value is paid on time (R4-048).

## 4. What was not found

| Open question | Smallest real observation that would settle it |
| --- | --- |
| Current shoe-store benchmarks: turn, markdown share, sales per sq ft, owner pay | One copy of the National Shoe Retailers Association's Business Performance Report, bought or lent by a member |
| Share of stock older than 6 and 12 months | An on-hand export with last-received dates from three shoe shops and three boutiques |
| Markdown dollars and full-price share at independents | One year of sale lines with list and sold price from the same shops |
| Styles, sizes, brands and pairs per shop; stock-room share of the floor | The same export plus a floor sketch |
| How cash moves over a year and its low point | Twelve monthly bank balances from three shops, one of them Canadian |
| Which bill is paid first, and how late to shoe and clothing suppliers | An aged list of unpaid bills from one shop, and a 15-minute talk with its bookkeeper |
| Whether collected sales tax gets spent in the US | One question to five shop accountants |
| Monthly cost of software, accountant and repairs | One year of a shop's profit-and-loss detail |
| Share of leases with a personal guarantee or percentage rent | Lease summaries from ten shops, or one tenant-side broker |
| Cash days, energy, insurance and debit share in Canada; closures by trade | One Canadian shop's accounts; a custom Statistics Canada table for closures |
| How two-store owners share stock and cash | A transfer log and one owner interview |

## 5. Search log

All searches on Dec 31, 2026. Terms are shortened.

| Topic searched | What turned up |
| --- | --- |
| NSRA Business Performance Report, shoe benchmarks | Paywalled. 1999 figures via a Michigan trade body; opening lines of the 2006 edition; member profile seen only in search summaries. NSRA shop page and Vertical IQ refused access (403) |
| Retail Owners Institute, Management One, RMA, BizMiner, IBISWorld | Benchmarks behind logins or paywalls; not registered |
| Census retail, business size, business dynamics, nonemployers | Files downloaded and computed: the core of this lane |
| Statistics Canada annual and monthly retail; Canadian Industry Statistics | Tables downloaded; most industry pages returned errors |
| Census owner survey (closing reasons, hours, income) | The online data service now needs a key, which would mean signing up; the public bulk files held the same numbers |
| Running, boutique and franchise documents | Fleet Feet and Mainstream Boutique sales tables found; no boutique franchise publishes full expenses. Running trade reports give growth only |
| Oklahoma independent shops, State of Retail 2022-2025 | The best survey of independents found. A Massachusetts equivalent was blocked (403) |
| IRS tax statistics, clothing | Sole-owner table with rent and wages. For companies by asset size only all-industry files were found |
| Small-business cash buffer | JPMorgan Chase Institute report opened; retail bars read by eye and checked at high zoom |
| Federal Reserve small-business credit survey | Three 2026 reports opened. The retail bars have no underlying table |
| Who is paid late, order of bills | Creditsafe opened; Dun & Bradstreet refused (403); Xero and QuickBooks give all-industry averages only; no retail order-of-payment survey |
| Merchant cash advance cost | No regulator average found; one lender's 150 contracts in Maryland testimony |
| Collected sales tax spent | US: only law-firm claims. Canada: tax-agency analysis through the press, plus the tax-gap report. A 2024 filing study sits behind an archive notice page and was not reached |
| Lease terms, guarantees, percentage rent | Definitions only; no frequencies. Canadian rent-rise survey found |
| Energy and insurance | US energy survey and one broker's prices; nothing Canadian |
| Card fees, payout delay, reserves | Vendor pages opened; no data on how often money is held |
| Stock holding cost | Vendor explainers with invented examples; no study of shoe or clothing shops |
| Aged stock at independents | Nothing usable. One vendor blog claims 20-30% dead stock in fashion with no method; not recorded as a claim |
| Markdown share | One study of coats at a chain, one opinion survey; nothing for independents |
| Year-end tax and donation | IRS guide and two accounting-firm notes; nothing on how often shoe shops use them |
| Job turnover and wages | US labour bureau site refused automated reading (403); same series read from the St. Louis Fed. Canadian Job Bank opened |
| Canadian survival, cash and credit | Government reports opened; no retail or clothing split for survival |
| Pairs, floor area, staff at real shops | A few trade profiles; two local papers refused access |
| Seasonal cash low point | Lender blogs only |
| Two-store owners | Vendor how-to pages only |
