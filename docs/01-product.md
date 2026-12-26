# Product context

This is the background for every product decision. If a spec and this document disagree, ask Shaurya.

## What Jambo is

Jambo is software that acts as the unofficial manager of an independent shoe or apparel store. The owner opens it first thing each morning. It shows how yesterday went and a short list of decisions, each with the reasons for and against. The owner approves, edits or skips each one, and Jambo carries out what was approved.

The closest comparison is Marble (joinmarble.ai), which does this for restaurants. Jambo does it for footwear and apparel.

## Who uses it

- **The owner** (the buyer). Runs one to five stores, does the buying, the scheduling and the books personally, and is short on time. Not technical. Opens Jambo on a laptop at the back of the store and on a phone. In the demo data this is Maya Okonkwo of Northside Shoes.
- **Floor staff.** Sell on the shop floor. They use a simple phone or tablet app to look up stock and log what customers asked for. They get credit for sales they saved. (Phase 6.)
- **A manager**, in stores that have one. Same screens as the owner, with fewer permissions.

Market: the United States and Canada first. Units are US dollars, Fahrenheit and US shoe sizes by default, with each store's currency and time zone stored on the store.

## The problems

Independent stores lose money in ways their POS cannot show them:

- **Stockouts.** The size a customer wants is gone, so the sale is lost. The POS records nothing.
- **Deadstock.** Money sits in pairs nobody is buying, in the wrong sizes.
- **Buying by gut feel.** Orders are placed by style, from memory, without a size-level plan.
- **Scattered money.** Margin after all costs, cash after upcoming bills and supplier terms live in different places.
- **Scheduling by habit.** The same rota every week, whatever the expected traffic.
- **Manual stock entry.** New stock is typed into the POS by hand.
- **Store and website out of step.** Most stores also sell the same stock online.

## Why Jambo is different

Many tools now offer AI forecasting, purchase orders, markdowns and a chat assistant. The founders' view is that those are no longer enough to stand apart. Jambo's edge is two things:

1. **It captures demand that never becomes a sale.** A POS records only completed sales. When a size 9 is sold out, the POS shows zero sales and every other tool concludes nobody wanted it. Jambo records what customers asked for from three sources: staff logging it in one tap, stock lookups that end with no sale, and sales patterns while an item is out. It also learns **demand transference**: when X is out and the customer buys Y instead.
2. **It works across POS systems.** Lightspeed's and Shopify's own assistants only see their own POS. Jambo sits above the POS and the online store, and stays with the owner if they switch.

Jambo's own forecasting models are trained on simulated stores and tested on real data. They read each store's own history, including this "true demand" record, to make that store's predictions. A store's data does not train a model and is not pooled with other stores' data (decided Dec 27, 2026, see `docs/06-ml-plan.md`). What is hard to copy is the simulator, the tests that show what works on real stores, and each store's own record of demand that never became a sale.

## Principles

- **Decisions, not dashboards.** Every screen leads with what to do. Charts support a decision; they are not the product.
- **Reasons for and against.** Every recommendation shows its evidence and its downside.
- **Nothing happens until you approve.** Trust is earned. Jambo starts by suggesting and only later runs small, routine things on its own, and only where the owner allows it.
- **Honest about what it knows.** During the first week (calibration) Jambo says it is still learning. When data is thin it says so.
- **Plain language.** Write the way a good store manager talks. "Mark down fall boots 25%", not "Execute markdown optimization".
- **Fast.** The owner should finish the morning brief in five minutes.

## The daily loop

1. **Overnight** the night manager reviews every sale, missed sale, cost and shift, compares them with the forecast, and drafts the day's recommendations.
2. **Morning** the owner opens Today, reads four numbers and approves, edits or skips each recommendation.
3. **During the day** Jambo carries out approvals (sends the purchase order, changes prices, updates the schedule). Staff look up stock and log missed sales on the shop floor app.
4. **At close** new stock is logged by voice or photo.
5. Outcomes flow back in, so tomorrow's recommendations are better.

## Calibration week

For a store's first seven days Jambo connects to the POS, reads history and learns the store's sizes, seasons and suppliers. The UI shows "Calibration, day N of 7" and "Jambo is still learning your sizes and seasons." Recommendations during this week are marked as early.

## v0 feature map

Agreed by the founders on Dec 20, 2026. The phase each one lands in is in `docs/05-roadmap.md`.

| Area | Features |
| --- | --- |
| AI platform | Night manager, demand transference, purchase order creation, seasonal forecasting, size curves, what drives profit, integrations with any POS |
| Inventory management | Lost sales (missed demand), voice and photo intake, live stock lookup, deadstock and stockouts, markdown pricing, cannibalization, real margins per item |
| Finance and payments | Live profit and loss, closing the books, supplier deal analysis |
| Labor management | Shift scheduling, staff management, saved-sale credit for staff |

## Navigation

The sidebar is fixed from Phase 1, even though most pages arrive later:

- **Today** (Phase 1)
- **Ask Jambo** (chat, Phase 7)
- Inventory: **Stock and sizes**, **Missed demand**, **Purchasing**
- Money: **Profit and loss**, **Suppliers**
- Team: **Schedule** (Phase 1)

## Glossary

- **POS:** point of sale, the till system (Shopify POS, Lightspeed, Square, Clover).
- **SKU:** one sellable item, for example one style in one color in one size.
- **Style / color / size:** the three levels of a product. Forecasts are needed at size level.
- **Size curve:** the share of a style's sales that each size takes in a given store.
- **Missed demand (lost sales):** what customers wanted and could not buy.
- **Demand transference (substitution):** the customer bought something else because their first choice was out.
- **Cannibalization:** one item's sales come at the expense of another's.
- **Deadstock:** stock that has not sold for a long time.
- **Markdown:** a price reduction to clear stock.
- **Sell-through:** units sold as a share of units received.
- **Open-to-buy:** the buying budget left for a period.
- **Gross margin:** (sales minus cost of goods) divided by sales.
- **Labor percentage:** labor cost divided by sales for the same period.
- **Walkout:** a customer who left without buying.
- **Saved sale:** a sale staff rescued by offering an alternative.
- **Purchase order (PO):** an order placed with a supplier.

## Brand

- **Name:** Jambo, written lowercase in the wordmark ("jambo"). It is the working name, chosen Dec 20, 2026.
- **Logo:** a bear. The assistant is also a bear character called Jambo.
- **Voice:** warm, direct, a little upbeat, never cute at the expense of clarity. Jambo says "I" only inside Ask Jambo. Elsewhere the UI says "Jambo suggests".
