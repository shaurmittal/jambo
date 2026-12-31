# R5: what an independent shop's records really look like

Research lane R5, Dec 31, 2026. 100 claims are in `R5-pos-exports-and-records.jsonl` and are cited here as (R5-001).

**How strong this is.** 55 claims are `practice` (a help page, an API reference, a migration guide: what the system does). 36 are `anecdote` (a forum post: it can happen, not how often). 5 are `measured-adjacent` and 4 are `retailer-estimate`. **None is `measured`.** No source gives a rate of any record fault in independent shoe or clothing shops. So this lane settles the *shape* of the records and the *kinds* of fault. It does not settle how often each fault happens. Every fault rate in the simulator that rests on this lane is an engineering assumption and should be swept over a wide range, not set to one value.

Words used here:

- **POS**: point of sale, the till and its software.
- **Export**: a file the owner downloads from the POS, usually CSV (a plain table that opens in Excel).
- **SKU**: a shop's item number. In shoe systems it often means one style in one colour; in Shopify and Square it means one size.
- **Snapshot**: stock as it is now. **Movement log**: each change to stock, with a date.
- **Misc sale**: a line with a typed price and no product behind it.
- **PO**: purchase order.

## 1. Summary

The findings that most change a design decision:

1. **A size swap can show up as two sales.** When a Shopify order is edited, the item taken off stays in the orders file at full quantity, unmarked. The wrong size then looks like demand (R5-059, anecdote, four threads over three years). One merchant's books were overstated for a year because of it (R5-060).
2. **The usual sales file does not say when a return happened or which pair came back.** Shopify gives one refunded amount per order. The date is in a second file and the item is in neither (R5-002, practice).
3. **A refund and a restock are separate acts.** Money can go back with no stock change, and the till may not know which item it was (R5-013, practice; R5-070, anecdote).
4. **Stock files are undated snapshots, and movement history is short or missing.** Shopify shows 180 days per item, 90 before that; Square exports history only on paid plans, since about 2025 (R5-005, R5-008, R5-067, practice; R5-068, anecdote).
5. **Past stock can be exported from some systems, but it leaves out items archived since,** and shows today's names. The dead stock an owner most needs to learn from is what goes missing (R5-018, R5-019, practice).
6. **Changing systems usually cuts off the sales history.** Products, today's quantities, customers and vendors move. Sales, POs and receipts do not (R5-015, R5-030, R5-025, practice).
7. **The software company can force the change.** QuickBooks Desktop POS lost its connected services on Oct 3, 2023, and Stocky closed on Aug 31, 2026. A shop using either has a break on a known date (R5-029, R5-025, practice).
8. **"SKU" does not mean one thing.** In RICS, a shoe-shop system, it is a style and size is a grid cell. In Shopify and Square it is one size. The importer must work out the grain (R5-031, practice; R5-083, retailer-estimate).
9. **Width is missing unless the system was built for shoes.** Lightspeed's built-in sets are colour, size, and colour with size. Clover's mapped file has no size column (R5-081, R5-057, practice). RICS, Counterpoint and Runit have a second axis or a width field (R5-031, R5-082, practice).
10. **Misc sales are built into all four tills whose help was read on this point, and seem to gather on new goods not yet entered.** The first days of a season then look slower than they were (R5-011, R5-017, R5-077, practice; R5-043, anecdote). No rate exists.
11. **Negative stock is normal and explainable.** It comes from selling before receiving, or ringing a similar item. The next delivery clears it silently, and the evidence goes with it (R5-020, R5-021, practice).
12. **The receipt date is when someone pressed the button, not when the box came,** and in Lightspeed it can be edited (R5-044, R5-024, practice).
13. **POs may not exist at all.** A shop can order in each supplier's own way and add stock by hand (R5-045, anecdote; R5-033, practice).
14. **Two honest files from one shop disagree by design,** and Square's times follow the computer that made the export, not the shop (R5-064, practice; R5-065, R5-061, anecdote).
15. **Cost is usually missing from the sales file, and past cost is rewritten.** Shopify's and Square's sales files have no cost. Lightspeed changed its average-cost rules in 2025 (R5-003, R5-016, R5-022, practice).
16. **The books hold daily totals, not items, and often know nothing about stock** (R5-024, practice; R5-088, R5-089, anecdote). They cannot repair the POS file. They can only check its total.
17. **Archiving looks like theft.** In Lightspeed, archiving an item sets its stock to zero in every shop with no sale (R5-050, practice).

