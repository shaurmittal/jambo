# Roadmap

Phase 1 was set by the founders: the web app with Today and Schedule. On Dec 27, 2026 the founders changed the order of everything after it. The decisions are theirs and are listed in `docs/DECISIONS.md`. The detail inside each phase is Claude's proposal, and the founders should keep changing it as store owners teach them what matters.

Before starting any phase, write its spec as `docs/phases/phase-N.md` in the same shape as `docs/04-phase-1.md` (goal, not in this phase, rules, pages, acceptance criteria, milestones), and have the founders agree to it.

## What changed on Dec 27, 2026

The old order was: connect pilot stores, collect their data, train a model on it, then show forecasts. The new order puts predictions in front of an owner first. Three reasons:

- Without predictions and recommendations Jambo adds little to what a store's POS already shows, so an owner has no reason to start.
- Jambo's own models are now trained on simulated data (see `docs/06-ml-plan.md`), so they do not need a store's data to exist.
- Some POS companies' developer terms restrict training on data from their APIs. A store's data is therefore used to make that store's predictions, and by default for nothing else.

Work already finished is untouched: Phase 1's milestones M0 to M4, and ML-0 up to the baselines.

| Was | Now | What changed |
| --- | --- | --- |
| Phase 1. Today and Schedule | Phase 1 | Nothing. |
| Phase 2. Connect the POS | Phase 2 (store files and the audit) and Phase 4 (POS connectors) | A file the owner exports comes first. The connector follows once a pilot is running. |
| Phase 3. Shop floor app and missed demand | Phase 6 | Later. Missed demand worked out from stock records arrives earlier, in Phases 2 and 3. |
| Phase 4. Forecasts in the product | Phase 3 | Earlier, before the first pilot. It no longer waits for pilot-store data. |
| Phase 5. The night manager and purchasing | Phase 5 | Its read-only recommendations moved to Phase 3. It gained supplier offers and the inventory part of Money. |
| Phase 6. Ask Jambo and intake | Phase 7 | Later. The fine-tuning experiments on store logs are removed. |
| Phase 7. Money | Phase 5 (the inventory part) and Phase 8 (the rest) | Margin per item, capital in stock and supplier offers moved ahead of Ask Jambo. |
| Phase 8. Scale | Phase 9 | Pooling data across stores is removed. |

**What now depends on what**

- **The first pilot** no longer waits for a POS connector, for a model trained on store data, or for Jambo's own model to beat anyone. It waits for the pilot gate below.
- **Predictions in the product (Phase 3)** depend on Phase 2's tables and on ML-1. They no longer depend on pilot data.
- **The POS connector (Phase 4)** depends on a pilot store worth keeping up to date. Nothing before it depends on the connector.
- **Jambo's own models** no longer depend on the number of stores. They depend on the simulator and on public test data. That work is research, and no phase waits for it.
- **The decision log** is no longer training data. It stays append-only, because it is the record of what the owner decided and what happened next.
- **The shop floor app (Phase 6)** no longer comes before forecasts, and forecasts do not depend on it.
- **Staffing** keeps the Phase 1 rule. A staffing solver is last in the model plan.

## Three tracks

They run side by side, and none of them waits for another except at the two joins named below.

- **Product** (Phases 1 to 9): what the owner and staff see and use.
- **Model research** (`docs/06-ml-plan.md`): Jambo's own models, trained on simulated data and tested on real data. It can run past the first pilots.
- **Stores:** finding owners, running audits, then pilots.

```
Product:   [1 Today + Schedule] -> [2 Store files] -> [3 Predictions] -> [4 POS connectors] -> [5 Purchasing + inventory money] -> [6 Shop floor] -> [7 Ask Jambo] -> [8 Money] -> [9 Scale]
Models:    [ML-0 pipeline] -> [ML-1 predictions from a store's history] -> [ML-2 nightly forecasts]
Research:                     [ML-3 store simulator] -> [ML-4 larger, wider runs] -> [ML-5 frozen model on real stores] -> [ML-6 decisions]
Stores:    [conversations] -> [audits, January 2027] -> [first pilots, after the gate] -> [more stores]
```

