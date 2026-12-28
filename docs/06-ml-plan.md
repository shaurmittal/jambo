# The model plan

This is how Jambo builds its own forecasting models. It is written for someone new to machine learning, so it explains the ideas before the steps. Claude Code should read it before any work in `ml/`.

## The short version

- **What a model is.** "Training a model" means showing a program many past examples (this item, this store, this week, these conditions, and what demand turned out to be) until it learns patterns it can apply to new cases. The program is ordinary and free. The examples it learned from and the know-how are the valuable part.
- **Where Jambo's examples come from (decided Dec 27, 2026).** From a simulator: a program that invents thousands of different stores and knows the true demand in each. A model trained that way is then given a real store's history and predicts from it, without being trained on it. This is Jambo's main research strategy, and it is unproven until a test on real data shows that it works. Its four names (synthetic pretraining, domain randomization, sim-to-real evaluation, zero-shot inference) are explained under "Training on simulated data".
- **What a store's data is used for.** Making that store's predictions. By default it trains nothing: no nightly retraining, no model pooled across stores, no fine-tuning on logs.
- **What this means for the moat.** The first plan said the moat was a model trained on every store's data pooled together. That is gone. What is hard to copy now is the simulator, the tests that show what works on real stores, the models that come out of both, and each store's own record of demand that never became a sale.
- **Data made up carelessly is still worthless.** A model trained on a few invented stores learns the inventor's guesses, not how shoppers behave. The simulator has to be very wide, and real data is the judge.
- **Every model must beat simple baselines on a fair test before it goes anywhere near an owner.** Retail forecasting is full of clever models that lose to "same as this week last year". Until Jambo's own model wins a task, the owner gets the best method Jambo is permitted to use, and the product is built so that one can replace the other without changing a page.

## What Jambo needs to predict

| Question | Used for | Level |
| --- | --- | --- |
| How many will we sell (really: how many do customers want)? | Reorders, pre-season buys | Style and color, per store, per week |
| In which sizes? | The size split of every order | Size share within a style family, per store |
| How busy will each hour be? | Staffing | Transactions per store per hour |
| If X is out, what do they buy instead? | Demand transference, what to stock | Pairs of similar items |
| How much more sells at 15%, 25%, 40% off? | Markdowns | Style, by age and season |

Start with the first two. They carry the reorder recommendations, which matter most to an owner. Hourly traffic keeps a simple method until inventory and purchasing work (decided Dec 27, 2026).

## Four ideas that shape everything

### 1. Sales are not demand

A POS records what sold. If size 9 sold out on Tuesday, the POS shows zero sales from Wednesday, and a model trained on sales learns that nobody wants size 9. The model then recommends buying fewer, which causes more stockouts. This is the standard trap, known as **censored demand**.

Jambo's target is **true demand**: sales, plus the demand that was lost while the item was out. Jambo measures the lost part in ways others cannot (staff taps, stock lookups, substitution patterns, "text me" requests), and estimates the rest statistically. Two consequences:

- Jambo must record **daily stock levels** from the day a store connects, because knowing when an item was out is what makes sales data usable.
- Out-of-stock days must be corrected or left out, never treated as "zero demand", in a simulated store's training rows and in a real store's history alike.

### 2. Most of the data is zeros

One size of one shoe in one small store sells zero on most days. This is called **intermittent demand**, and many popular methods handle it badly. Three things help:

- Forecast by **week** and by **style**, where numbers are large enough to see patterns, then split into sizes using the size curve.
- Use methods made for counts and zeros (a Tweedie or Poisson objective, and Croston-style baselines).
- Forecast a **range**, not one number. "We'll probably sell 3, and there's a 1 in 10 chance of 7 or more" is what an order decision needs.

### 3. One model that reads each store's history

A single small store does not have enough history to learn from on its own. The first plan answered that by training one model on every store's data together. Since Dec 27, 2026 the answer is different: the model is trained on thousands of simulated stores, and what it learns there is how to read a history. It learns to tell a seasonal item from a steady one, an empty shelf from a slow week, a launch from a fad. At prediction time it is given the real store's recent sales and stock and works from them. The store's history supplies the facts, and nothing is trained on it.

It also helps with the **cold start**: a brand-new style has no history, but the model can forecast it from its attributes (brand, category, price, season) and from how similar styles in the same store behaved.

What this gives up: a model tuned on a store's own data would probably fit that store better. That is possible only with the store's written consent, on a POS whose terms allow it, and it is not part of the plan.

### 4. Never cheat on the test

The only honest test of a forecasting model is a **backtest**: pretend it is some date in the past, give the model only what was known then, forecast the following weeks, and compare with what happened. Repeat for several dates. Two rules:

