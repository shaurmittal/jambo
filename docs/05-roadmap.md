# Roadmap

Phase 1 was set by the founders: the web app with Today and Schedule. Everything after it is a plan proposed by Claude on Dec 22, 2026. It is a starting point, and the founders should reorder it as pilot stores teach them what matters.

There are three tracks that run side by side:

- **Product track** (Phases 1 to 8): what the owner and staff see and use.
- **ML track** (ML-0 to ML-4): Jambo's own forecasting models. It starts now, in parallel with Phase 1, on public data. Details are in `docs/06-ml-plan.md`.
- **Store track:** finding pilot stores and getting their data. Nothing in the ML track becomes real without it, so it also starts now.

Before starting any phase, write its spec as `docs/phases/phase-N.md` in the same shape as `docs/04-phase-1.md` (goal, not in this phase, rules, pages, acceptance criteria, milestones), and have the founders agree to it.

## How the phases fit together

```
Product:  [1 Today + Schedule] -> [2 Connect the POS] -> [3 Shop floor + missed demand] -> [5 Night manager] -> [6 Ask Jambo] -> [7 Money] -> [8 Scale]
ML:       [ML-0 practice on public data] ---------> [ML-1 first store models] -> [4 = ML-2 forecasts in the product] -> [ML-3 pooled model] -> [ML-4 decisions]
Stores:   [find 3 to 5 pilot stores] -> [connect them in Phase 2] -> [weekly owner feedback] -> [20 to 50 stores]
```

The order follows one idea: get real data flowing as early as possible, capture the demand nobody else has, then let the models and the night manager turn it into decisions.

## Phase 2. Connect the POS (the data foundation)

**Goal:** a pilot store connects its POS in a few minutes, and Jambo's Today page shows that store's real numbers.

- The catalog and fact tables from `docs/03-architecture.md`: styles, variants, sales, returns, stock levels, price history.
- **Shopify POS connector first**, then **Lightspeed** (the two the competitive research suggested for launch). OAuth connect flow, history backfill, then webhooks or polling to stay current. Every raw payload is kept so data can be re-processed.
- **A daily stock snapshot from the first day a store connects.** Forecasting needs to know when an item was out of stock, and many POS systems only expose current stock, so Jambo must start recording history itself. Check what each POS offers.
- **CSV import** as the fallback for any POS without a connector yet.
- A product-matching step that groups POS items into style, color and size, with a simple review screen for the owner, because real catalogs are messy.
- `daily_store_metrics` computed from real sales. The demo-data chip disappears for connected stores.
- Calibration week becomes real: progress reflects backfill and data checks.
- A **Stock and sizes** page: search any style and see stock by size.
- A data-quality report per store (missing costs, negative stock, duplicate items), because models are only as good as this data.

**Done when:** two pilot stores are connected, and their sales in Jambo match their POS reports to the dollar for a full week.

Decisions to make first: whether to use a unified-API vendor for the long tail of POS systems (it speeds up coverage, costs money and adds a dependency), and how each POS's app review process works, since approval can take weeks. Start those applications early.

**Check before building a connector: may data from this POS train Jambo's models?** The store's permission is not enough on its own, because each POS company's developer terms also apply to data that comes through its API. Read on Dec 27, 2026, and to be confirmed by a lawyer:

- **Shopify** (API License and Terms of Use, section 2.3.24, in force since Feb 27, 2026): data from the API, including anonymized, aggregated or derived data, may not be used to train a machine learning model without Shopify's written consent or, for one merchant's own data, that merchant's consent. Shopify's FAQ says the consent must be explicit and written. Whether consent from every merchant covers one model pooled across them is not answered, and a developer who asked Shopify got no reply on that point. Other sections limit use to serving that merchant (6.2.1) and require deleting a merchant's data within 30 days of uninstall (6.2.3).
- **Square** (Developer Terms of Service, section 2(d)): data received from Square, "anonymized or not", may not be used to train or enhance any AI system, which the terms define to include machine learning. No consent route is given.
- **Lightspeed and Clover:** their terms could not be read (the pages refused an automated request). Read them in a browser before relying on either.

