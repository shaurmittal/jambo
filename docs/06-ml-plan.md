# The model plan

This is how Jambo builds its own forecasting models. It is written for someone new to machine learning, so it explains the ideas before the steps. Claude Code should read it before any work in `ml/`.

## The short version

- The founders want Jambo's moat to be its own AI, and the part that can truly be a moat is the **demand forecasting model**, because it is trained on data nobody else has: what customers wanted, including what they could not buy.
- "Training a model" means showing a program many past examples (this item, this store, this week, these conditions, and what demand turned out to be) until it learns patterns it can apply to new cases. The program is ordinary and free. **The data and the know-how are the valuable part.**
- Data made up carelessly is worthless. A model trained on a few invented stores learns the inventor's guesses, not how shoppers behave. The first plan was therefore: practice on public retail data, then switch to pilot-store data. On Dec 27, 2026 the founders added a second route and made it the main one: train on a wide, randomized simulation and test on real data (see "Training on simulated data" below).
- Every model must beat simple baselines on a fair test before it goes anywhere near an owner. Retail forecasting is full of clever models that lose to "same as this week last year".

## What Jambo needs to predict

| Question | Used for | Level |
| --- | --- | --- |
| How many will we sell (really: how many do customers want)? | Reorders, pre-season buys | Style and color, per store, per week |
| In which sizes? | The size split of every order | Size share within a style family, per store |
| How busy will each hour be? | Staffing | Transactions per store per hour |
| If X is out, what do they buy instead? | Demand transference, what to stock | Pairs of similar items |
| How much more sells at 15%, 25%, 40% off? | Markdowns | Style, by age and season |

Start with the first three. They carry the reorder and staffing recommendations.

## Four ideas that shape everything

### 1. Sales are not demand

A POS records what sold. If size 9 sold out on Tuesday, the POS shows zero sales from Wednesday, and a model trained on sales learns that nobody wants size 9. The model then recommends buying fewer, which causes more stockouts. This is the standard trap, known as **censored demand**.

Jambo's target is **true demand**: sales, plus the demand that was lost while the item was out. Jambo measures the lost part in ways others cannot (staff taps, stock lookups, substitution patterns, "text me" requests), and estimates the rest statistically. Two consequences:

- Jambo must record **daily stock levels** from the day a store connects, because knowing when an item was out is what makes sales data usable.
- Training rows from out-of-stock days must be corrected or excluded, never treated as "zero demand".

### 2. Most of the data is zeros

One size of one shoe in one small store sells zero on most days. This is called **intermittent demand**, and many popular methods handle it badly. Three things help:

- Forecast by **week** and by **style**, where numbers are large enough to see patterns, then split into sizes using the size curve.
- Use methods made for counts and zeros (a Tweedie or Poisson objective, and Croston-style baselines).
- Forecast a **range**, not one number. "We'll probably sell 3, and there's a 1 in 10 chance of 7 or more" is what an order decision needs.

### 3. One model for all stores, then tuned to each

A single small store does not have enough history to learn from on its own. A **global model** is trained on every store's data together, with features that describe the store and the item, so it learns patterns that hold across stores (how boots sell when it turns cold, how a new colorway takes off). It is then calibrated to each store. This is why every new store makes the model better for all stores, and why a competitor who starts later is behind.

It also solves the **cold start**: a brand-new style has no history, but the model can forecast it from its attributes (brand, category, price, season) and from how similar styles behaved.

### 4. Never cheat on the test

The only honest test of a forecasting model is a **backtest**: pretend it is some date in the past, give the model only what was known then, forecast the following weeks, and compare with what happened. Repeat for several dates. Two rules:

- **No peeking.** A feature computed with data from after the forecast date makes a model look brilliant in testing and fail in real use. This mistake, called leakage, is the most common one in forecasting. There must be an automated test for it.
- **Always compare with baselines.** In the M5 forecasting competition (Walmart data, about 5,500 teams), only about 7.5% of teams beat a simple exponential-smoothing benchmark. Beating baselines is hard and is the first real milestone.