- **No peeking.** A feature computed with data from after the forecast date makes a model look brilliant in testing and fail in real use. This mistake, called leakage, is the most common one in forecasting. There must be an automated test for it.
- **Look at two scores, by the day and by four weeks** (decided Dec 28, 2026). One size of one shoe sells 0 or 1 on a day, and which of the two is mostly chance, so a daily score is mostly chance too. On our simulated stores a forecast that knew everything except the later chance beat a one-line rule by only 6% to 12% on the daily score. On the total of each item over 28 days it cut the miss from about 40% to about 20%. So a good model can show itself there, and four weeks of one item is close to what an owner has to know to reorder. The daily score stays, because it shows whether the busy days are in the right place.
- **Always compare with baselines.** In the M5 forecasting competition (Walmart data, about 5,500 teams), only about 7.5% of teams beat a simple exponential-smoothing benchmark. Beating baselines is hard and is the first real milestone.

## The data

### Public data for practice (now)

| Dataset | What it is | Use it for | Caution |
| --- | --- | --- | --- |
| **M5** (Walmart, on Kaggle) | Daily unit sales for 3,049 products in 10 stores over about 5 years, with prices and a calendar of events | Building and testing the whole pipeline. It is the best-studied retail dataset, so results can be checked against published ones. | Groceries and general goods, with no sizes and no stock levels. Read the competition's data terms. Practice only. |
| **H&M Personalized Fashion Recommendations** (Kaggle) | Fashion transactions with article attributes | Fashion seasonality, new styles, attribute features | Online-heavy, no stock data. License not yet checked. |
| **Visuelle 2.0** | A research dataset from a fast-fashion retailer: store-level sales with product images. Its authors describe it as including stock data, which is rare. Confirm when you download it. | New-product forecasting, and practice with stock data | License not yet checked. Many research datasets do not allow commercial use. |

Data whose terms forbid commercial use (M5, H&M, Visuelle) is for practice only, and nothing trained on it ships. Data under a licence that allows commercial use is test data: Jambo's own model is never trained or tuned on it (decided Dec 27, 2026, see ML-5). Each dataset gets a README with its source and license before it is used.

#### What a search on Dec 26 and 27, 2026 found

The search looked for data like Jambo's own: real shoe or apparel stores, with stock levels, under a licence that allows commercial use. Very little exists. "Opened" means the files were downloaded and queried. Everything else was read from its page only, so check it again when you download it.

| Dataset | What it is | Licence | Use it for | Caution |
| --- | --- | --- | --- | --- |
| **Retail Transactions and Stocks Data** (Mendeley, DOI 10.17632/27x8mjm8k4.1). Opened. | Footwear and apparel. 40 stores of one business, 2,326 products, 125,751 daily sales rows and 284,755 stock rows (date ranges with the quantity on hand), Jun 1, 2025 to Apr 24, 2026. Returns, promo and markdown levels, cost. | CC BY 4.0 | Stockouts in footwear, markdowns, forecasting by style. The stock fell by one on the day of a sale in 97% of about 70,000 cases checked. | 11 months only. No size column. No time of day. A sample of the products. About half the product-store-days have no stock row. One unnamed uploader, no paper, so the source cannot be confirmed. |
| **Retail Transactions and Stocks Data** (Zenodo, DOI 10.5281/zenodo.19784493), same uploader, different stores. Opened. | "Apparel & Footwear". 29 stores, 338 products, 491,857 rows (one per store, product and day, including days with no sale), Dec 31, 2023 to Apr 20, 2026. Discounts, last receipt date. | CC BY 4.0 | The only one here with two full years, so seasons can be compared year on year. | About 33,000 units in all, so it is thin. Its stock column does not follow sales (it matched in about 4% of cases checked), so do not use it to find stockouts without working out what it measures. Same unknown source. |
| **VN2 Inventory Planning Challenge** (Zenodo, DOI 10.5281/zenodo.23265416) | Weekly sales with in-stock flags for 599 store-product pairs (297 products, 67 stores) of an anonymous retailer, Apr 2021 to Jun 2024. | CC BY 4.0 | Hidden demand at week level, on real data. | Product type not stated. Small. |
| **FreshRetailNet-50K** (Hugging Face, `Dingdong-Inc/FreshRetailNet-50K`) | Chinese fresh grocery delivery. 898 stores, 863 products, 90 days, hourly sales with every out-of-stock hour marked, discounts, weather. | CC BY 4.0 | Recovering demand hidden by stockouts, hour by hour. | Not apparel. 90 days, so no seasons. Product names hidden, sales rescaled. |
| **UCI Online Retail II** | A UK online gift retailer. 1,067,371 invoice lines with the time of day, Dec 2009 to Dec 2011. | CC BY 4.0 | Hour-of-day patterns and pipeline practice. | Online, partly wholesale, not a shop floor. No stock. |
| **Iowa Liquor Sales** (data.iowa.gov) | Every order by every licensed store in Iowa since 2012, by product and day. | Listed as CC BY 4.0 on some catalog pages and CC0 on others | Testing one model across thousands of real stores. | Not opened. Orders by stores, not sales to shoppers. Not apparel. |
| **US Census Monthly Retail Trade**, shoe stores (FRED series `MRTSSM4482USN`) | Monthly sales of all US shoe stores since 1992, not seasonally adjusted. | US government data | A check on the yearly shape of shoe sales. | One national number a month. Confirm the reuse terms on census.gov. |