**The two joins**

1. **The forecast tables.** The product only ever reads forecasts from the database. Whatever wrote them (a baseline, an open pretrained model, Jambo's own model) can be swapped without changing a page. Every row says which model wrote it.
2. **The pilot gate.**

## The pilot gate

A store becomes a pilot when all of this is true for that store:

- Its history is loaded, and Jambo has told the owner in plain words what is missing and what that prevents.
- Each prediction shown was tested on that store's own history: hide the most recent weeks, predict them, compare. The method that scored best among those Jambo is permitted to use on that store's data is the one in use.
- That method beats "the same week last year" and a plain average on the hidden weeks. Where nothing beats them, Jambo shows the simple method and says the evidence is thin.
- A founder has read the recommendations and would defend each one to the owner.

Jambo's own model beating other forecasting products is not part of the gate. When it does win a task on the tests in `docs/06-ml-plan.md`, it replaces what was there.

## The shortest path to a founder-run inventory audit in January 2027

An audit is the smallest thing that is useful to an owner. The owner sends files, a founder runs Jambo's analysis on a laptop and checks it, and the owner gets a short report and a call. It needs no page in the app and no connector.

**What the report holds:** what the data could and could not show; dead and slow stock with the money tied up in it; sizes that keep running out; estimated sales lost while an item was out, where the stock records allow it; expected weekly demand per style as a range, tested on the store's own recent weeks; the size split; what to reorder; and which markdowns would pay for themselves.

**What it needs, in order**

1. **A store willing to send files, and a one-page agreement** (see the store track). This is the step most likely to decide the date, so start it now.
2. **ML-0 up to the baselines.** Done.
3. **File readers** for that store's POS export: sales, stock on hand, the product list with costs, and whatever else exists (see Phase 2 for the list). Build the first reader for the POS that store uses. (The earlier plan started with the Shopify export format because an older simulator wrote it. That simulator is retired, and the new one does not write any POS's format.) Test the audit before a real owner sees one, on small files made by hand whose right answers were worked out by hand. Once the new simulator can export whole stores (S4, under ML-3 in `docs/06-ml-plan.md`), its observed layer is a larger test and its hidden layer holds the true answers. The audit does not wait for that.
4. **The arithmetic,** with tests: deadstock, slow movers, capital tied up, broken size runs, days out of stock and the sales lost on them, reorder quantities, markdown break-even.
5. **Forecasts** from the best method on that store's hidden weeks (ML-1).
6. **The report,** read by a founder before it is sent.

**What it does not need:** the simulator, a model trained on simulation, a POS connector, new pages, or the rest of Phase 1. Phase 1 continues beside it, but one person is building both, so in January they compete for the same hours.