## 2. Findings by question

### Question 1: sales exports

**Shopify orders CSV** (R5-001 to R5-004, practice). One row per item sold. Order-level fields appear only on the first row of each order.

| Group | Columns as documented |
| --- | --- |
| Order | Name, Id, Created at, Paid at, Fulfilled at, Cancelled at, Financial Status, Fulfillment Status, Source, Tags, Notes, Note Attributes, Risk Level |
| Money | Currency, Subtotal, Shipping, Taxes, Total, Discount Code, Discount Amount, Refunded Amount, Outstanding Balance, Tax # Name, Tax # Value, Payment Method, Payment Reference, Payment References, Payment ID, Payment terms, Next payment due at, Checkout fees |
| Line | Lineitem quantity, Lineitem name, Lineitem price, Lineitem compare at price, Lineitem sku, Lineitem discount, Lineitem taxable, Lineitem requires shipping, Lineitem fulfillment status, Vendor |
| Till | Employee, Location, Device ID |
| Customer | Email, Phone, Accepts Marketing, Billing and Shipping name, street, city, zip, province, country, phone |

Not there: cost, size and colour as their own columns, barcode, refund date, returned item, reason for a markdown.

**Shopify transaction history CSV** (R5-002, R5-062, practice): Order, Name, Payment Method, Kind, Gateway, Created At, Status, Amount, Currency, Card Type. This is where refund dates are.