A Hugging Face bundle, `LemeBase/hackathon-retail-sets` (CC BY 4.0), repackages the two "Retail Transactions and Stocks" sets and VN2 with renamed columns, and adds one real shop's weekly history. Go to the originals first. **Do not download the bundle:** VN2 is the dataset that stays closed for now (see "Training on simulated data").

Not for a model that ships, as far as their pages and other people's notes say: M5, Favorita, Rossmann and H&M (competition rules; H&M's mirrors say non-commercial and research only), VN1 (the host site's terms say personal, non-commercial use), dunnhumby (academic), Olist (CC BY-NC-SA), Visuelle 2.0 (research). Read each one's own terms before relying on this line.

Skip: most Kaggle sets called "retail inventory" or "fashion retail sales". The ones checked were generated, often saying so only in the description.

### Store data (from the first audit and Phase 2)

What to ask each store for, most important first, and why:

- **Sales lines** with date and time, item, size, price paid, discount, and returns. As much history as the POS has (two or more years shows each season twice).
- **Stock on hand** by item and size.
- **Products:** style, color, size, brand, category, list price, first-received date.
- **What each item cost.**
- **When items were available:** stock history, or the receipts and transfers it can be rebuilt from. Without it, a week with no sales cannot be told apart from an empty shelf.
- **Supplier lead times** and **purchase orders not yet received.**
- **Price history and promotions.**
- **Missed-demand signals** from the shop floor app (Phase 6).
- **Context:** store hours, location, local weather, holidays, school calendars, local events.

Most stores will have only some of this. Every finding says what it needed, and a missing piece switches off the findings that depend on it instead of being guessed.

Rules:

- A store's data is used to make that store's predictions and recommendations. It is not used to train or tune a model, it is not pooled with other stores' data, and it is not passed to anyone.
- Customer names and phone numbers never enter the ML data.
- Store data stays out of git, out of shared notebooks and out of prompts to outside services.
- The store's agreement says all of this, and that the data is deleted when the store asks.

**Which methods count as "not training".** This sorting is Claude's, and a lawyer should confirm it for each POS:

| Kind of method | Examples | Does it learn from the store's data? | Use on store data |
| --- | --- | --- | --- |
| Fixed | Same week last year, averages, an open pretrained model used as it is, Jambo's simulation-trained models | No. It reads the history and predicts. | Yes |
| Fitted on the spot | Exponential smoothing, Croston: a few numbers worked out from one item's history each time a forecast is made, then thrown away | Only for that item's own forecast. Nothing is kept. | Yes for files the owner exported. Confirm for data from a POS API. |
| Trained and kept | A LightGBM model trained on the store's history | Yes | Not by default. Only with the store's written consent, and never on data from a POS whose terms forbid it. |

Testing methods on a store's own history, to choose which one that store gets, is part of serving that store.

### Why not generate the data with an AI?

Founders often ask this. A language model asked to write a million sales rows produces rows that look plausible, following patterns the language model already believes. Training on them teaches the forecasting model those beliefs, with no new information about real shoppers, and it would fail on real stores in ways no test on the same fake data could reveal.

Synthetic data is still useful in three narrow places, and only there:

1. **Testing code:** small fake datasets to check that the pipeline runs.
2. **The stockout simulator** (below): hiding real sales on purpose to test whether Jambo can recover them.
3. **Language tasks:** example sentences for parsing spoken stock intake, where a language model is a fair source of varied phrasing.

### Training on simulated data (decided by the founders on Dec 27, 2026)

This changes the section above. Jambo's own models are trained on simulated data and used on real stores without being trained on them. It is the main research strategy. Four terms describe it:

- **Synthetic pretraining:** the model's training examples come from a program, not from stores.
- **Domain randomization:** the program invents thousands of different businesses, and the rules themselves are drawn at random: how seasonal, how price-sensitive, which hours are busy, and which of these effects exist at all. The aim is that a real store looks like one more variation.
- **Zero-shot inference:** the trained model predicts for a store it has never seen, from that store's history, with no further training.
- **Sim-to-real evaluation:** the model is judged on real data, because doing well on its own simulator proves nothing.

Published forecasting models (ForecastPFN, TempoPFN) were trained this way.

Why: there are no pilot stores yet, public data that fits is small, and some POS companies' developer terms restrict training a model on data that comes through their API (see the note in `docs/05-roadmap.md`, Phase 4). A model whose training never touched a store's data avoids that.

How it differs from the warning above:

- **A program makes the data, not a language model writing rows.** The simulator creates demand first, then stock, sales and money, so it also knows the true demand.
- **Thousands of different businesses, with the rules themselves drawn at random.** A simulator with a few businesses and fixed rules teaches a model those rules, which is the failure the warning describes.
- **The model learns how to read a store's history, and the store's own history supplies the facts.**

There is one simulator. The two founders are building it together in `ml/src/jambo_ml/simulate/`: Ishnoor writes the made-up businesses and their rules, Shaurya writes the runtime that moves a store through time. ML-3 describes it, and the working agreement is `ml/docs/parallel-build-guide.md`.

**The rules of this experiment** (decided Dec 27, 2026):

- **Jambo's own model is trained only on data from this simulator.** No public data and no store's data goes into its training.
- **Then it is frozen:** no further training, tuning or fitting. It is used as it is on stores it has never seen.
- **Real public data only tests.** The Mendeley footwear set and other eligible retail data never train or tune the model, and never set a range in the simulator.
- **One real dataset stays closed for a final test.** It is opened only after the simulator, the model and the scores are frozen. Results on the other real sets are development results and are reported separately. **For now it is the VN2 Inventory Planning Challenge** (Shaurya, Dec 27, 2026). Nobody downloads, opens or reads it, or the Hugging Face bundle that contains it, until then. The choice is not final: if the founders find a better real dataset, such as a pilot store's files, that one can take its place, and the change is recorded in `docs/DECISIONS.md` before anyone opens either.
- **Other people's models are comparisons.** An open pretrained forecasting model may appear next to Jambo's, labelled as such. A method fitted on a real store's own history may be reported only where that is allowed, labelled as a research comparison.
- **The experiment is unproven.** Doing well on its own simulator shows that the simulator and the pipeline work, and nothing more. Only a test on real data is evidence, and none has been run yet.

**The two older simulators are retired** (decided Dec 27, 2026). Both are folders of generated data in `~/Downloads`. They were looked at and counted on Dec 26 and 27, and they are not used for training, for testing or as a starting point for the new one.

| Retired simulator | What it held |
| --- | --- |
| `jambo-retail-simulator` | 10 businesses with 21 locations over three years. Timestamped baskets, daily stock per item, 11,432 purchase orders, 11,375 supplier invoices, credit notes, supplier offers with tiers, minimum orders and case packs, transfers between stores. Its own tests, and a harness that replays a world under a different buying policy. About 29% of demand is lost to empty shelves. |
| `Jambo-Frontier` | 12 businesses in harsher conditions (about 42% of demand lost). Daily sales per item, with no baskets and no time of day. 20,828 purchase orders, 20,163 supplier invoices, credit notes, supplier offers. No transfers. |

Why they were set aside: 10 and 12 businesses with fixed rules are far too narrow to train on. The first one also has known faults. Its README says its replay is exact for buying and stock decisions only: for a price change it draws the random sales again, so two prices cannot be compared exactly. The founders' review found leakage and replay problems as well.

What does not change:

- **Real data is still the judge.** A model trained on simulation reaches an owner only after it beats the baselines on real data it never saw, by the rules in "How a model earns its place". Until then the owner gets the best method Jambo is permitted to use (ML-1).
- **Not every task needs a trained model.** Deadstock, slow movers, broken size runs, money tied up in stock, markdown break-even and real margin are arithmetic. They stay pure functions, and they are tested on cases whose answers are known, the simulator's included.
- **Where a number depends on something the simulator assumed** and the store's own history cannot show (for example how a store that has never marked anything down responds to a markdown), say so to the owner.
- **Never call simulated data realistic or representative.** It is a wide range of possibilities, and the test on real data is the only evidence.
- Files that hold simulated data live under `ml/data/synthetic_v1/`, keep `synthetic` in their name and are never committed. Every result in the leaderboard says what the model was trained on.

## The build order

### ML-0. Learn the craft on public data (start now, alongside Phase 1)

Goal: a working, tested forecasting pipeline and a founder who understands it.

1. **Set up `ml/`:** a Python project managed with `uv`, with `ruff` and `pytest`.

   ```
   ml/
     pyproject.toml
     src/jambo_ml/
       data/        loading and cleaning each dataset
       features/    feature building, with the no-peeking guarantee
       models/      baselines and LightGBM
       backtest/    rolling-origin evaluation
       metrics/     MASE, WRMSSE, four-week miss, pinball loss, bias
       simulate/    the stockout simulator and the inventory simulation
     tests/
     notebooks/     for looking at data only
     results/leaderboard.csv
     data/          gitignored
   ```

2. **Load M5** and look at it: plot a few products, count the zeros, see the weekly and yearly patterns. Start with one store and one department so everything runs in seconds on a laptop.
3. **Build the backtest harness** first, before any model. Rolling origin: several cut-off dates, a 28-day horizon to match M5, the same folds for every model.
4. **Baselines:** seasonal naive (same day last week, same week last year), moving average, exponential smoothing, and Croston or TSB for intermittent series. The `statsforecast` library has fast versions. Since Dec 28, 2026 there is an eleventh: the last 28 days, with one number per store for how much busier or quieter its weekends are. That number is learned from every day so far. Without it, a model that has learned only that weekends differ would look like progress.
5. **Metrics:** MASE (error relative to a naive forecast, so it compares across items), WRMSSE (the M5 metric, to check against published results), bias (do we forecast too high or too low overall), and pinball loss for ranges. Added on Dec 28, 2026: the **four-week miss**. For each item, take the units forecast for 28 days and the units that happened. Add up the sizes of all the misses, and divide by all the units that happened. 0% is perfect, and forecasting nothing gives 100%. It is written to `results/four_week_scores.csv`, next to the leaderboard. On simulated stores the results can also show the **yardstick**: the score of a forecast that was told everything about the store but the later chance. It is not a method and no model is expected to beat it. The distance between it and the best baseline is what there is to win.
6. **First real model: LightGBM**, the method the top M5 teams used. One global model across all series, with features such as recent sales (lags and rolling averages), calendar and events, price and price changes, and item, department and store identifiers. Use a Tweedie objective for the many zeros.
7. **Ranges:** train quantile versions (for example the 10th, 50th and 90th percentiles).
8. **The stockout simulator.** M5 has no stock data, so create the problem on purpose: pick items and periods, pretend they sold out (set sales to zero from a random day), and keep the true sales aside. Then test methods for recovering true demand: excluding out-of-stock days, filling them from the item's usual pattern, and estimating from similar items. Because the truth is known, each method can be scored. This is direct practice for Jambo's core problem and a good thing to show investors.
9. **Scale up** to all of M5 once the pipeline is right.

Done when: the LightGBM model clearly beats every baseline on the backtest, the result is in the leaderboard file with the settings that produced it, the leakage test passes, and Shaurya can explain each step to someone else.

**Changed on Dec 27, 2026.** ML-0 is also run on the Mendeley footwear set, as real data with stock levels (see `docs/DECISIONS.md`, "ML track"). It was also going to score stockout recovery against the two older simulators' answer keys. They are retired, so that part waits for the new simulator's hidden layer (ML-3). Step 8 works without it. Steps 1 to 5 are done. ML-1 needs only those, so steps 6 to 9 can follow ML-1 if the January audit comes first. Everything ML-0 built (the backtest harness, the scores, the baselines, the leaderboard) is kept and is what every later step is tested with.

After ML-0 the work splits in two. **ML-1 and ML-2 serve the product**, and the first pilot depends on them. **ML-3 to ML-6 are research** into Jambo's own models. They run beside the product and can continue long after the first pilots. No phase of the roadmap waits for them.

### ML-1. Predictions from a store's own history (the January audit, then Phase 3)

Goal: given one store's files, produce tested predictions with the best method Jambo is permitted to use, and say how far to trust them.

- **A model interface.** Every method, from "same week last year" to Jambo's own model, takes a history and a horizon and returns a range. Each has a name, a version, what it was trained on (nothing, simulated data, public data, or an open model's own pretraining) and its kind from the table under "Store data". The product and the audit only ever call the interface, so a better model can replace a baseline later without changing either.
- **A data audit for each store:** how much history, how clean the catalog is, how many days out of stock, how seasonal, and what is missing.
- **Per-store testing.** Hide the store's most recent weeks, predict them with every permitted method, and compare. The winner for each task is used for that store, and the result is saved with the forecasts.
- **Style and week** level first, as a range.
- **Size shares:** the share of each size within a style family, smoothed toward the average across similar styles in the same store so small numbers do not produce wild shares, and corrected for stockouts, since a sold-out size looks unpopular.
- **Stockout handling:** days out of stock are left out or filled in, never read as "nobody wanted it". Lost sales are estimated from the item's usual rate and marked as estimates.
- **An open pretrained time-series model used as it is** (for example Chronos or TimesFM) is one of the candidates. Check its licence and what it was pretrained on before using it.
- **Knowing when not to answer.** Too little history, a pattern unlike anything in the tests, or a range too wide to act on: the output says so. "Nothing worth doing here" is a valid result.
- **The audit command:** files in, report out (see "The shortest path" in `docs/05-roadmap.md`). The arithmetic it uses (deadstock, slow movers, money tied up, broken size runs, lost sales, reorder quantities, markdown break-even) is tested on cases whose answers are known: small files made by hand first, and stores from the simulator once it can export them (S4 in ML-3).

