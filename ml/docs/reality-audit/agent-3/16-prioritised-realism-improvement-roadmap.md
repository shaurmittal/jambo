# 16. Prioritised realism improvement roadmap

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`.

This is one agent's proposed order. It changes nothing by itself: the audit made no change to the simulator. Every item says which finding it answers, what it would unblock, how big the job looks, and what to ask a retailer before building it. "Size" is my rough guess for this codebase: **small** (a few days), **medium** (one to two weeks), **large** (several weeks and a design decision).

## How the priorities are set

| Level | Meaning |
| --- | --- |
| **P0** | Results from the simulator are misleading today because of this. Deal with it before any result is used to choose between methods or product features |
| **P1** | Needed before the particular AI task it affects can be evaluated here at all |
| **P2** | A clear gain in realism. Do it after real retailers have confirmed it matters |
| **P3** | Nice to have |
| **Unnecessary** | More detail than the simulator's purpose needs |

The ordering follows one principle from this audit: **the simulator has many mechanisms and few links between them.** Adding a link between two things that already exist is worth more than adding a new mechanism. So is giving an existing thing a cost.

## P0. Stop the simulator rewarding the wrong advice

Four of these are rules for how the simulator is used and cost nothing to adopt today.

| # | Item | Why (finding) | Unblocks | Size |
| --- | --- | --- | --- | --- |
| P0-1 | **A usage rule, starting now: do not use this simulator to judge markdown, dead-stock, cash-flow, reconciliation, supplier-offer or payment-priority advice** until the matching items below are done | Document 15: the simulator rewards "never mark down", says wrong records cost nothing, and cannot pose three of the tasks | Prevents a wrong product decision | None |
| P0-2 | **A reporting rule: always show results for healthy and distressed shops separately**, and always beside the plain "weeks of stock" rule as well as beside the simulated owner | 23 of 32 baseline owners took out more than the shop made, so averages describe dying shops. The simulated owner is easy to beat on service (document 15) | Honest comparisons | Small |
| P0-3 | **Give stock a cost and a limit inside the run.** Charge holding to the shop's cash as it goes, and give each shop a capacity it cannot exceed | Tripled stock had no downside. One shop held 428 pairs of one size. The 20% holding rate is added afterwards and "no store in the run ever paid it" (documents 06, 11, 15) | Every comparison of buying rules. Makes dead stock matter | Medium |
| P0-4 | **Make marking down able to be the right decision.** Old stock must lose value or selling power with age and season, and a markdown must be able to free cash and space that are worth something | Markdowns off raised gross margin in 12 of 12 shops (document 14, scenario 12). Depends on P0-3 and P1-1 | Markdown and dead-stock tasks | Medium, after P0-3 |
| P0-5 | **Decide what the simulated owner hears.** Either let the owner learn of some share of missed requests (staff telling them), or state on every result that the comparison is with an owner who hears nothing | The owner's information holds no request count. The most-wanted sizes are out of stock as often as the least wanted (document 14, scenario 6). Jambo's main claim is measured against this owner | The headline measure of Jambo's value | Small to build. Needs a founder's or retailer's number first: "of ten people who ask for something you don't have, how many do you hear about?" |
| P0-6 | **Stop drawing shops that were never businesses**, or mark them. A check at generation: the owner's planned pay must be payable from a plausible margin, and no shop should start its first rescue in week two | store-22: five items a day, owner drawing $8,180 a month. Four shops began a rescue within two weeks of the start (document 08) | A believable population | Small |

## P1. Needed before a named task can be evaluated

| # | Item | Why (finding) | Needed for | Size |
| --- | --- | --- | --- | --- |
| P1-1 | **Product seasons that follow the calendar, and product types.** Two trade seasons shared by every shop. At least three kinds of product (cold-weather, warm-weather, all-year), so weather and season can change what sells and not only how many come | A seasonal style's season starts on a random day. Products have no category. Weather only scales visits (document 09) | Forecasting, seasonal buying, markdowns | Large |
| P1-2 | **Weather with spells and seasons** that acts on product types | Each three-day block is a fresh draw (document 14, scenario 11) | Forecasting | Medium, after P1-1 |
| P1-3 | **Buying the way the trade buys.** Size runs and case packs for new and seasonal styles. A cost per order (freight, handling) and freight minimums. One order record per brand with its lines | New styles are bought size by size like fill-ins. No order costs anything to place. The records hold one order number per size and no order header (documents 03, 06) | Replenishment and purchasing | Medium |
| P1-4 | **An owner with limited time.** A cap on how many items are looked at in an evening. Days and weeks away. Tasks that slip. Stock counts once or twice a year plus spot fixes, and counts that can be wrong | The longest gap with no owner action was 1 to 5 days in all 32 shops. Stock checked on 75% of shop-days and a record corrected on 51%, always exactly (documents 03, 10) | Reconciliation. The "morning list" idea itself. Would also make record errors matter, which today they do not | Medium |
| P1-5 | **Staff as capacity.** Even a crude version: people on the floor per hour, a limit to how many shoppers each can serve, and conversion that falls when the floor is short | No person exists. Cutting hours changed sales by nothing. store-27 sells 54 pairs a day on 42 staff-hours a week (documents 05, 14) | The Schedule page. Tying mistakes to busy days | Large |
| P1-6 | **Messy records of the kinds real systems produce.** A "misc" key, duplicate and re-used product codes, returns with no receipt, a change of till system mid-history, today's stock number only (no daily history) | The records are wrong inside a perfect file (document 10) | The next roadmap phase: store files and connectors must read real exports | Medium |
| P1-7 | **Paying bills like a person.** Part payments, a choice of whom to pay, early-payment discounts, habitual lateness with and without consequences. And the missing costs: sales tax held and remitted, utilities, insurance, marketing, software | 96.9% of supplier bills paid on the due day, none early. About a tenth of real costs absent (document 08) | Cash-flow and payment-priority tasks | Medium |
| P1-8 | **Suppliers that make offers.** Closeouts, pre-season discounts, bundles, deadlines, "take the collection or lose the hot shoe" | No supplier ever initiates anything (document 07) | Supplier-offer task | Medium to large |
| P1-9 | **The price on the tag must matter.** Even a mild effect of price level on how many ask | Tripling every price changed nothing (document 04, D1) | Anything touching price | Small to medium |
| P1-10 | **Big days need a cause or a cap.** Either tie a large traffic day to an event the owner knows ahead, or limit random days to something a shop could physically serve | 2,015 visitors on a random Thursday, eight times normal (document 04) | Fair forecasting comparisons | Small |
| P1-11 | **Return rates from retailers' numbers**, varying by product, with refusal of worn goods | Drawn from 0% to 40% per shop. Seven baseline shops above 30%. Worn goods refunded in full after four months (documents 04, 14) | Demand labels, margin | Small |

## P2. After retailers confirm it matters

| # | Item | Why |
| --- | --- | --- |
| P2-1 | **A loop from good service to more customers**: regulars, repeat visits, word of mouth | Nothing a shop does well can grow it. Rank correlation of fill rate and growth: 0.01 (document 11). Large, and no number for it exists without retailers |
| P2-2 | **A product that brings people in.** Hot styles and wanted brands adding visitors | A viral shoe only cannibalises (document 14, scenario 4) |
| P2-3 | **Competitors and shared local conditions.** A rival opening or closing, an economy that moves all shops in a place together | Shops in one time zone correlate at 0.02 (document 09) |
| P2-4 | **The same product in more than one shop** | Style numbers are private to each shop. Matters only if shops are ever to learn from each other, which the founders' decision of 27 December 2026 currently rules out |
| P2-5 | **Sizes as the trade has them**: half sizes, widths, men's, women's and kids' runs | One run of seven whole sizes per shoe shop (document 04) |
| P2-6 | **Add-on products** (socks, insoles, care) | The highest-margin lines in a shoe shop are absent |
| P2-7 | **Special orders**: a pair ordered for a named customer, with a deposit | Names are taken in about a third of shops and hidden from the owner (document 04) |
| P2-8 | **Receiving takes time.** A back room, boxes that wait | 3,399 units on the shelf at the opening instant (document 05) |
| P2-9 | **An owner who learns** from a stockout or a bad buy | Habits are drawn once (document 03) |
| P2-10 | **Brands that treat accounts differently**: allocation, minimum yearly spend, being dropped | Every shop is the same to a brand (document 07) |
| P2-11 | **Returns to the vendor, swaps and markdown money** | Old stock has only one exit, an anonymous buyer (document 06) |

## P3. Nice to have

Tourism and college towns. Exchange-rate moves for Canadian shops buying US brands. Card money arriving two days late. Theft that follows value and visibility. A surprise bill. Tariffs by country of origin. Selling the business instead of closing it.

## Unnecessary

| Item | Why I would not build it |
| --- | --- |
| Every shopper as a person with age, income and a life | The simulator's use is shop-level decisions. A light notion of "regular" (P2-1) is enough |
| Minute-by-minute queues | Staff as hourly capacity (P1-5) gives the effect that matters |
| Each employee as a personality | Capacity and an error rate tied to busyness and tenure would do |
| Streets, maps, foot-traffic geography | A shared local factor (P2-3) gives the correlation without the map |
| Tax law in detail | A held-then-remitted sales tax and a flat payroll add-on cover the cash effect |
| More owner habits | An owner already has about forty drawn habits. More dials without a retailer's number behind them add variety, not realism |
| More precision in existing draws | Every number is an assumption. Refining unmeasured numbers is false precision |

## The order I would do it in

1. **This week, no code:** adopt P0-1 and P0-2. Take document 17 to retailers. Ten of its questions decide the size of half the items here.
2. **First build:** P0-3 (stock has a cost and a limit), then P0-6 (no impossible shops), then P0-5 once a retailer has given the number.
3. **Second build:** P1-1 with P0-4 (seasons, product types, and markdowns that can pay). These belong together.
4. **Then by task**, in the order the product needs them. The founders' current plan puts store files and a founder-run inventory audit next, which points to P1-6 and P1-4 before the others.
5. **Re-run the paired tests in this audit after each step.** They are cheap (about two and a half minutes each) and each has a result that should change: markdowns off should stop winning, tripled stock should start costing, cut hours should start hurting, removed errors should start helping. The scripts are in `ml/data/_tools/audit3/`.

## What I would not do

- **Not add mechanisms before linking the ones there.** Five existing mechanisms each moved a year's result by under 1% when switched off (document 11). More of the same adds code and tests without adding consequences.
- **Not tune any number to make a result look right.** Each number should come from a retailer's answer or stay labelled as an assumption.
- **Not use the reserved real dataset to set any of this.** That rule stands.
- **Not freeze a dataset from the current version** for evaluating anything except software correctness and, with care, forecasting methods.