## The data

### Public data for practice (now)

| Dataset | What it is | Use it for | Caution |
| --- | --- | --- | --- |
| **M5** (Walmart, on Kaggle) | Daily unit sales for 3,049 products in 10 stores over about 5 years, with prices and a calendar of events | Building and testing the whole pipeline. It is the best-studied retail dataset, so results can be checked against published ones. | Groceries and general goods, with no sizes and no stock levels. Read the competition's data terms. Practice only. |
| **H&M Personalized Fashion Recommendations** (Kaggle) | Fashion transactions with article attributes | Fashion seasonality, new styles, attribute features | Online-heavy, no stock data. License not yet checked. |
| **Visuelle 2.0** | A research dataset from a fast-fashion retailer: store-level sales with product images. Its authors describe it as including stock data, which is rare. Confirm when you download it. | New-product forecasting, and practice with stock data | License not yet checked. Many research datasets do not allow commercial use. |

Nothing trained on public data ships to customers. Public data is for learning the craft and building the tooling, and each dataset gets a README with its source and license before it is used.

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

A Hugging Face bundle, `LemeBase/hackathon-retail-sets` (CC BY 4.0), repackages the two "Retail Transactions and Stocks" sets and VN2 with renamed columns, and adds one real shop's weekly history. Go to the originals first.