Done when: on the Mendeley set and on a made-up store whose answers are known (files made by hand, or a store from the simulator once it can export one), the audit runs from files to report with no hand editing; its dead-stock and lost-sales figures are scored against the known answers; the per-store test picks a method for each task and records why; and one real store's audit has been read by a founder before it was sent.

### ML-2. Forecasts in the product (Phase 3)

Goal: forecasts are written every night without help, and the product uses them.

- A nightly job: read new data, score with the method chosen for each store and task, write forecasts with a `model_version`. **Nothing is retrained on store data.** The per-store test is run again on a schedule (for example monthly), and a change of method is recorded.
- **Checks before publishing:** if tonight's forecasts fail sanity checks (wild jumps, missing stores), keep yesterday's and alert the founders.
- **Monitoring:** forecast against actual per store, every week. Accuracy that drifts triggers a look.
- A **model registry:** every method and model is saved with what it was trained on, its code version and its test results, so any forecast can be traced and any model rolled back.
- Forecasts carry ranges, and the order logic uses them.
- **Swapping.** A new model replaces the one in use for a task only after it wins on the shared tests and in a shadow run (forecasting alongside the live one without being used). No page changes when it does.

Done when: two weeks of nightly runs with no manual fixes; live accuracy close to the per-store test; and the method for one task has been swapped on a test store without touching the web app.