What follows from this: put explicit written consent to train, including a pooled model, in the pilot agreement; ask Shopify in writing about pooled training before the forecasting model depends on Shopify data; and treat a file the owner exports and hands over, and everything Jambo records itself (stock snapshots, missed demand, decisions), as the data whose use rests on the store's agreement alone.

## Phase 3. Shop floor app and missed demand

**Goal:** staff log what customers asked for in one tap, and the owner sees demand that the POS never recorded. This is the heart of what makes Jambo different.

- A phone-first web app (installable, works on any POS) for floor staff: **live stock lookup** by style and size, and when a size is out, three one-tap outcomes: sold something else (which one), customer left, or "text me when it's back".
- Staff sign in with a store PIN or a magic link. Saved sales are credited to the person who logged them.
- **Inferred signals:** a stock lookup for an out-of-stock size followed by a sale of a similar item in the same size within about 20 minutes counts as a probable substitution.
- The **Missed demand** page: requests by style and size, dollars lost, walkouts against saved sales, and the first demand-transference view (when X was out, customers bought Y).
- The Missed demand KPI on Today becomes real.
- "Text me when it's back": collects a phone number with clear consent. **Get legal advice before sending any text.** Text-message marketing is regulated (TCPA in the US, CASL in Canada), and this data is personal data that needs its own protections.
- A quick catch-up prompt after a rush, so busy periods still get logged.

**Done when:** pilot staff log missed sales on most shifts without being reminded, and the founders can show an owner a dollar figure for last month's missed demand that the owner believes.

## Phase 4. Forecasts in the product (ML-2)

**Goal:** Jambo's own models, trained on pilot-store data, produce the forecasts that the Schedule and the recommendations use.

- The ML service runs every night: it rebuilds features, retrains or updates, scores, and writes `demand_forecast_daily` and `demand_forecast_hourly` with a model version.
- The Schedule page's forecast row switches from seeded numbers to the model, with no UI change, because it only ever reads the forecast tables.
- Forecast accuracy is tracked per store and shown to the founders on an internal page: forecast against actual, bias, and the comparison with the simple baselines.
- Size curves per store and style family.

**Done when:** on pilot-store backtests the model beats the baselines by a margin the founders can state in one sentence, and it has run every night for two weeks without anyone touching it.

## Phase 5. The night manager and purchasing

**Goal:** every morning's recommendations are generated from the store's real data, and approved purchase orders and markdowns are really carried out.

- A nightly job that reviews the day, compares it with the forecast, and writes the morning's recommendations: reorders with size splits, markdowns for stale stock, staffing changes, and exceptions worth a look.
- Optimization on top of forecasts: order quantities from demand quantiles and lead times, markdown steps from stock age, cover and margin.
- **Appliers become real:** create and send a purchase order (email or PDF to the supplier first, supplier integrations later), write a price change back to the POS, add a shift.
- The **Purchasing** page: draft, sent and received orders. Receiving stock against an order.
- A language model writes the reasons for and against in plain words, from numbers it is given. Build an evaluation set of good and bad explanations first.
- The morning brief by email or text, linking to Today.
- Outcome tracking: for every approved or skipped recommendation, what happened next. This closes the learning loop.
- Deadstock and stockout views, and cannibalization flags.

**Done when:** a pilot owner approves a real reorder in Jambo and the supplier receives the order, and the founders can report the approval rate and the outcome of last month's recommendations.

## Phase 6. Ask Jambo and intake

**Goal:** the owner asks questions in plain language and gets answers from their own data, and new stock is logged by voice or photo.

