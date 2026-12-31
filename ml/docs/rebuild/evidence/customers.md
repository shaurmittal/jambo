# Customers, demand, price, markdown, selling staff (accessed 2026-12-31)

Ranges are low / middle / high. They are engineering estimates informed by the cited evidence, not measurements of independent shops. "Confidence" says how far to trust them. Ids refer to `customers.jsonl`; many sources there are abstracts or search summaries (`opened: false`).

## 1. Missing size or style
Physical shoe shop, shopper's size unavailable in the style wanted:

| Outcome | Low | Mid | High |
|---|---|---|---|
| Takes an adjacent size, same style | 0.15 | 0.30 | 0.50 |
| Takes another style in store | 0.10 | 0.20 | 0.30 |
| Leaves with nothing | 0.25 | 0.50 | 0.65 |

Evidence: EC-001, EC-002 (chain footwear). Confidence: medium-low. EC-001 (28% lost) is one brand's own stores. Draw per shopper and normalise to 1.

Of those who leave: buys elsewhere 0.50/0.65/0.80, comes back later 0.10/0.20/0.30, drops it the rest (EC-006, EC-007, all grocery; low).

Basket: losing the main item should also lower add-on purchases (EC-004, catalog: other items kept 71% vs 83%).

Do shoppers tell staff, and is it recorded? **No measured source found.** Guess: share of failed shoppers whom staff hear about, shoes 0.35/0.60/0.85 (someone has to fetch the size), self-serve apparel 0.05/0.20/0.40. Share of heard misses written down: 0.00/0.10/0.40. Confidence: very low (EC-031 only shows logging is something vendors must advise).

## 2. Conversion and floor staff
- Conversion: 0.15/0.30/0.50. Door-counter figures for chains sit around 0.15-0.20 (EC-015, EC-016); a destination fitting shop is plausibly higher. Very low confidence.
- Sales rise with traffic less than one for one: exponent 0.4/0.7/0.85 (EC-010, EC-011). Medium.
- Peak-hour sales lost to thin cover: 0/0.05/0.10 (EC-012, EC-013). Medium-low.
- Waiting hurts non-linearly: small for short lines, sharply more for long ones (EC-014, a deli). For shoes, apply to the fetch wait and customers per salesperson above about two (EC-031).
- Fitting-room or try-on clutter can make stocked items unfindable (EC-013).
Unknown: any of this for a 1-3 person shop.

## 3. Price
Item-level elasticity in store: -1.0/-2.0/-3.5 (EC-017 gives only category -1 to -2; item response is assumed larger). Very low confidence. No study found separating absolute, relative and list price for shops. Do not let list price be neutral: give a reference-price effect as an explicit, labelled assumption and vary it.

## 4. Markdown, ageing, leftovers
- Ladder: first cut 10/20/40%, second 30-40%, final 50-70% (EC-018, EC-019, EC-020). Chain average first cut was 38% (EC-018), advice is 10-25%.
- Timing for disciplined owners: about weeks 6, 10, 15 (EC-019). Add owners who never mark down and carry over for years (EC-021).
- Full-price sell-through of a seasonal buy: 0.45/0.60/0.75 (EC-020). Low.
- Share of shoppers who hold off for a sale: 0.05/0.20/0.35 (EC-018). Waiting should respond to whether the size is likely to still be there.
- Fresh goods sell fastest; "90% of sales under 10 weeks old" is a consultant's premise, not data (EC-021).
- Broken size runs lower sales of the whole style (EC-022), direction solid, size unknown here. Suggest multiplier with half the sizes missing 0.5/0.7/0.9 (guess).
Unknown: independents' leftover routes (jobber, donation, consignment). No evidence.

## 5. Returns, physical shop
- Return rate (units): 0.03/0.07/0.12 (EC-024, EC-025). Low-medium. NRF's 15.8% and 19.3% are not shop figures (EC-023).
- Window 14/30/30 days; unworn, boxed; worn goods refused or credit only (EC-026). Low.
- Days to return: median about 7. Pure guess.

## 6. Repeats and later visits
- Repeat share of sales: **nothing found for independents**. Vary 0.35/0.55/0.75 as a free assumption.
- Effect of a failed visit on that shopper's later buying: 0.05/0.15/0.25 drop (EC-005, catalog: 22% when everything ordered was out). Low. Store-loyal shoppers may be quicker to go elsewhere in the moment (EC-006).

## 7. Widths, half sizes, mix
- True size demand is flatter than sales because edge sizes run out (EC-003). Build this in; high confidence in direction.
- Mis-fit is common and width matters (EC-030), but no sales share for wide widths was found. Guess wide-width demand 0.05/0.10/0.25, higher for comfort and work shoes.
- Men/women/kids: weak (EC-033). Make it a store-type setting.

## 8. Weather and calendar
- Apparel, per degree Celsius from normal: spring about +2%, summer -1%, autumn -2% (EC-028, French independents). Medium-low.
- A bad-weather day loses 0.05/0.10/0.40 of a day's sales and mostly does not come back (EC-029). Medium.
- Refund timing moves February-March sales for value family shoe stores (EC-027). Back-to-school footwear shopping can start before July (EC-009).
Unknown: Easter, prom, Mother's Day, payday sizes; boots and sandals elasticity. Treat calendar peaks as assumptions.

## New leads nobody asked about
- A missing item drags down the rest of the basket (EC-004).
- Weather losses are largely permanent, so a model that shifts demand to next week is wrong (EC-029).
- Summer heat and warm autumns hurt apparel; the temperature sign flips by season (EC-028).
- The stockroom fetch is itself a walkout point (EC-031).
- Spillover collapses when many sizes are out together (EC-001): substitution should not be a constant.
- US shoe-store monthly sales series exist at FRED (MRTSSM4482USN) for calendar shape. Not opened, per the no-datasets rule.

## Search log
About 40 searches and 20 page or PDF reads (over the budget of 25-35).

Searched: stockout response meta-analysis; apparel/footwear size stockout; Perdikaki; Mani (three times); queue/fitting room/waiter; conversion benchmarks; elasticity (twice); Anderson-Simester; Fitzsimons; Caro-Gallien (twice); broken assortment; markdown cadence; NSRA; Soysal; returns (three); return policy; repeat share (twice); weather (three); size and width (two); tax refund/calendar (two); want-book and missed-sales forums (two); shoppers telling staff; showrooming; spiffs; waiting for sales.

Empty or nearly empty:
- Share of shoppers who tell staff about a stockout.
- How often owners record missed sales.
- Independent shoe or apparel repeat-customer share.
- Spiffs/PMs at independents (nothing usable).
- Reddit or forum threads from shoe staff on "be backs" or widths.
- Physical-store footwear return rate; return timing.
- Wide-width sales share.
- Easter, prom, Mother's Day, payday effects.
- Independent leftover disposal.
- Item-level in-store footwear elasticity.

Blocked: core.ac.uk and pure.psu.edu (403), INFORMS PDFs (returned HTML).