### ML-3. The store simulator (research)

Goal: a made-up store can be run through time, and what the run writes down can be trusted.

- **Two halves, one simulator,** in `ml/src/jambo_ml/simulate/`. Ishnoor writes the made-up businesses and their rules in `simulate/world/`. Shaurya writes the runtime, which is everything else under `simulate/`. The working agreement, `ml/docs/parallel-build-guide.md`, says who owns which file and what each part must prove.
- **Four checkpoints.** S1 is done (Dec 27, 2026). `docs/STATUS.md` says how far the others are.

  | Checkpoint | What it adds |
  | --- | --- |
  | S1 | One store, two sizes, requests written by hand, a checkout, and separate observed and hidden outputs. |
  | S2 | Visits and requests made from Ishnoor's store profiles, his calendar and his shopper rules, for one week end to end. Replay: running the same week again with one thing changed. |
  | S3 | Buying, deliveries, markdowns, returns, stock errors and recounts. Two stores for 90 days. |
  | S4 | The money side, the export to files (Parquet, a compact format for large tables), checks on every column, measurements of time and memory, and the data card. |

- **Two layers.** The observed layer is what the store's own systems would show. The hidden layer is the truth: what each shopper wanted and what was really on the shelf. Nothing hidden ever reaches a model's input, and a test enforces that (it exists since S1).
- No model is trained in this step.