- The Ask Jambo page from the second reference image: the bear, the input, suggestion chips, saved chats.
- A language model that answers only by calling tools (query sales, stock, missed demand, forecasts, schedule). It shows its numbers and where they came from, and can draft a recommendation that goes through the normal approve flow.
- The Ask bar on Today.
- **Voice and photo intake:** speak or photograph a delivery, and Jambo turns it into structured items for the owner to confirm before anything is written to the POS.
- An evaluation suite of real owner questions with known answers, run on every change.
- The first fine-tuning experiments on open-weight models for the narrow, high-volume tasks (intake parsing, explanations), using the logs collected since Phase 5.

**Done when:** on the evaluation suite Ask Jambo answers correctly at a rate the founders are willing to put in front of owners, and it never states a number that is not in the data.

## Phase 7. Money

**Goal:** the owner sees real profit and cash, and knows which supplier deals are worth taking.

- **Profit and loss** that updates daily: sales, cost of goods, labor, and expenses.
- **Real margin per item** after discounts, returns, freight and payment fees.
- **Cash after bills due** from real bills and balances (accounting integration with QuickBooks or Xero, and bank data through a provider).
- **Supplier deal analysis:** is this volume discount, early-payment term or pre-order deal worth it, given forecast demand and cash.
- Month-end close helper: a checklist and the numbers an accountant needs.
- "What drives profit": the few styles, sizes, suppliers and hours that make or lose the most money.

**Done when:** a pilot owner's monthly profit in Jambo agrees with their accountant's figure within a tolerance the founders set.

## Phase 8. Scale

**Goal:** Jambo is ready for many stores and for more trust.

- More POS connectors (Square, Clover, then the long tail), and the store's website (starting with Shopify online stores) so online and in-store stock and demand are seen together.
- The one-tap checkout prompt inside the POS, where each POS allows it.
- **Autopilot rules:** the owner lets Jambo carry out small, routine actions on its own, within limits they set, with a daily summary and an undo.
- Multi-store: a store switcher, transfers between stores, an owner's roll-up view.
- Billing and plans, onboarding that needs no founder on a call, an admin console.
- Hardening: audit logs, backups and restore drills, monitoring, rate limits, a security review, and a path to SOC 2 when customers ask for it.

## The store track

- **Now:** talk to independent shoe and apparel store owners in the US and Canada. Show them the Phase 1 demo. Ask how they schedule, buy and mark down today, and what they would pay for.
- **Target for Phase 2:** 3 to 5 pilot stores willing to connect their POS, ideally on Shopify POS or Lightspeed, with at least 2 years of sales history.
- **Agreements:** a simple pilot agreement that covers data access, confidentiality, and permission to use their data, pooled and anonymized, to train Jambo's models. Have a lawyer review it.
- **Rhythm:** a weekly call with each pilot owner. Their reactions to recommendations are as valuable as their data.
- **Later:** 20 to 50 stores is roughly where pooling data across stores starts to pay off (see the ML plan).

## For the YC application

From the founders' earlier research (Dec 2026): YC says about 40% of each batch is just an idea, and a demo video helps. The application page listed the Spring 2027 batch with a Feb 15 deadline. A Summer 2027 deadline was not yet on YC's site (one third-party tracker says April 26, 2027, unconfirmed). Check ycombinator.com/apply for current dates.

What is worth having by the application, in rough order of weight: pilot stores using it, a real missed-demand number from a real store, a working demo (Phases 1 to 3), and an honest account of the model work (backtest results on public data, the plan for store data). A highly accurate trained model is not required at that stage, and claiming one without store data would not be credible.

## A rough order of work

Dates depend on how many hours the founders have, so this is a sequence, not a schedule.

1. Phase 1 and ML-0 together. Start store conversations and POS developer applications in the same weeks.
2. Phase 2 with the first pilot stores.
3. Phase 3, while ML-1 starts on the pilot data.
4. Phase 4, then Phase 5.
5. Phases 6, 7 and 8 in the order pilot owners ask for them.
