# Stock, records, space, workload and POS: evidence synthesis (accessed 2026-12-31)

Nothing measured was found for independent shoe or apparel shops on record accuracy, find failures, receiving pace or stockroom capacity. Those ranges are chain data scaled by judgement, or plain assumptions. Ids point to `stock.jsonl`. "Low / middle / high" are simulator settings, varied between stores.

## 1. Record inaccuracy
- Share of size-level SKUs whose record is wrong: **15% / 35% / 60%**. Confidence: low. Chains: 54% in fashion, 6% to 73% by retailer (ES-001), 65% in one non-apparel chain (ES-004). The middle is set below chain figures by judgement, because a small shop holds 0 to 3 of a size.
- Size of an error: mostly 1 unit; **5% / 10% / 20%** of errors 2 or more. Confidence: low. Chain averages of 3 to 5+ units (ES-002, ES-005) should not be copied. Errors go both ways.
- Drift: errors build between counts; one apparel test saw accuracy slip 4% in 13 weeks (ES-011).
- Sales gain after a full count: **0% / 2% / 6%** for a small shop. Confidence: low. Chains gained 4% to 8%, mostly on badly wrong and fast items (ES-003). That gain relies on system replenishment; an owner who orders by eye gets less (my judgement, ES-010).

## 2. Cannot find it
- Chance a pair that is in the building is not found when asked: **1% / 4% / 12%**, rising with a full back room, high variety and new staff. Confidence: low. The 16% figure is one large chain (ES-006, ES-007, ES-009).
- Search time: nothing found. Assume 1 / 3 / 8 minutes (pure assumption).

## 3. Shrink
- Annual shrink, share of sales: **0.5% / 1.4% / 3%**. Confidence: low to medium. Retail average 1.6% (ES-013); footwear reported under 1.5% (ES-014, not opened). Sample is large chains.
- Cause split: external about 35%, staff about 30%, process error about 27%, rest other (ES-015, not opened). Family-run shops plausibly have less staff theft.

## 4. Carrying cost
- Annual rate on average stock at cost, excluding markdowns: **12% / 20% / 30%**. Confidence: low. Secondary reports give 12% to 35%, mostly managers' judgement, not retail (ES-030). No primary source for "20-30%" was found (ES-031).
- If the simulator already models markdowns and aged stock, do not also charge obsolescence in this rate.
- Component split (capital, space, insurance, obsolescence) with original percentages: not established.

## 5. Space and turns
- Annual turns: **1.3 / 2.2 / 3.3**. Confidence: medium. Shoe consultant: 3 for some, under 1.5 for others (ES-027); Census clothing ratio of 2.15 months, which implies roughly 3 turns at cost if gross margin is about 45% (my arithmetic, ES-029, includes chains).
- Seasonal carryover is common (ES-028).
- Stockroom capacity: **5 / 8 / 11 pairs per square foot**. Engineering estimate only (ES-039).
- Off-site storage: about US$16 per sq ft per year, about US$134 per month for an average unit (ES-032, not opened; no Canada figure).

## 6. Receiving
- No published pace (ES-038). Assumptions: **30 / 60 / 100 pairs per person-hour** to unpack, check, tag and shelve; days from arrival to floor **0 / 1 / 7**, longer when deliveries bunch at season start or the shop is busy.
- Only timed figure found: counting apparel by barcode, about 190 items per hour (ES-012). Use 100 to 200 for a shoe count, plus time to chase differences.

## 7. POS history
- Shopify: 180-day per-variant history view, older via a report; inventory reports only from Oct 2023; month-end snapshots; stock measure changed from Available to On hand on 1 Oct 2026 (ES-016, ES-017).
- Square: CSV history export, paid plans only, retention not stated (ES-021).
- Lightspeed: date filters on reports, but conflicting lookback; negative stock report (ES-022, ES-023; not opened).
- Clover: no past-level export found (ES-024). RICS, QuickBooks: not established beyond migration loss (ES-025).
- No mainstream POS was found that records "asked for but not in stock" (ES-026). Treat this as "not found", not proven.
- Simulator: give each store a history depth (**3 / 12 / 36 months**, assumption) and a chance of no daily stock history at all.

## 8. Record mess
Documented as possible: custom sale lines with no SKU (ES-019), returns with no original order (ES-018), shared or copied barcodes (ES-020), negative stock (ES-023), migration gaps (ES-025). **Frequency is unknown for all of them.** Suggested settings, assumptions only: custom or misc lines 1% / 4% / 10% of lines; unlinked returns 2% / 10% / 25% of returns; wrong-size or wrong-variant scan 0.5% / 1.5% / 4% of lines. SKU reuse, split-tender refunds and backdated edits: nothing found.

## 9. People and time
- Full-time absence: **2% / 3.4% / 6%** of scheduled days (ES-033; confidence medium).
- Annual staff separations: **20% / 45% / 80%** (ES-034; retail 45%, medium for retail, low for independents).
- Hours per worker per week: about 22 to 25, so rosters are mostly part-time (ES-035; medium).
- Owner hours per week: **35 / 50 / 60** (ES-036; low). Which tasks slip first was not measured. Assume counting, then putting away, then record fixes.

## Unknown
Independent-shop accuracy, find failures, search time, receiving pace, stockroom density, frequency of each data fault, POS retention for most vendors. A half-day audit at one pilot store (count 200 size-SKUs, time one delivery, export the POS) would replace most assumptions above.

## New leads nobody asked about
- Record correction did not help every SKU; some lost sales (ES-003). A count should not be a guaranteed win.
- Shopify's Oct 2026 definition change puts a step in stock series (ES-017). The simulator can include such breaks.
- Returns without a receipt on Shopify POS refund only to a gift card and need the paid tier (ES-018), so shops may improvise with manual adjustments.
- Stockroom walk-offs: a customer may leave while staff search, so find time should affect conversion.

## Search log
About 50 searches and 25 page reads (over the suggested budget).
Searched: record inaccuracy (DeHoratius; ECR; Kang-Gershwin); apparel and footwear RFID; misplaced products; phantom anecdotes; Shopify, Lightspeed, Square, Clover, RICS histories; lost-sale features; carrying cost origin (2); turns; stockroom density; self storage; shrink (3); JOLTS, CPS, CES hours; owner hours; SUSB/NSRA staffing; receiving pace; receiving backlog forums; counting guidance; barcode and return faults; migration; scan errors; search time.
Empty or near empty: pairs per square foot; shoe receiving pace; forum threads on unprocessed deliveries; independent shoe shrink; staff search time; cashier scan-error share; NSRA staffing, turnover or counting guidance; Clover and RICS history or lost sales; backdated edits; Canada self storage; original source of 20-30%.
Refused or unreadable (not retried): Cardiff ECR PDF (403), Lightspeed X-Series support (403), UMN carrying-cost paper (403), MIT lecture copy (404), NRF 2023 PDF copy (image, no text).