Done when: S1 to S4 pass the tests in the guide. In particular, every request has exactly one outcome; two stores run for 90 days and the stock adds up for every variant and day; and running the same case twice gives the same rows.

### ML-4. Larger and wider runs (research)

Goal: training data wide enough that a real store looks like one more variation.

- This is the simulator from ML-3 with more stores, more days and more variety. It is not a second one.
- **Grow in steps, and look at each run before the next:** 2 stores for 7 days, then 2 for 90, then 32 for 365. The last one tests time, memory and disk on a 16 GB laptop. These runs are for finding faults. They do not say how much data a model needs, which is not known yet.
- **Write down for each run:** time taken, peak memory, disk space per store and year, the share of periods with no sales, how long stockouts last, how often shoppers take a substitute, how much of the sales a few sizes make up, and how much stores differ. Include a run with each optional effect switched off.
- Then thousands of businesses, each with its own rules drawn at random from wide ranges.
- **Randomize the mechanisms, not only their settings:** which effects exist at all, and the mathematical form each takes. For example seasonality that adds or that multiplies, different count distributions, different shapes of price response, different ways a product's life rises and falls.
- Cover: weekly and yearly seasonality, holidays, weather, trend, price and promotions, size curves, hour-of-day and day-of-week shapes, substitution, returns, owner buying habits and record-keeping errors.
- Counts with many zeros and bursts. Stock that runs out, with the truth in a separate layer. Levels that add up: size within style, style within store.
- The supplier and money side in the same world: offers with tiers, minimum orders, cartons and fixed size packs, lead times, short and late deliveries, invoices that do and do not match, credit notes, payment terms, and a cash balance that limits what can be bought.
- **Replay:** customers, weather and suppliers come from their own random streams, so the same world can be run again with different decisions and the money compared exactly, for price decisions too.
- **Decision quality.** Run a policy (Jambo's recommendations, or a simple rule such as "reorder what sold last month") through a replayed world in which customers, weather and suppliers behave identically, and report in dollars: sales lost to empty shelves, dead stock, gross margin, cash tied up in stock, what holding the stock cost, and what purchasing cost against what it returned.
- A data card that lists every randomized setting, its range, and its source or the word "assumption". It also says what the simulator cannot do.
- Measure the gap to real data: whether a classifier can tell simulated series from real ones, and whether the real sets' share of zeros, spread and seasonality fall inside the generated ranges. The dataset kept closed for the final test is left out of this.
- Do not tune the generator by looking at the test sets. The gap is reported, and no real test set, the Mendeley set included, is ever used to choose a range.

Done when: the three smaller runs have been made, measured and looked at; one seed writes at least a thousand businesses and the same seed writes the same files again; the data card is complete; the real test sets' share of zeros, spread and seasonality fall inside the generated ranges, or each gap is listed; replaying one world under two policies is exact for buying, stock and price decisions; and one table compares at least three policies in dollars.

### ML-5. The frozen model on real stores (research)

Goal: find out, task by task, whether a model trained only on simulation beats what the product already uses.

**The first question:** can a frozen model, trained only on generated examples, forecast next week's sales per style and color on real stores it has never seen?

**A second question, scored separately:** how well does it estimate demand when sales were capped by stock? Real sales during a stockout cannot show how much demand was truly lost. So this is scored in two ways: on the simulator, where the truth is known, and on real periods that were in stock, by hiding sales the store did make and seeing whether the model gets them back. The second way is a stand-in for lost demand, and every result from it is labelled as a stand-in. The output is a range, and "not enough information" is an allowed answer.

Run these as separate, labelled experiments and never blend their results:

| Experiment | Trained on | What it is for |
| --- | --- | --- |
| A | Simulated data only | Jambo's own model. This is the experiment. |
| B | Simulated data plus public data whose licence allows commercial use | Removed for now (see "Removed on Dec 27, 2026"). |
| C | An open pretrained model, with no further training | A comparison. |
| D | An open pretrained model, further trained on simulated data | A comparison only, and not needed for the first question. |
| E | The real test set's own earlier history, where its licence allows | A research comparison. It shows what real data buys. Nothing from it goes into A. |

Only A may be called "trained on simulation alone". D may not, because the open model's own pretraining probably used real data.

- **Order of work:** train and choose settings on simulated stores, keeping some simulated stores back to check on. Freeze the model. Test it on the real development sets. When the simulator, the model and the scores are all frozen, open the closed dataset once for the final test.
- **Compare on the same rolling forecast dates** with recent averages, a seasonal baseline where the history is long enough, Croston-style forecasts, and an open pretrained model whose licence allows it, used frozen (C).
- **Scores, by store and by sales volume:** the four-week miss next to the daily score, the size of the errors in units (the median or the mean absolute error), bias, quantile loss (how good the forecast range is, the same thing as pinball loss) and interval coverage (how often the real number falls inside the range). Weeks that were in stock are scored separately.
- **Use only what a real dataset has.** The Mendeley set has no size column, so sizes are not tested on it. Never make up a missing field. Check each dataset's licence, its fields and when each value would have been known before testing on it.
- **Kinds of model for A, cheapest first:** a LightGBM model trained on simulated stores with features worked out from each series' own history (runs on a laptop), then a model trained from scratch in the style of ForecastPFN. Move to the second only when the cheaper one has been tried.
- **Tasks, in order:** weekly sales per style and color; recovering demand hidden by stockouts; size shares; markdown response; what customers buy instead; supplier lead times. Hourly traffic comes last. A good weekly sales result says nothing about markdowns, lost demand or staffing. Each of those needs its own test.
- **Markdown response has three levels.** Level 1 is arithmetic and needs no model: the break-even for a given discount. Level 2 estimates the response from the store's own past price changes, as a wide range. Level 3 separates the effect of the price from weather, holidays and season moving at the same time, which needs clean variation in the history or experiments the owner agrees to. Simulation knows the true effect, so use it to test whether a method finds it.
- Whatever wins, the owner still approves every recommendation.

Done when: for the first question, A, C and the baselines are in the leaderboard on the same real test data, with E where it is allowed; the final test on the closed dataset has been run once; the result says plainly which won; and if A beat the baselines, it has replaced the earlier method through ML-2's swap. A loss, written up, also finishes this step for that task.

### ML-6. From forecasts to decisions (research, then product)

Goal: the recommendations are judged in dollars.

- **Order quantities** from demand ranges, lead times, pack sizes, the cash available, and the cost of running out against the cost of overstock.
- **Supplier offers, cartons and buying with limited cash:** arithmetic and optimizers on top of the forecast (Phase 5), scored here by replay.
- **Markdowns** at levels 2 and 3.
- **A store's own replay:** run that store's history again with Jambo's policy against what the store did, and report lost sales avoided and stock reduced. It uses only that store's data, for that store's report.
- **Outcomes** of approved and skipped recommendations are reported per store. They do not train a model.
- **Staffing optimization:** a solver (for example OR-Tools) that builds shifts from the hourly forecast, availability and labor rules, in place of the Phase 1 rule. Last, after inventory and purchasing.

Done when: each kind of recommendation has a replay score in dollars against a simple rule in the simulator, and each pilot store's report shows what happened after its approved and skipped recommendations.

### Removed on Dec 27, 2026

- **The pooled model** (the old ML-3): one model trained on every store's data.
- **Weekly retraining on store data** (in the old ML-2).
- **Learning from decisions:** using approvals and skips as training signal (in the old ML-4, which is now ML-6).
- **Fine-tuning language models on store logs.**

Any of these could return only with the store's written consent, POS terms that allow it, a lawyer's confirmation, and a founders' decision recorded in `docs/DECISIONS.md`.

Removed the same day, when the founders settled how the model is trained:

- **Training on simulated data plus permitted public data** (experiment B in ML-5). Removed for now, so that real data stays a clean test. It could return only with a founders' decision recorded in `docs/DECISIONS.md`.
- **The two older simulators,** `jambo-retail-simulator` and `Jambo-Frontier`: as test benches (the old ML-3), as the base of the wide generator (the old ML-4) and as a separate check on the model (the old ML-5). Nothing new is built on them. The reasons are under "Training on simulated data".

## How a model earns its place

Required:

1. It beats the simple baselines (same week last year, averages, Croston-style methods) on real data it was not trained on, at the level decisions are made. If it does not, the owner gets the baseline, which is free and easier to explain.
2. Its bias is near zero overall and for the main categories.
3. It passes the leakage test.
4. Its results are in the leaderboard with everything needed to reproduce them, including what it was trained on and which experiment it belongs to.
5. For a store: it wins that store's own hidden-weeks test among the methods Jambo is permitted to use there.
6. For changes to a live model: it beats the current one on the shared tests and in a shadow run before it replaces it.

Reported, not required:

- How it compares with an open pretrained model used as it is, and with a model trained on the real test set's own history. These show where Jambo stands. Beating them is not a condition for shipping.
- **Decision quality in dollars,** from the replays in ML-4: sales lost to empty shelves, dead stock, gross margin, cash tied up, holding cost and purchasing economics. A model with a slightly worse error score that leads to better decisions is the better model.

Report results as they are. A new model that loses is a useful result and goes in the leaderboard too.

## Tools and cost

- **Language:** Python. **Libraries:** pandas or polars, LightGBM, statsforecast, scikit-learn, pytest.
- **Compute:** a laptop is enough for ML-0 to ML-4 and for the LightGBM route in ML-5. Further training an open pretrained model, or training one from scratch, needs a GPU. Rent one for the experiment, and only after the cheaper route has been tried.
- **Tracking:** a CSV leaderboard at first. Move to an experiment tracker (for example MLflow) when there are too many runs to follow by hand.
- **Running in production:** scheduled batch jobs that read from and write to Postgres. No live prediction service is needed, because forecasts are made overnight. No training happens in production.

## The language side

Jambo's language features (explaining recommendations, parsing spoken stock intake, Ask Jambo) follow a different path from the forecasting models:

1. **Evaluation sets first.** For each task, collect examples with known good answers before building the feature. The founders write them, or they come from logs only where the store's agreement and its POS terms allow that.
2. **Start with a frontier model through an API.** It is the fastest way to a good product, and the language layer never produces numbers on its own, so the model behind it is replaceable.
3. **Log everything** (without customer personal data): inputs, tool calls, outputs, and whether the owner accepted the result. The log is a record for the store and for finding faults.
4. **No fine-tuning on store logs** (decided Dec 27, 2026). If a narrow, high-volume task ever needs a tuned open-weight model, its training examples are written or generated for that purpose, and it replaces the frontier model only when it matches it on the evaluation set at lower cost.

The split was agreed in outline on Dec 22, 2026: proprietary models for retail decisions, frontier models for hard reasoning, open-weight models for language tasks that can be customized. The Dec 27 decision changed what the first and third are trained on, not the split.

## What to say about the models, honestly

- Now: "We have a tested forecasting pipeline, baseline results on public retail data, and the first step of a store simulator that knows what every shopper wanted."
- With audits: "For these stores we found this much dead stock and this much lost to empty shelves, and our forecasts for their most recent weeks were this close."
- With research results, and only when a test shows it: "A model trained only on simulated stores scores this on real footwear data it never saw, against this for the standard methods."

Say which experiment a result came from. A model built on an open pretrained model is not "trained only on simulation". Do not call the simulated data realistic. Do not claim "best in the world" before there is a comparison that shows it.