Not for a model that ships, as far as their pages and other people's notes say: M5, Favorita, Rossmann and H&M (competition rules; H&M's mirrors say non-commercial and research only), VN1 (the host site's terms say personal, non-commercial use), dunnhumby (academic), Olist (CC BY-NC-SA), Visuelle 2.0 (research). Read each one's own terms before relying on this line.

Skip: most Kaggle sets called "retail inventory" or "fashion retail sales". The ones checked were generated, often saying so only in the description.

### Store data (from Phase 2)

What to collect from each pilot store, and why:

- **Sales lines** with timestamps, item, size, price paid, discount, and returns. As much history as the POS has (two or more years lets the model see each season twice).
- **Catalog:** style, color, size, brand, category, cost, list price, first-received date.
- **Daily stock snapshots** from day one.
- **Price history and promotions.**
- **Missed-demand signals** from Phase 3. This is the proprietary part.
- **Context:** store hours, location, local weather, holidays, school calendars, local events.

Rules: customer names and phone numbers never enter the ML data. Store data is confidential and stays out of shared notebooks and outside services. The pilot agreement must allow pooled, anonymized use for training.

### Why not generate the data with an AI?

Founders often ask this. A language model asked to write a million sales rows produces rows that look plausible, following patterns the language model already believes. Training on them teaches the forecasting model those beliefs, with no new information about real shoppers, and it would fail on real stores in ways no test on the same fake data could reveal.

Synthetic data is still useful in three narrow places, and only there:

1. **Testing code:** small fake datasets to check that the pipeline runs.
2. **The stockout simulator** (below): hiding real sales on purpose to test whether Jambo can recover them.
3. **Language tasks:** example sentences for parsing spoken stock intake, where a language model is a fair source of varied phrasing.

### Training on simulated data (decided by the founders on Dec 27, 2026)

This changes the section above. The founders decided to train Jambo's models on simulated data and use them on real stores without retraining. The approach is called sim-to-real transfer, and published forecasting models (ForecastPFN, TempoPFN) were trained this way.

Why: there are no pilot stores yet, public data that fits is small, and some POS companies' developer terms restrict training a model on data that comes through their API (see the note in `docs/05-roadmap.md`, Phase 2). A model whose training never touched a store's data avoids that.

How it differs from the warning above:

- **A program makes the data, not a language model writing rows.** The simulator creates demand first, then stock, sales and money, so it also knows the true demand.
- **Thousands of different businesses, with the rules themselves drawn at random** (how seasonal, how price-sensitive, which hours are busy). This is called domain randomization. The aim is that a real store looks like one more variation. A simulator with a few businesses and fixed rules teaches a model those rules, which is the failure the warning describes.
- **The model learns how to read a store's history, and the store's own history supplies the facts.** At prediction time the model is given the store's recent sales and stock and works from them. It is not retrained on them.

What does not change:

- **Real data is still the judge.** A model trained on simulation reaches an owner only after it beats the baselines on real data it never saw, by the rules in "How a model earns its place". The real test sets are the public ones in the table above, and pilot stores' data where the store and its POS terms allow that use.
- **Not every task needs a trained model.** Deadstock, slow movers, broken size runs and real margin are arithmetic. They stay pure functions, and the simulator is their test bench.
- **Where a number depends on something the simulator assumed** and the store's own history cannot show (for example how a store that has never marked anything down responds to a markdown), say so to the owner.
- Files that hold simulated data keep `synthetic` in their name, and every result in the leaderboard says what the model was trained on.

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
       metrics/     MASE, WRMSSE, pinball loss, bias
       simulate/    the stockout simulator and the inventory simulation
     tests/
     notebooks/     for looking at data only
     results/leaderboard.csv
     data/          gitignored
   ```

2. **Load M5** and look at it: plot a few products, count the zeros, see the weekly and yearly patterns. Start with one store and one department so everything runs in seconds on a laptop.
3. **Build the backtest harness** first, before any model. Rolling origin: several cut-off dates, a 28-day horizon to match M5, the same folds for every model.
4. **Baselines:** seasonal naive (same day last week, same week last year), moving average, exponential smoothing, and Croston or TSB for intermittent series. The `statsforecast` library has fast versions.
5. **Metrics:** MASE (error relative to a naive forecast, so it compares across items), WRMSSE (the M5 metric, to check against published results), bias (do we forecast too high or too low overall), and pinball loss for ranges.
6. **First real model: LightGBM**, the method the top M5 teams used. One global model across all series, with features such as recent sales (lags and rolling averages), calendar and events, price and price changes, and item, department and store identifiers. Use a Tweedie objective for the many zeros.
7. **Ranges:** train quantile versions (for example the 10th, 50th and 90th percentiles).
8. **The stockout simulator.** M5 has no stock data, so create the problem on purpose: pick items and periods, pretend they sold out (set sales to zero from a random day), and keep the true sales aside. Then test methods for recovering true demand: excluding out-of-stock days, filling them from the item's usual pattern, and estimating from similar items. Because the truth is known, each method can be scored. This is direct practice for Jambo's core problem and a good thing to show investors.
9. **Scale up** to all of M5 once the pipeline is right.

Done when: the LightGBM model clearly beats every baseline on the backtest, the result is in the leaderboard file with the settings that produced it, the leakage test passes, and Shaurya can explain each step to someone else.

### ML-1. First models on store data (when 1 to 3 pilot stores are connected)

Goal: find out what real footwear and apparel data looks like, and beat the baselines on it.

- A data audit for each store: how much history, how clean the catalog is, how many stockout days, how seasonal.
- The same pipeline, pointed at store data, at **style and week** level first.
- **Size curves:** the share of each size within a style family, per store, smoothed toward the average across similar styles so small numbers do not produce wild shares. Corrected for stockouts, since a sold-out size looks unpopular.
- **Hourly traffic** per store: transactions by hour from history, weekday, season, weather, holidays. This replaces the seeded forecast behind the Schedule page.
- Stockout handling for real, using stock snapshots once enough have accumulated, and the missed-demand signals as they arrive.
- Compare against a pretrained time-series model (open models such as Chronos or TimesFM) used as-is. These need no training and are the bar a custom model must clear on Jambo's own data.

Done when: for each pilot store there is a backtest table, model against baselines, and the model wins at the level used for decisions.

### ML-2. Forecasts in the product (Phase 4)

Goal: the models run every night without help and the product uses them.

- A nightly job: pull new data, rebuild features, retrain weekly and score daily, write forecasts with a `model_version`.
- **Checks before publishing:** if tonight's forecasts fail sanity checks (wild jumps, missing stores), keep yesterday's and alert the founders.
- **Monitoring:** forecast against actual per store, every week. Accuracy that drifts triggers a look.
- A **model registry:** every trained model is saved with its data version, code version and backtest results, so any forecast can be traced and any model rolled back.
- Forecasts carry ranges, and the order and staffing logic uses them.

Done when: two weeks of nightly runs with no manual fixes, and live accuracy close to backtest accuracy.

### ML-3. The pooled model (around 20 to 50 stores)

Goal: one model across all stores that beats per-store models, especially for new stores and new styles.

- Train globally across stores with store and item attributes. Check, store by store, that pooling helps and never hurts a store badly.
- **Cold start:** forecast new styles from attributes, and new stores from similar stores, and measure how fast accuracy improves in a store's first weeks. This number is the proof of the data moat.
- **Reconciliation:** make size, style, category and store forecasts add up to each other.
- **Demand transference model:** from stockout periods and logged substitutions, estimate for each item which others pick up its demand and how much is lost entirely.
- Decide with evidence whether deeper models (for example sequence models) earn their extra cost over gradient-boosted trees.

### ML-4. From forecasts to decisions

Goal: the models recommend what to do, and are judged in dollars.

- **Order quantities** from demand ranges, lead times, pack sizes and the cost of running out against the cost of overstock.
- **Markdown response:** how sales react to price cuts by item age and season, learned from the price history and from approved markdowns.
- **Staffing optimization:** a solver (for example OR-Tools) that builds shifts from the hourly forecast, availability and labor rules, in place of the Phase 1 rule.
- **Learning from decisions:** every approve, edit and skip, with its outcome, becomes training signal for which recommendations to make and how to present them.
- **Inventory simulation:** replay history with Jambo's policy against what the store did, and report lost sales avoided and stock reduced. This is the number owners and investors care about.

## How a model earns its place

1. It beats the baselines on the shared backtest, at the level decisions are made.
2. Its bias is near zero overall and for the main categories.
3. It passes the leakage test.
4. Its results are in the leaderboard with everything needed to reproduce them.
5. For changes to a live model: it beats the current model on the backtest and in a shadow run (forecasting alongside the live model without being used) before it replaces it.

Report results as they are. A new model that loses is a useful result and goes in the leaderboard too.

## Tools and cost

- **Language:** Python. **Libraries:** pandas or polars, LightGBM, statsforecast, scikit-learn, pytest.
- **Compute:** a laptop is enough for ML-0 and ML-1. Gradient-boosted trees train on a CPU. No GPU is needed until, and unless, deep models prove their worth.
- **Tracking:** a CSV leaderboard at first. Move to an experiment tracker (for example MLflow) when there are too many runs to follow by hand.
- **Running in production:** scheduled batch jobs that read from and write to Postgres. No live prediction service is needed, because forecasts are made overnight.

## The language side

Jambo's language features (explaining recommendations, parsing spoken stock intake, Ask Jambo) follow a different path from the forecasting models:

1. **Evaluation sets first.** For each task, collect examples with known good answers before building the feature.
2. **Start with a frontier model through an API.** It is the fastest way to a good product, and the language layer never produces numbers on its own, so the model behind it is replaceable.
3. **Log everything** (without customer personal data): inputs, tool calls, outputs, and whether the owner accepted the result.
4. **Fine-tune open-weight models later,** for narrow, high-volume tasks, once the logs hold thousands of good examples. Switch only when the fine-tuned model matches the frontier model on the evaluation set at lower cost.

This order was agreed in outline on Dec 22, 2026: proprietary models for retail decisions, frontier models for hard reasoning, open-weight models for language tasks that can be customized.

## What to say about the models, honestly

- Now: "We have a tested forecasting pipeline, results on public retail data, and a method for recovering demand hidden by stockouts."
- With pilots: "On our pilot stores' data, our model beats these baselines by this much, and here is the missed demand it found."
- With scale: "A new store gets accurate forecasts in this many weeks because of what the model learned from the others."

Do not claim "best in the world" before there is a comparison that shows it.