**Lightspeed Retail, R-Series** (R5-014, practice; listed by another vendor's help page). An owner asked for "my sales" can send any of these:

| File | Columns |
| --- | --- |
| Lines | ID, Date, Description, Qty, Retail, Subtotal, Discount, Tax, Customer, Source |
| Totals | ID, Subtotal, Fees, Discounts, Tax, Total Tax, Total, Tips, Cost, Profit, Margin, Date, Customer, Source |
| All transactions | ID, Completed, Cancelled, Voided, Total, Date, Register, Shop, Employee, Customer, Source |

The lines file names the item in words only. The totals file has cost but no items. Employee and shop are only in the third.

**Square** (R5-040, R5-066, anecdote: headers copied out by one seller; R5-016, practice: Square publishes no column list, and headers vary by account and region).

| File | Columns |
| --- | --- |
| Items (one row per line) | Date, Time, Time Zone, Category, Item, Qty, Price Point Name, SKU, Modifiers Applied, Gross Sales, Discounts, Net Sales, Tax, Transaction ID, Payment ID, Device Name, Notes, Details, Event Type, Location, Dining Option, Customer ID, Customer Name, Customer Reference ID, Unit, Count, GTIN, Itemization Type, Commission, Employee, Fulfillment Note, Channel, Token |
| Transactions (one row per sale, about 53) | the money and customer fields above, plus Service Charges, Gift Card Sales, Tip, Partial Refunds, Total Collected, Card, Cash, Other Tender, Tender Note, Fees, Net Total, Card Brand, Staff Name, Staff ID, Deposit ID, Deposit Date, Refund Reason, Discount Name, Transaction Status, Unattributed Tips |
| Summary (one row per item) | Item Name, Item Variation, SKU, Category, Items Sold, Gross Sales, Items Refunded, Refunds, Discounts & Comps, Net Sales, Tax, Unit, Units Sold, Units Refunded, GTIN |

Size sits in "Price Point Name". Refunds are their own rows, marked in "Event Type". The summary can add together different items that share a name: one shop saw 400 sold where the detail file showed 3 or 4 (R5-053, anecdote).

**RICS** (R5-035, R5-036, practice). Tickets have created, ticket, voided and modified dates, and belong to a batch with a start and close date. There are 17 ticket types, including employee sale, layaway, special-order deposit and house-charge payment.

**Getting the file** (R5-063, practice). Shopify downloads up to 50 orders directly and emails anything larger. A file with exactly 50 orders is probably one page, not the history.

*What this changes.* The simulator should write a sales file in one named system's shape, not one ideal table. Three shapes cover most cases: Shopify (line rows with blank order fields), Square (line rows with refund rows) and Lightspeed (three files, each missing something).

### Question 2: returns, exchanges, voids and edits

| System | How a return is kept | Claim |
| --- | --- | --- |
| Shopify | A refund object linked to the order, with a choice of restocking or not. In the CSV, one undated amount | R5-002, R5-013 (practice) |
| Lightspeed X-Series | A new sale with negative quantities, linked to the old one, dated the day of return | R5-048 (practice) |
| Lightspeed R-Series | Returned and new items on one sale. No-receipt refunds are off by default, or go to store credit | R5-047 (practice) |
| Square | A row with Event Type "Refund". A typed amount changes no stock | R5-040, R5-070 (anecdote) |
| RICS | A return line with a return code and a sellable yes/no flag | R5-034 (practice) |

- **Edits** (R5-059, anecdote). See finding 1. A usable check is that the line totals add up to more than the order total.
- **Voids** (R5-048, practice). In X-Series a void restocks the goods and deletes the payments. A day's total can fall after it was exported.
- **Returns with no trace of a sale** (R5-046, anecdote). Shops without a way to take a return paid cash from the till and fixed stock by hand, or did nothing. One outdoor-brand shop took back goods bought at other shops several times a day.
- **Size swaps may leave no record** (R5-075, anecdote plus our inference). Exchanges on Shopify's till need the paid plan. If staff just swap the pair, one size is one short, the other one over, and the total is right.
- **Units sold is often gross of returns** (R5-071, anecdote). Square's "Items Sold" does not subtract them.
- **Damaged returns can write a second decrease line** without changing the count (R5-074, anecdote), so movement lines may not add up to the stock figure.

### Question 3: custom, quick and misc sales

- All four systems read on this point have one: Shopify custom sale (R5-011), Lightspeed Misc (R5-017), Square custom amount (R5-042), a dress-shop system's NOSTYLE (R5-077).
- **Why staff use them:** the item is not entered yet (R5-043), staff type a price instead of finding the item (R5-042), or a discount is easier that way (thread 302415, unresolved, not used as evidence).
- **How it reads in a file:** an empty SKU, sometimes a typed name, always a price (R5-076, anecdote).
- **Some are fixed later.** NOSTYLE lines may be changed to the right style afterwards (R5-077, practice), so an already exported sale can change product.
- **Not always a person's doing.** Some Square baskets rung item by item came out as one "Custom Amount" line (R5-054, anecdote).
- **The extreme case** is a shop with one item per department and typed prices (R5-072, anecdote).
- **How common:** not found. The nearest is 47 products in one quarter at one consignment shop, with no total to divide by (R5-043).

*What this changes.* A misc sale should take a real pair off the shelf and none off the record. The rate should be higher in the days after a delivery, in busy hours and for some staff, with a wide range on the level.

### Question 4: stock history, past stock, negatives and counts

| System | What is kept | Limit | Claim |
| --- | --- | --- | --- |
| Shopify, on screen | Changes per variant with a reason | 180 days (90 before) | R5-005, practice |
| Shopify inventory CSV | Handle, Title, option names and values, SKU, Location, Bin name, Incoming, Unavailable, Committed, Available, On hand | Now only, no date column | R5-008, practice |
| Square inventory history | Date & Time, Item Name, Variation Name, GTIN, SKU, Vendor, Total Cost, Location, Adjustment Type, quantity | Paid plans; export since about 2025 | R5-067, practice; R5-068, anecdote |
| Lightspeed asset history | System ID, Description, Category, Brand, Vendor, UPC, EAN, Quantity on Hand, Total Cost | One date per file | R5-018, practice |
| Lightspeed Analytics | Past stock | Leaves out archived items unless asked; today's names | R5-019, practice |
| RICS | 18 kinds of movement | Not stated | R5-033, practice |

- **Negatives.** On by default and not removable in newer Lightspeed accounts (R5-020). Optional in Shopify (R5-010). A report ties each negative to the sale that caused it (R5-085). All practice.
- **Silent repair.** Receiving more units clears a negative (R5-021, practice).
- **Counts reset, they do not adjust.** Square's count overrides everything before it (R5-069). Lightspeed's changes only the items counted, so missed items keep the old figure (R5-023). Both practice.
- **Reasons are optional.** Shopify writes "Manually adjusted" when none is picked (R5-007). Stock set by an app has no useful reason (R5-097). Both practice.
- **Blank, 0 and 1 may all mean "not tracked"** (R5-073, anecdote).
- **Display and window pairs.** No system read here has a state for them. Shopify's nearest is "safety stock" or "other" within unavailable (R5-007).

### Question 5: products and identifiers

- **Up to six codes for one item** in Lightspeed: system ID, UPC, EAN, custom SKU, manufacturer SKU, vendor ID (R5-084, practice). Invoice, till and export may each use a different one.
- **The true key can be hidden.** In RICS each size and width has an internal ID the shop never sees (R5-032, practice).
- **Item numbers are not stable.** In Shopify, editing a size label deletes the size's internal ID and makes a new one (R5-009, practice). Changing "9.5" to "9 1/2" can cut that size's history.
- **Duplicates** come from making a new item on a PO instead of finding the old one, and from linked wholesale marketplaces (R5-051, anecdote). The tell-tale is a pair of items: one has all the receipts and rises, the other has all the sales and goes negative.
- **Merging loses history** on Shopify, by two merchants' reports (R5-052, anecdote).
- **Archiving zeroes stock** in Lightspeed (R5-050, practice).
- **Size may live only in the item's name** (R5-080, anecdote; R5-057, practice).
- **Codes get cut or rounded.** Style codes over 20 characters are cut in one dress-shop system (R5-079). Excel drops leading zeros and turns barcodes into 7.03E+11 for good (R5-086). Both practice. Shops leaving QuickBooks POS found barcodes that would not scan (R5-028, anecdote).
- **Size range.** A former shoe retailer's example is ten sizes in two widths, 20 cells per colour (R5-083, retailer-estimate).

Re-used item numbers (the same code for a new style next year): the mechanism is easy to imagine, but no source was found. Treat it as unproven.

### Question 6: purchasing

- **Receiving is a manual act.** Lightspeed adds stock only when someone checks the order in. If a unit sells first it is marked received (R5-044, practice). "Receive all" makes it easy to accept a short shipment as full (our reading).
- **Receiving without a PO** is a normal path: RICS has a movement type for it (R5-033, practice), and a record shop with dozens of distributors works that way (R5-045, anecdote).
- **Part deliveries.** Stocky's order file has first and last item received dates (R5-099, anecdote). Its export can split one order line into a delivered and an undelivered row (R5-026, anecdote).
- **Vendor names do not match.** Shopify has one free-text Vendor per product, used for the brand (R5-009, R5-098, practice). An invoice from a distributor carries a name that is not in the product file. Lightspeed's QuickBooks file leaves vendor names off POs altogether (R5-024, practice).
- **Blank cost is not zero cost** (R5-099, anecdote).
- **Faulty goods** leave through eight different doors in RICS, from return to supplier to sold to the owner (R5-034, practice).
- **Not found:** the share of shops that use POs, the share of small accounts that get paper or PDF invoices, or whether EDI (electronic orders and invoices) is offered to shops this small.

### Question 7: cost and margin

- Shopify's orders file has no cost (R5-003). Square's item file has no past cost (R5-016). Lightspeed has cost on sale totals, not on lines (R5-014). All practice.
- Lightspeed changed its average-cost method in 2025: vendor returns now move it, linked refunds do not, and goods sold at no stock get an estimated cost (R5-022, practice). Margin before and after is not like for like.
- Changing stock directly harms cost figures (R5-097, practice).

*What this changes.* Cost should be a field of today's product file that is sometimes blank, and past margin should not be exactly knowable.

### Question 8: migrations and gaps

| From | What comes across | What is lost | Claim |
| --- | --- | --- | --- |
| QuickBooks Desktop POS to Shopify | Products with quantities, customers, vendors | Receipts, vouchers, POs, orders | R5-030, practice |
| Lightspeed to Workstand | Not checked in full | Past sales, work orders, serials, gift cards | R5-015, practice |
| Stocky to Shopify | Orders only as new drafts | Status, received quantity, supplier link, stocktakes, suppliers | R5-025, practice |
| Clover to Shopify | Items | Sizes may fail to import; orders are a separate job | R5-058, practice |
| Paper to a dress-shop system | Stock, customers, open balances | History stays in paper folders | R5-078, practice |

- **Made-up first-day sales.** The dress-shop vendor tells shops to enter old balances as sales of a style called BF (R5-078, practice).
- **Old goods come back with no sale on file** (R5-028, anecdote).
- **The old program may still open.** QuickBooks POS stays readable (R5-029, practice), so a founder-run audit can ask for it.
- **How often shops switch.** Mean system age was 8 years in 2011, with 11% planning a change within six months (R5-037, measured-adjacent, old). One shoe retailer had about four systems in six years (R5-094, anecdote).
- **Two systems.** Web shop and till from different companies: two item lists and a delay, or stock typed in at night (R5-055, anecdote, weak).
- **Several locations.** Shopify's stock file can put each shop in its own column (R5-008). Lightspeed X-Series puts the shop's name in the column header (R5-057). Both practice.

### Question 9: how digital shops are

| Source | Finding | Why it is only a guide |
| --- | --- | --- |
| Leisure Trends, 2011 (R5-037) | 88.7% of 319 specialty sports shops had a POS; 97% of running shops | Old; self-selected; read second-hand |
| CSI Works, 2025 (R5-038) | 42.1% of 318 independents on an old cash register | No shoe or clothing shops; seller of POS software; every count is even, which is odd |
| Wasp, 2014 (R5-039) | 46% of small firms track no stock or do it by hand | All industries; seller of stock software |

All measured-adjacent. A sensible reading: most shoe shops have a POS, some record departments only, and a few have no item data. No current figure exists for any of the three. **No market-share figure for which system independent shoe or clothing shops use was found.** RICS, Runit, Counterpoint, Celerant and Retail Pro all sell to shoe shops, but none gives a checkable count of small ones.

Having a system is not using it. The shoe-trade consultant says many shops use it to ring sales, look up stock and print reports (R5-093, retailer-estimate). Expect fields not needed to ring a sale to be blank.

### Question 10: the books

- Lightspeed's file to QuickBooks sends daily totals with no items or vendor names (R5-024, practice). RICS is said to do the same, from closed batches (R5-095, secondary).
- A bookkeeper moving Square data by hand gets sales and nothing on purchases, stock or cost of goods (R5-088, anecdote).
- Purchases may be booked as expense and corrected once a year after a count. Such books are right for the year and wrong for each month (R5-089, anecdote).
- The link itself can change. Square's new QuickBooks app dropped daily summaries in August 2025 (R5-087, anecdote).
- 16% of small firms share figures with their accountant on paper, 32% by emailed statement, 37% have bank and books fully linked (R5-056, measured-adjacent, all industries).
- Three in four accounting staff had reopened closed books (R5-091, measured-adjacent, larger firms).
- A shoe-trade consultant lists irregular entry and switching between cash and accrual, in a made-up example (R5-090, retailer-estimate, low confidence).

### Question 11: complaints in owners' own words

All anecdote. Each shows that a thing happens, not how often.

| Complaint | Source |
| --- | --- |
| "there is no way in the csv to differentiate what is the removed items" | R5-059 |
| "I literally spent about 30 hours this past week trying to figure out why our entire 2024 Shopify account was out of balance" | R5-060 |
| "I have to do a payout, or remove money from the till rather than do a proper return or exchange" | R5-046 |
| "The business owner often creates duplicates of items when she makes purchase orders." | R5-051 |
| "consignment vendors with products sold off the floor before they could get on the website" | R5-043 |

### Question 12: timing and order of arrival

| Event | When it shows in the record | Claim |
| --- | --- | --- |
| Delivery | When checked in; date can be edited | R5-044, R5-024 (practice) |
| Return | Shopify, 2024: the day it is approved, before goods or money | R5-049 (anecdote) |
| Void | Any time after; removes an earlier day's payments | R5-048 (practice) |
| Sale in RICS | In a batch; unclosed batches must be asked for specially | R5-035 (practice) |
| Sale on account | Goods leave stock before money comes | R5-096 (practice) |
| Late-evening sale in Square | May fall on the next day if exported from another time zone | R5-061 (anecdote) |
| Card takings | In the bank net of fees, on a later deposit date | R5-066 (anecdote) |
| After an outage | Orders catch up late | R5-100 (anecdote, weak) |

An app linked to Shopify sees only 60 days of orders unless given a wider permission (R5-012, practice). A pull can also come back short with no error (R5-027, anecdote).

### Things found that nobody asked about

1. **The meaning of a column can change in mid-history.** Shopify's returns in 2024 (R5-049), Lightspeed's cost rules in 2025 (R5-022), Square's QuickBooks link in 2025 (R5-087). The simulator should be able to change a definition on a date with no note in the file.
2. **The price plan decides which records exist.** Exchanges need Shopify's paid till plan (R5-075), and stock history needs Square's paid plan (R5-067). Missing data goes with smaller, tighter shops, so it is not random.
3. **The act of exporting changes the data.** The computer's time zone (R5-061), the 50-order page (R5-063) and a pass through Excel (R5-086).
4. **Mismates.** A left and right of different sizes boxed as a pair (R5-092, retailer-estimate). The record says one pair in each of two sizes. Neither can be sold.
5. **Loading a file twice doubles the stock** in one dress-shop system (R5-079, practice).
6. **Accountants can hide a data fault** with a balancing entry (R5-060, anecdote).

### What a file import will meet first

This order is our judgement, based on where each fault sits in the path of a first upload. It is not measured.

| Order | Mess | Why so early | Claims |
| --- | --- | --- | --- |
| 1 | The wrong file, or one of several "sales" files | Happens before any row is read | R5-014, R5-041, R5-053, R5-063 |
| 2 | Column names that match no published list | Square publishes none | R5-016 |
| 3 | Order totals only on the first row | Every multi-item Shopify order | R5-001 |
| 4 | Size inside a name or an oddly named column | Every row | R5-040, R5-057, R5-080 |
| 5 | Barcodes broken by Excel | If anyone opened and saved the file | R5-086 |
| 6 | Lines with no SKU | Misc sales and unset items look alike | R5-076 |
| 7 | Refunds with no date or item | Every refund in a Shopify file | R5-002 |
| 8 | Sales of items missing from the product file | Archived styles | R5-019, R5-050 |
| 9 | A stock file with no date on it | Every Shopify stock file | R5-008 |
| 10 | History that starts on a migration day | Any shop that switched | R5-015, R5-030 |

## 3. What contradicts what

**Sources that disagree**

- **How many shops have no POS.** 42.1% on old registers (R5-038) against 88.7% to 97% with a POS (R5-037). Different trades, 14 years apart, both with a sponsor or sample problem. For shoe shops the second is closer. Do not use 42%.
- **How long a shop keeps a system.** An 8-year mean (R5-037) against four systems in six years (R5-094). A survey against one unhappy poster: use the survey for the middle and the post for the tail.
- **Square's time zone.** Three staff replies say the device's zone. An older staff reply seen in search results says CSV files are in UTC. That page was not opened. Treat the zone as unknown until checked.
- **Whether Square marks returns.** The transactions and item files do (R5-040). The orders file does not (R5-041). Both are right: they are different files.
- **"Shopify keeps X days of history."** Pages and posts say 90 or 180. The limit was changed (R5-005, R5-006). A separate report goes further back.
- **What "SKU" counts.** A style in RICS and in shoe-trade talk (R5-031, R5-083), one size in Shopify and Square.

**Audit statements, against this evidence**

| Audit statement | This lane's evidence |
| --- | --- |
| Records are wrong inside a perfectly tidy file: no misc key, duplicate codes, system change or missing history | Supported. All four exist (R5-011, R5-051, R5-030, R5-005). The audits missed at least five more: edited orders that keep removed lines, undated refunds, archived items dropping out, definitions that change on a date, and the export step itself |
| Shoes come in 7 whole sizes with no half sizes or widths | Supported as a fault: 10 sizes and 2 widths in a trade example (R5-083), and shoe systems carry a second axis (R5-031, R5-082). But many general systems do not *record* width, so the shop can have widths while the file does not (R5-081) |
| Wrong stock records barely change sales | Not tested here. This lane shows how records go wrong, not what it costs. No claim either way |
| Returns of 0% to 40% look like an online figure | Not tested here. This lane adds that the recorded rate differs from the true one: some returns leave no sales record (R5-046) and some returned goods were never sold by this shop |
| Misc sales, as a rate | No support for any figure. A percentage in an audit or a config should be labelled a guess |

## 4. What was not found

| Open question | Smallest real observation that would settle it |
| --- | --- |
| Share of lines rung as misc | One year of line-level export from three shops; count lines with no SKU, by day since last delivery |
| How often removed lines appear in a Shopify file today | One test order, edited and exported. Fifteen minutes |
| Share of items negative, duplicate or without cost | One product and stock export from each of three to five shops |
| Which system independent shoe shops use | Ask 30 shops one question, or look at 30 tills |
| Share that use POs, and that receive on the day | Five owners: "show me your last three deliveries in the system", then compare with the packing slips |
| Paper, PDF or electronic invoices | One week of incoming invoices at two shops |
| Whether width is recorded | The size column of one shoe shop's product file |
| Time zone of Shopify's `Created at` | One export with a sale at a known time |
| Re-used item numbers | One RICS or Counterpoint shop's product file across two years |
| How late and on what basis the books are kept | Five owners: "what is the last month your bookkeeper closed?" |
| RICS, Heartland, Celerant, Retail Pro and Runit export layouts | One export from each, or a call with one owner on each |
| How often an even size swap goes unrecorded | One afternoon watching a till |
| Canadian differences | No Canadian source describes shop records. One Canadian file would show the sales-tax columns |

## 5. Search log

All searches and pages: Dec 31, 2026. Queries are given by theme; wording was varied.

| Looked for | Result |
| --- | --- |
| Shopify export, stock history, refund and custom-sale help pages | Good. The site slows down after about five quick requests, so some pages were read through a text-fetch tool |
| Shopify removed or edited order lines in CSV | Very good: four threads opened, 2021 to 2024 |
| Shopify export against report, time zones | Two threads and one help page. One further thread ("doesn't match analytics even after adjusting") gave a 404 |
| Stocky shutdown and export | Good: help page and a long builder thread |
| Lightspeed R-Series help centre | Good. Most evidence on negatives, counts, archiving |
| Lightspeed X-Series help centre | Blocked (403). Its API pages opened |
| Square help and community | Help pages only through text fetch. Community good. No official column list |
| Clover | Community site would not load. Shopify's migration guide used instead |
| QuickBooks Desktop POS ending | Good: Intuit, Shopify, one long thread, one training blog |
| RICS | API reference opened and very useful. No help centre, export layout or customer count found |
| Heartland Retail (Springboard) | Blocked. Only article titles seen, about joining single items into size grids. Not used as evidence |
| Celerant, Retail Pro, Runit, Counterpoint | Counterpoint mobile help and a Runit article opened. Celerant and Retail Pro: reviews and marketing only, nothing on exports. A Retail Pro barcode page gave a 404 |
| Bridal and dress-shop systems | A lucky find: one vendor's full manual, with import columns, a misc code and conversion steps |
| POS share among shoe or clothing independents | Nothing but the 2011 sports-shop survey |
| Rate of misc or custom sales | Nothing |
| Share using POs; paper against EDI invoices | Nothing usable. EDI pages are written for chains |
| Bookkeeping lateness, cash or accrual share | Nothing on lateness. Published shares conflict and could not be opened, so none is used |
| Xero with a shop till | One thread on daily summary invoices. Xero's own app listing says it is not available. Not used as evidence |
| Reddit posts by owners | None came up in search |
| Shoe-trade consultant's site (Miklofsky) | Opened ten pages. Useful for terms and two examples. Several articles use an invented shop |
| Opposite evidence: shops whose records are fine, sources saying these faults are rare | Nothing found. Forums only hear from people with trouble, so the anecdotes overstate how bad a typical shop is |

**Blocked or not opened, so not used:** Lightspeed X-Series support, Heartland's help desk, G2, Capterra, Software Advice, and Square's help site except by text fetch.

**Recalled, not verified:** men's standard shoe width is usually marked D and women's B, with W, 2E and EE used for similar widths. Only search snippets were seen.