**Where the code lives (Claude's proposal):** in `ml/`, in Python, as a command a founder runs. The same rules are written again as pure functions in `src/lib/domain/` in Phase 3, and both versions must give the same answers on a shared set of test cases, so there are never two meanings of "deadstock".

Done when: one real owner has received an audit, a founder has gone through it with them, and their reaction to each finding is written down.

## Phase 2. Store files (the data foundation)

**Goal:** a store's exported files become clean tables Jambo can work from, and the owner is told plainly what the files could not show.

- The catalog and fact tables from `docs/03-architecture.md`: styles, variants, sales, returns, stock levels, price history, purchase orders, suppliers.
- **File import,** in this order of importance: sales lines; stock on hand; products with style, color and size; what each item cost; stock history or receipts (when an item was available); supplier lead times; purchase orders not yet received. Start with the export formats of the POS systems the first stores use.
- **Incomplete data is normal.** Each missing piece switches off the findings that need it and says so. For example: "No cost prices, so the money tied up in stock cannot be shown." "No stock history, so lost sales are estimated from gaps in selling and marked as rough."
- A product-matching step that groups POS items into style, color and size, with a simple review screen, because real catalogs are messy.
- A data-quality report per store: missing costs, negative stock, duplicate items, gaps in the dates.
- A **Stock and sizes** page: search any style and see stock by size.
- `daily_store_metrics` computed from the store's real sales. The demo-data chip disappears for stores with loaded data.
- A second import adds to the first without counting anything twice.

**Depends on:** Phase 1's database and sign-in. The January audit can come first and does not depend on this phase's pages.

**Done when:** two real stores' files are loaded, sales totals in Jambo match each store's own POS report to the dollar for a full month, each owner has seen the list of what was missing, and loading a newer export changes nothing that was already there.

## Phase 3. Predictions in the product

**Goal:** an owner with loaded history sees tested predictions and read-only recommendations every morning.

- **Forecast tables** written through one model interface, each row with a model version (ML-2). Scoring runs every night. Nothing is retrained on a store's data.
- **Weekly demand per style, as a range,** and the **size split** within each style.
- **Deadstock and slow movers,** with the **money tied up in stock.**
- **Reorder recommendations** by style and size. Read-only: the owner sees what Jambo would order and why. Nothing is sent.
- **First markdown recommendations:** which discounts would pay for themselves, as arithmetic, and an estimate of the response only where the store's own past price changes support one.
- **Missed demand worked out from the data,** where stock history allows it: the days an item was out and what it probably would have sold. Always marked as an estimate.
- Each recommendation keeps the Phase 1 shape: evidence, at least one reason against, Approve, Edit and Skip. The reasons come from templates filled with the numbers. No language model is needed yet. Approving records the decision and says plainly that Jambo has not placed an order.
- The dead stock and money-tied-up rules are pure functions in `src/lib/domain/`, tested against the same cases as the audit.
- An internal accuracy page for the founders: forecast against actual per store, and which method is in use for each task.

**Depends on:** Phase 2's tables, ML-1 and ML-2.

**Done when:** the pilot gate is met for two stores; forecasts have run every night for two weeks with no manual fix; every number on a recommendation can be traced to rows in the database; and no page says or implies that an order or a price change happened.

## Phase 4. POS connectors

**Goal:** a pilot store's data stays current without anyone exporting a file.

- **Shopify POS first,** then **Lightspeed:** OAuth connect flow, history backfill, then webhooks or polling. Every raw payload is kept so data can be processed again.
- **A daily stock snapshot from the first day a store connects.** Many POS systems only expose current stock, so Jambo records the history itself.
- File import stays, for any POS without a connector.
- The Schedule page's forecast row reads the store's own hourly sales through a simple method. No staffing solver.
- Calibration week becomes real: progress reflects the backfill and the data checks.

Decisions to make first: whether to use a unified-API vendor for the long tail of POS systems (it speeds up coverage, costs money and adds a dependency), and how each POS's app review works, since approval can take weeks. Start those applications early, while Phases 2 and 3 are being built.

**Check before building a connector: what may data from this POS be used for?** The store's permission is not enough on its own, because each POS company's developer terms also apply to data that comes through its API. Read on Dec 27, 2026, and to be confirmed by a lawyer:

- **Shopify** (API License and Terms of Use, section 2.3.24, in force since Feb 27, 2026): data from the API, including anonymized, aggregated or derived data, may not be used to train a machine learning model without Shopify's written consent or, for one merchant's own data, that merchant's consent. Shopify's FAQ says the consent must be explicit and written. Whether consent from every merchant covers one model pooled across them is not answered, and a developer who asked Shopify got no reply on that point. Shopify staff have said that use which only makes predictions is not restricted. Other sections limit use to serving that merchant (6.2.1) and require deleting a merchant's data within 30 days of uninstall (6.2.3).
- **Square** (Developer Terms of Service, section 2(d)): data received from Square, "anonymized or not", may not be used to train or enhance any AI system, which the terms define to include machine learning. No consent route is given.
- **Lightspeed and Clover:** their terms could not be read (the pages refused an automated request). Read them in a browser before relying on either.

What follows from this: Jambo uses a store's data to make that store's predictions and does not train on it. `docs/06-ml-plan.md` sorts the forecasting methods by whether they learn anything from a store's data, and a lawyer should confirm that sorting for each POS before its connector ships.

**Depends on:** at least one pilot running on files, and each POS's app approval.

**Done when:** two pilot stores are connected, their sales in Jambo match their POS reports to the dollar for a full week with no file exported, stock snapshots have been recorded every day for two weeks, and a lawyer has confirmed the permitted uses for each connected POS.

## Phase 5. Purchasing and inventory money

**Goal:** approved orders and markdowns are really carried out, and the owner sees what stock is costing and which supplier offers are worth taking.

- A nightly job (the night manager) that reviews the day, compares it with the forecast and writes the morning's recommendations.
- **Appliers become real:** create and send a purchase order (email or PDF to the supplier first), write a price change back to the POS.
- The **Purchasing** page: draft, sent and received orders. Receiving stock against an order.
- **Supplier offers, kept simple:** is this volume discount, pre-order deal or early-payment term worth it, given forecast demand, the extra units, the cash it ties up and the chance of marking them down later.
- **Fixed cartons and size packs:** what an order really has to be, and what the unwanted units cost.
- **Buying with limited cash:** which orders to place first.
- **Real margin per item** after discounts, returns and freight. **What holding stock costs.**
- A language model writes the reasons for and against in plain words, from numbers it is given. Build an evaluation set of good and bad explanations first.
- The morning brief by email or text, linking to Today.
- Outcome tracking: for every approved or skipped recommendation, what happened next.

**Depends on:** Phase 3's recommendations. Writing a price back to the POS needs Phase 4. Sending an order by email does not.

**Done when:** a pilot owner approves a real reorder in Jambo and the supplier receives it; the founders can report the approval rate and what happened after last month's recommendations; and for every supplier offer Jambo judged, the owner can see the arithmetic.

## Phase 6. Shop floor app and missed demand

**Goal:** staff log what customers asked for in one tap, and the owner sees demand that the POS never recorded.

- A phone-first web app (installable, works on any POS) for floor staff: **live stock lookup** by style and size, and when a size is out, three one-tap outcomes: sold something else (which one), customer left, or "text me when it's back".
- Staff sign in with a store PIN or a magic link. Saved sales are credited to the person who logged them.
- **Inferred signals:** a stock lookup for an out-of-stock size followed by a sale of a similar item in the same size within about 20 minutes counts as a probable substitution.
- The **Missed demand** page: requests by style and size, dollars lost, walkouts against saved sales, and the first view of what customers buy instead.
- The logged requests sit beside the estimates from Phase 3, so the owner sees what was counted and what was estimated.
- "Text me when it's back": collects a phone number with clear consent. **Get legal advice before sending any text.** Text-message marketing is regulated (TCPA in the US, CASL in Canada), and this data is personal data that needs its own protections.
- A quick catch-up prompt after a rush, so busy periods still get logged.

**Depends on:** live stock, so Phase 4 for stores on a connector.

**Done when:** pilot staff log missed sales on most shifts without being reminded, and the founders can show an owner a dollar figure for last month's missed demand that the owner believes.

Phases 5 and 6 can swap if pilot owners ask for the shop floor app first.

## Phase 7. Ask Jambo and intake

**Goal:** the owner asks questions in plain language and gets answers from their own data, and new stock is logged by voice or photo.

- The Ask Jambo page from the second reference image: the bear, the input, suggestion chips, saved chats.
- A language model that answers only by calling tools (query sales, stock, missed demand, forecasts, schedule). It shows its numbers and where they came from, and can draft a recommendation that goes through the normal approve flow.
- The Ask bar on Today.
- **Voice and photo intake:** speak or photograph a delivery, and Jambo turns it into structured items for the owner to confirm before anything is written to the POS.
- An evaluation suite of questions with known answers, run on every change.

**Depends on:** Phases 2 and 3 for something to ask about.

**Done when:** on the evaluation suite Ask Jambo answers correctly at a rate the founders are willing to put in front of owners, and it never states a number that is not in the data.

## Phase 8. Money

**Goal:** the owner sees real profit and cash.

- **Profit and loss** that updates daily: sales, cost of goods, labor, and expenses.
- **Cash after bills due** from real bills and balances (accounting integration with QuickBooks or Xero, and bank data through a provider).
- **Invoices against orders and deliveries:** what was ordered, what arrived, what was billed, duplicate invoices, and credit notes a supplier still owes.
- **Which suppliers make the store money** after freight, delays, returns and credits.
- Month-end close helper: a checklist and the numbers an accountant needs.
- "What drives profit": the few styles, sizes, suppliers and hours that make or lose the most money.

**Depends on:** Phase 5's purchase orders, and an accounting connection.

**Done when:** a pilot owner's monthly profit in Jambo agrees with their accountant's figure within a tolerance the founders set, and every mismatch Jambo flagged between an invoice and a delivery was checked by the owner.

## Phase 9. Scale

**Goal:** Jambo is ready for many stores and for more trust.

- More POS connectors (Square, Clover, then the long tail), and the store's website (starting with Shopify online stores) so online and in-store stock and demand are seen together.
- The one-tap checkout prompt inside the POS, where each POS allows it.
- **Autopilot rules:** the owner lets Jambo carry out small, routine actions on its own, within limits they set, with a daily summary and an undo.
- Multi-store: a store switcher, transfers between stores, an owner's roll-up view.
- Billing and plans, onboarding that needs no founder on a call, an admin console.
- Hardening: audit logs, backups and restore drills, monitoring, rate limits, a security review, and a path to SOC 2 when customers ask for it.

**Done when:** a new store goes from sign-up to its first tested prediction with no founder involved; a restore from backup has been practised; and the security review's findings are closed.

## The store track

- **Now:** talk to independent shoe and apparel store owners in the US and Canada. Show them the Phase 1 demo. Ask how they schedule, buy and mark down today, and what they would pay for. Offer an inventory audit in return for their exported files.
- **January 2027:** the first audits (see the shortest path above).
- **After the gate:** 3 to 5 pilot stores, ideally with at least 2 years of sales history. The POS they use matters less now, because any POS that can export a file will do.
- **Agreements:** a short agreement before any file is sent. It covers what Jambo may do with the data (make that store's audit and predictions), confidentiality, and deleting the data when the store asks. It does not ask for permission to train models on the store's data, because Jambo does not do that. Have a lawyer review it.
- **Rhythm:** a weekly call with each pilot owner. Their reactions to recommendations are as valuable as their data.

## For the YC application

From the founders' earlier research (Dec 2026): YC says about 40% of each batch is just an idea, and a demo video helps. The application page listed the Spring 2027 batch with a Feb 15 deadline. A Summer 2027 deadline was not yet on YC's site (one third-party tracker says April 26, 2027, unconfirmed). Check ycombinator.com/apply for current dates.

What is worth having by the application, in rough order of weight: real owners who received an audit and what it found in dollars; pilot stores using the product; a working demo; and an honest account of the model work (results on public data, what was trained on what, and the plan). Do not claim the simulation-trained models are accurate on real stores before a test on real data shows it.

## A rough order of work

Dates depend on how many hours the founders have, so this is a sequence, not a schedule.

1. Phase 1 and ML-0 continue. Store conversations start now, with the audit as the offer.
2. The audit path: file readers, the arithmetic, forecasts from ML-1, the report. First audits in January 2027 if a store sends files in time.
3. Phase 2, then Phase 3. The first pilots start when the gate is met.
4. Phase 4, then Phases 5 and 6 in the order pilot owners ask for.
5. Phases 7, 8 and 9.

Model research (ML-3 to ML-6) runs beside all of it and holds none of it up.
