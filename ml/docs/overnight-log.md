# Overnight build log, 27 Dec 2026

Shaurya's instruction (about 02:45 IST): keep building the simulator all night, decide things without asking, record every decision for review in the morning, push to GitHub often so Ishnoor's Codex session can keep up, and start generating data. Claude (Fable 5.2) orchestrates, and Opus subagents build.

**Rules for the night.** Work only in this folder (`../jambo-shaurya-sim`, branch `shaurya/simulation`). Never touch the main folder, never push to `main`, never force-push, never edit `simulate/world/`, `tests/world/` or `docs/world/`. Generated data goes under `ml/data/synthetic_v1/` and is never committed. No model training before the data has been looked at.

## Read this first (written at 07:15, kept current)

- **19:13, Dec 27: mixed-size cartons and supplier bills that can be wrong are merged behind two more switches** (`7010fd1`, `--cartons` and `--supplier-bills`, off by default; 1,779 tests pass, the reference fingerprint is unchanged). The rule for taking a carton fires only 15 times in 32 store-years, and Ishnoor's GPT is asked how an owner should decide. The checks lane showed that selling rarely explains most of the classifier's score by itself; on products that sell equally often on both sides it still tells real from ours at 0.67 to 0.69, so a smaller difference in how sales move remains.
- **18:45, Dec 27: a throwaway classifier tells real products from ours about 19 times in 20** (AUC 0.94 to 0.96 on how sales move, 0.93 on how much sells; the checks lane's `tell_apart`, run here on the real rows, stores held out whole, four split seeds). That is the second half of ML-4's gap measurement, and it says the same as the first: our products sell far more often than a real store's. The checks lane's commits up to `bd813bc` are merged (`e620a8c`, 1,711 tests pass). Row 6 of the variety gate was narrowed at its suggestion, so a cautious owner is not counted as a broken store.
- **18:25, Dec 27: our stores set beside 40 real shoe and clothing stores for the first time, and the first clear gap.** The Mendeley files were on this Mac already. On how strongly sales vary by weekday and month, 38 to 40 of the 40 real stores are inside our range (near its top: 104 of our 128 stores have a smaller weekday swing than every real store, and Saturday is the best day in all 40 real stores but in 34 of ours). On how often a product goes without a sale, all 40 are outside: 98.4% to 99.0% of days for a real product, 64% to 95% for one of our sizes. A real store sells the units of one of our smaller stores over 766 to 1,800 products. One chain, possibly not its whole catalog, and no range may be set from it. An independent agent recomputed every number. The tables are in the handoff of 18:25, and the question of how wide our stores should be is with Shaurya.
- **18:25, Dec 27: three more of Ishnoor's rules are wired behind switches** (`c6fc79b`: `--price-replay`, `--store-product-rules`, `--store-operation-rules`, all off by default), and the checks lane's judge of the variety gate is merged (`0687971`, 1,707 tests pass, the reference fingerprint is unchanged). Today's stores fail the gate on four rows, as expected before Ishnoor's GPT gives each store its own breadth. Measured on four seeds and rechecked: the switches move the share of missed first choices by 2 points at most. Cartons and supplier bills are being wired on `shaurya/world-cartons`.
- **17:30, Dec 27: the side branch is merged. `shaurya/simulation` (`bbf2151`) has everything,** and three sessions now feed it. Ishnoor's GPT sent the missing fix at 17:09 and has since added an opt-in fix for the item draw, per-store product and operating rules, mixed-size cartons and matched bills, all off by default. His Claude Code sent the measures for comparing generated stores with real ones, a classifier for the gap and a report on how different stores are. On the merged code: 1,602 tests pass and none fails, lint and formatting are clean, and the reference run keeps its fingerprint. We merge by exact commit in batches, after one trial merge picked up two commits that had arrived in between (they were tested before anything was pushed).
- **17:10, Dec 27: both of Ishnoor's sessions pushed.** His Claude Code (the new checks lane, `ishnoor/checks`) made the 32-store run on a second Mac and got the same fingerprint as here, twice. His GPT fixed the formatting of its two documents. Both are merged into `shaurya/wire-world` (`0c06466`): the formatting check passes on every file and 1,517 tests pass. **One test of his still fails** (four stand-ins in `tests/world/compare_policies.py`), and it is the only thing that keeps the side branch out of `shaurya/simulation`. The exact fix is in the handoff of 17:10.
- **16:12, Dec 27: three buying rules compared in dollars in one replayed world. Two more items of ML-4's list work.** The replay is exact for buying and stock decisions: the same 1,653,167 requests under all three rules. Ishnoor's owner and a plain "keep six weeks of stock" come out about level (the owner 0.3% ahead in Canadian dollars, the simple rule 1.5% ahead in US dollars, and it earns more in 80 of 128 stores). Both earn about a fifth more than "reorder what sold last month". **A first version of the table said the owner was clearly ahead. It was wrong:** our simple rules never reordered an item that had been empty for four weeks. The independent recheck found it before anything was published. Price decisions do not replay exactly yet, because of how Ishnoor's `choice.py` draws the item. Also: a third session, Ishnoor's Claude Code, is joining on `ishnoor/checks` (`ml/docs/checks-session-brief.md`).
- **15:13, Dec 27: a thousand stores again, with the five options on. They hold at that size.** Same fingerprint twice (`11066645`), in 30 minutes for the whole command. First choices missed over the year: 15.2% where 20.0%. No store misses more than half (33 did) and 8 miss more than 30% (247 did). No store is short of money on nine evenings in ten (288 were). 961 of the 1,000 stores miss less than before; 39 miss more, none by more than five points. A third fewer rows (156 million), because stores carry fewer variants. Table under "A thousand stores with the five options on". Shaurya also approved the policy comparison at about 15:08 (three buying rules replayed against the same shoppers, and a table in dollars); two Opus subagents are building its two halves.
- **14:42, Dec 27: Ishnoor's first per-store rules (traffic) are wired behind a switch, off by default, and measured.** This is the start of ML-4's "each business has its own rules": a store draws whether its year has a wave and of which kind, whether weekends differ, whether hours peak, and how its daily counts scatter (three laws, one with days on which nobody comes). With the switch off, seed 42's 32-store year keeps its fingerprint. With it on, on four seeds: total visits within 0.7%, the daily variance higher in 21 to 28 of 32 stores, store-days with no visitors up from about 100 a run to 440 to 690, and first choices missed changed by -0.1 to +1.4 points. Each of the four controls moves the measure it should. It stays off until Ishnoor says whether a wide run should have it on now or after his other mechanisms (handoff 14:42, which has the tables). An independent recheck of my first draft found one cell rounded wrong, one sentence that claimed too much, and three rows that compared middle stores, which our own rule forbids. All were replaced before anything was sent. On the branch `shaurya/wire-world` (`4bce507`), built by an Opus subagent: 1,409 tests pass and 1 fails, the same test of Ishnoor's as before.
- **14:26, Dec 27: Ishnoor's five options measured on four seeds. They do what was hoped.** Over a year the share of first choices missed goes from 21.0 / 21.5 / 18.4 / 14.3% to 16.3 / 17.8 / 13.0 / 11.1% (seeds 42, 7, 11, 23). The worst store goes from 65 / 42 / 65 / 53% to 29 / 32 / 19 / 44%, and the stores short of money on nine evenings in ten from 30 of 128 to none. 120 of the 128 stores miss less and 8 miss more, the largest by 4.6 points. In a second year it is 9.5 / 11.8 / 6.6 / 8.3%, where it was 11.3 / 13.6 / 9.2 / 9.4%. The cost is the one known from the trials: a third to a half fewer variants. These runs are from the branch `shaurya/wire-world`, which is not merged yet (the bullet of 13:22). Tables under "The five options, measured" below. An independent agent recomputed all 136 cells and found none wrong. It did find that my reason for a small fall in requests was wrong (I had guessed the smaller range; it is less discounting), and that was corrected before anything was sent.
- **14:15, Dec 27: one seed now writes a thousand stores, and the same files twice** (Shaurya at about 12:50: "start on the thousand stores"). Seed 42, 1,000 stores, 365 days, on `e39c58c`: 231 million rows, 2.8 GB, made in 11 minutes with eight processor cores, then made again from scratch and compared. Both copies have the fingerprint `aa9b13ba`, and so does a third copy from a first attempt. The whole command took 34 minutes. That is the mechanism for one item of ML-4's "done when". It is on the rules as they were this morning, before Ishnoor's five options, so the run itself is a proof and not training data, and it has to be repeated on the frozen generator. Details under "A thousand stores from one seed" below. **A mistake of mine on the way:** the first attempt made the stores and then crashed in the check, because my new several-worker fingerprint read past the end of a file when the stores did not divide evenly among the workers. My tests had only used counts that divide evenly. Fixed with a test that fails without the fix (`e39c58c`).
- **13:22, Dec 27: Ishnoor answered all five requests within half an hour, and they are wired in** on a branch of their own, `shaurya/wire-world` (`b17a5d2`), not yet on `shaurya/simulation`: two of his documents fail the formatting check our CI runs, and one of his own tests fails once the runtime passes his new options. Both are his to fix and he has the exact list (handoff 13:22). He has also pushed a first set of per-store traffic rules (`87587a7`), which is not wired yet.
- **Midday, Dec 27: Shaurya is back and has decided** (12:15, "go with your defaults"). (1) A small shop carries a small range. (2) Opening stock roughly knows which styles sell. (3) A demand spike is at most 5-fold, with a switch to turn spikes off. (4) Supplier terms and what a small shop may be made to buy are Ishnoor's to set. (5) Never test or train on a run's first 90 days. No miss-rate bar for "fit for training" yet: it is set when the fixed data is measured. Ishnoor's session is running and has the five requests (handoff 12:18). **The plan for the day:** he builds them, we merge and measure each on four seeds, the generator is frozen, the training set is made from fresh seeds, and training starts from `docs/06-ml-plan.md`. The check-in timer of the night is stopped. What follows below is the state at noon.
- **12:45, Dec 27: no training today. The bar is the model plan's ML-4** (Shaurya, after I pointed out that today's data would fall short of it). Training starts only when ML-4's "done when" is met. Where each part stands:

  | ML-4 asks for | Whose | Where it stands |
  | --- | --- | --- |
  | The three smaller runs made, measured and looked at | Ours | Done |
  | One seed writes at least a thousand businesses, and writes the same files again | Ours (memory), Ishnoor (are a thousand businesses different enough) | **The mechanism is done (14:15):** 1,000 stores for a year, made twice with the same fingerprint, in 34 minutes. To be repeated on the frozen generator. Whether the stores differ enough is open |
  | Thousands of businesses, each with its own rules drawn from wide ranges | Ishnoor | Partly: settings vary by store, the rules do not |
  | The mechanisms themselves drawn at random (which effects exist, and their form) | Ishnoor | Not started. Our 14 switches are for a whole run, not per store |
  | The supplier and money side in full (tiers, cartons and fixed size packs, invoices that do not match, credit notes, payment terms) | Ishnoor, with our runtime | Partly: lead times, late and cancelled deliveries, bills and a cash limit exist |
  | Replay under two policies, exact for buying, stock and price decisions | Ours, with his policies | **Done for buying and stock decisions (16:12)**, on four seeds and three rules. Price decisions wait for a change in his `choice.py`: which item a visitor asks for moves when another item's price changes |
  | One table comparing at least three policies in dollars | Ours | **Done as a tool and on four seeds (16:12)**, rechecked. To be made again on the frozen generator, and with Jambo's own advice as the fourth rule once there is a model |
  | Real test sets' share of zeros, spread and seasonality inside the generated ranges, or each gap listed | Ours, after the founders name the dataset that stays closed | Not started |
  | A complete data card | Ours | Exists, to be redone at the freeze |

  My estimate, from the pace of last night and not from anything firmer: **one to two weeks with both sessions working most of each day**, five days at best. The two things that could stretch it are how far the random mechanisms go (Ishnoor's largest piece) and what the comparison with real data shows, which can send us back to the generator.

- **Where the work is.** Branch `shaurya/simulation`, draft pull request #2 (https://github.com/shaurmittal/jambo/pull/2), nothing merged into `main`, the main folder untouched. The last code commit is `a22d0d6` (12:33, the 90-day rule in the baseline runner): 1,282 tests pass on a clean copy. The simulator itself last changed in `d80c650`, on which GitHub's three checks passed at 10:37.
- **What exists.** One command makes generated stores (32 stores for a year in under two minutes). A second writes only what a store could see at one moment, which is what a model gets. A third runs the ten baselines on that and scores them against what sold and against what shoppers wanted. Two outside audits looked for ways hidden facts could leak, and what they found in our half is fixed.
- **How good the data is.** At 03:40, 74% of shoppers missed their first choice (on the one seed looked at then). At 09:30 it is 14% to 21% over a year on four seeds, and 11% to 16% from July to December (round 14). In a second year it is 9% to 14% (four seeds, made at 11:13), and the simple forecasting methods then set a bar of 0.86 to 0.94 on every seed, where the first year's bar ran from 0.88 to 1.41 (a trial, not a result). Ishnoor's session made seven changes overnight in answer to our measurements, usually within minutes. The data is still labelled not fit for training until the two of you say what a believable shop looks like.
- **What is still wrong with the data, with the cause of each measured** (round 14, four seeds):
  - **Where it would land if Ishnoor says yes to everything waiting for him** (a throwaway trial at 11:05, nothing built): 12% to 20% over a year where it is 14% to 21%, 9% to 15% from July to December, the worst store 19% to 53% where it is 42% to 65%, and 3 stores short of money where there are 30.
  - **The first two months of every run are bad** (28% to 47% of first choices missed). A store opens with enough stock in total, spread evenly over items that sell very unevenly: the tenth of items that get nearly half the requests start with two or three weeks of stock. That is in Ishnoor's generator and was sent to him at 09:32. A second cause was ours and is fixed (`f6dfe68`): in a run's first four weeks the owner under-ordered.
  - **About a quarter of the stores (30 of 128) are short of money on nearly every evening of the year,** and six of them miss more than half of first choices. They are the small ones (1% to 8% of all requests), so the totals hardly show it. Our interim suppliers make them buy 6 or 12 of one size, and their money sits on the shelf. Every run report now shows this per store (`d80c650`). Four times the opening cash frees 20 of the 30, but that is not a believable shop. A smaller range for a small shop frees 27 of the 30. It costs a third to a half of the items in a run, and 18 single stores miss somewhat more than before (both tried in a scratch copy, neither adopted, the second is Ishnoor's to build). Not changed: what a supplier sells and how much a small shop carries are Ishnoor's to generate (recommendations 15 and 17).
  - **A third of the misses after February come from demand spikes the generator makes on purpose** (5 or 12 times the usual demand for some styles for a fortnight). Whether that is believable is yours to say (recommendation 16).
  - **Best sellers still run out more than slow items do** (18% to 29% of first choices missed, against 12% to 16% for items asked for one to four times in 28 days). Until 07:48 the reorder rule kept no margin at all, and Ishnoor's adaptive buying fixed most of that. A one-line change to his rule that we tried twice helps on all four seeds and is with him as a suggestion (handoff 08:52).
- **A mistake of mine to know about.** Until 06:50 I measured one seed, 42. Seed 7 was much worse on the same code. Everything is now measured on four seeds. Also, two January figures I published at 05:42 and 06:09 were wrong and were corrected at 06:26. A third: at 07:12 and 07:20 I told Ishnoor that deliveries take about twice as long as promised and that late deliveries were nearly the whole remaining problem. Both were overstated (I compared two middle values). The agent that rechecked the data card caught it, and a correction went to him at 07:30. A fourth, smaller: at 08:20 I gave him a result for the seen wait from seed 42 alone, which the four seeds did not bear out (corrected at 08:52). A fifth: from 09:45 I wrote that six small shops are short of money. I had traced only the six that miss more than half. Counted properly it is 30 of 128 stores (corrected at 10:38, and the count is now in every run report). A sixth: an independent recheck at 11:30 found every table of the morning right and eight of my sentences about them wrong or too strong (for example that a smaller range "costs nothing else", when 18 stores miss more). All corrected at 11:40; the list is in the datasets section.
- **What needs the two of you** (numbers are in "Recommendations for the morning"): when the data counts as fit for training (12), whether "in stock" must mean every size (10), how runs are split and where a test seed's scores may be written (8 and 13), how strict the second bar should be (11), and whether staff may correct a stock record when a shopper finds the shelf empty (14). New this morning: what a supplier may make a small shop buy (15), whether the generator's twelve-fold demand spikes are believable (16), and how much a small shop carries and with what money (17).
- **Nothing was trained,** and `ml/results/leaderboard.csv` is unchanged.

## Where things stand

| Step | What | Status |
| --- | --- | --- |
| S1 | One store, two sizes, checkout, observed and hidden outputs | Done, pushed (`b7b5018`) |
| Merge | Ishnoor's `world/` modules merged in at `d557f81` | Done (`4c2399b`) |
| Docs | Plan, roadmap and rules aligned: simulated data only for training, the two older simulators retired | Done, pushed |
| S2 | Arrivals and requests from Ishnoor's generators, one week end to end, replay | Done, pushed (524 tests) |
| S4a | Parquet export of both layers with schema checks, stores written one at a time, the catalog as an observed table | Done, pushed |
| S3a | Buying, deliveries, prices, cash, recounts, and the check that stock adds up over 2 stores and 90 days | Done, pushed (`7a9ef1d`, then `d824979`; 721 tests). 2 stores x 90 days reconcile for every variant and day |
| S3b | Returns, stock lost without a record, deliveries booked in wrong | Done, pushed (`483bb4b`, 824 tests). 0 mismatches in 32 stores x 365 days for two seeds |
| S3c | Sales that reach the records late, and closed days (no returns or losses on a closed day, and two new observed tables: the stores and their opening days) | Done, pushed (`eb409d9`). The leak audit found that a late sale took its row number before it became visible. Fixed and pushed at 04:54 (`623a084`, 951 tests on a clean copy) |
| S4b | The generate command, run reports (time, memory, disk, the guide's measurements), the weekly sales table for the test harness, the data card | Done, pushed (`b320b65`) |
| Data | 2 stores x 7 days, then 2 x 90, then 32 x 365, with the data card and distributions | Made four times so far: at `b320b65`, at `bab69a7` (Ishnoor's reorder fix), at `483bb4b` (returns, losses, wrong receipts) at `a5a2144` (late sales, closed days, the fuller report) and at `623a084` (the late-sale fix). Tables below. A sixth round has Ishnoor's 04:48 changes (`e369a88`) and a seventh the owner's count of in-stock days (`9864826`) |
| Report | More measurements in every run report: returns, counts, buying and delivery waits, stock errors, requests that failed on stock the record had and the shelf did not, and unmet demand by how often an item is asked for | Done, pushed (`a5a2144`) |
| Leak audit | An outside agent attacked the observed data to find hidden facts through side doors | Done at 04:37. Three real leaks: one fixed in the runtime (`623a084`), one closed by the export (`915813b`), one is now a rule about splits. Written up in `ml/docs/leak-audit-2026-12-27.md` |
| Export | The observed tables as of a moment, with nothing hidden and no run name, so a model is never pointed at a run folder | Done, pushed at 04:58 (`915813b`, 1,049 tests on a clean copy). `python -m jambo_ml.simulate.export --run <run> --as-of <moment> --out <new folder>`. A crash it turned up was fixed at 05:23 (`c186ea6`): the sales table of an export cut before a store's first closing time is now empty, as it is for the run itself |
| Buying that knows about empty shelves | Ishnoor added a "days in stock" input to his reorder rule at 04:48 (our 04:03 request). The owner's side has to count those days from its own records and pass them in | Done, pushed at 05:28 (`9864826`, 1,109 tests on a clean copy). Over the 32-store year, first choices not met fall from 61.8% to 45.1%. Switch: `--no-stock-aware-buying` |
| Scores against what was wanted | The ten baselines scored a second time, against what shoppers asked for and not what was sold. The number every later model has to beat | Done, pushed at 05:15 (`a13b40d`, 1,088 tests on a clean copy). Numbers below |
| Baselines | The ten simple forecasting methods from ML-0, run on the generated stores through the same test harness. A trial only: results go to an ignored folder, not the official leaderboard, because the data is not fit yet | Done, pushed (`8e6a619`). Trial numbers below |
| PR | A draft pull request for the founders to review | Opened at 05:44 as a draft: https://github.com/shaurmittal/jambo/pull/2. Nothing is merged. **All three GitHub checks pass** (the Python tests, the web app's lint and unit tests, and its database and browser tests), the first time GitHub has run the tests on this branch |
| Second audit | An outside agent attacks an export made from the new code | Done at 05:54. Nothing inside an export gives hidden facts away. Six problems around it, in how experiments record and read data (the worst: the scoreboard writes the seed down, and breaks on a large one). Written up in the audit document. The export's guard and path check are fixed and pushed (`88b15d4`, 06:23). The three in the scoring code are fixed and pushed too (`817ba49`, 06:42): the scoreboard no longer holds the seed, each test date sees the sales as they were that morning, and the baselines run on an export. One is left open for the founders (recommendation 13) |
| Run report | Month-by-month unmet demand, why a first choice was not met, and each store's opening stock against its demand, so they need not be worked out by hand | Done, pushed at 06:25 (`798d019`, 1,164 tests on a clean copy). Its tests caught a mistake in the by-hand numbers: January had been mixed with the four days of the next January. Corrected everywhere |
| Round 9 and four seeds | The year made again from `817ba49`, and the same year from seeds 7, 11 and 23 | Done at 06:55. Seed 42 has the same fingerprint as round 8, so the scoring fixes changed no data. The baselines on an export give the run's scores to 15 figures. **The seeds differ a lot** (see the datasets section): seed 42 was the only one looked at until now |
| Traffic floor and count rule | Ishnoor's `56ed445` (06:51), his answer to the 06:09 and 06:50 handoffs | Merged at 06:59 (`6378d09`), 1,217 tests on a clean copy. The floor is a switch, `traffic_floor` (`ea64b8e`, 1,219 tests). Round 10 made from `6378d09` on four seeds, seed 42 twice and identical. Both changes work (see the datasets section) |
| Second bar | Each method's forecasts times the one number that makes their total what shoppers wanted, scored against demand (recommendation 11) | Done, pushed (`0d1ead5`, 07:11, 1,226 tests on a clean copy). On round 10 the bar is 1.227, from croston. One known weakness, in the scores section |
| Adaptive buying | Ishnoor's `b20c9e4` (07:48), his answer to the handoffs of 07:12 to 07:40: items that sell get a delivery allowance of 1.3 times the promise, safety units, and a review at least weekly | Merged at 07:58 (`c80a602`), 1,238 tests on a clean copy, his files unchanged. Round 12 (four seeds, seed 42 twice and identical) made at 08:08 in `rev-c80a602/`: first choices not met fall from 26% to 38% to 15% to 24%. GitHub's three checks pass on the merge |
| Two switches | `adaptive_buying` (off gives Ishnoor's older rule) and `seen_wait_buying` (fills his new field with the delivery wait the owner has seen from each supplier) | Done, pushed (`378d022`, 08:14, 1,259 tests on a clean copy). An agent built them test first and broke the code 17 ways to check the tests. On seed 42 the seen wait gives the same 21.7% of first choices not met with about 4% less stock. **That held for seed 42 only** (see round 13 in the next row). Four questions about the definition went to Ishnoor (handoff 08:20) |
| Round 13 | The four seeds from `378d022`, the baselines on an export of each, the data card, and two trials of the seen wait | Done at 08:50. In `rev-378d022/`; seed 42 and a 2 x 90 run were made twice and came out identical, and seed 7 with `--no-seen-wait-buying` has round 12's fingerprint. First choices not met: 21.7%, 22.2%, 19.0%, 15.2%. **The seen wait is not a gain on every seed:** it helps seed 7 by 1.7 points and costs seed 11 1.1 points, because the average wait a store has seen is longer than Ishnoor's 1.3 allowance for some suppliers and shorter for others. A trial that never plans for less than the allowance is the best on all four seeds (20.6%, 21.6%, 17.8%, 14.7%). Sent to Ishnoor as a one-line suggestion for his rule (handoff 08:52), not built. The data card now describes round 13 on four seeds (an agent re-measured every number) |
| Two years | Four seeds for 728 days on `d80c650`, in `rev-d80c650/` (11:13); before that seeds 42 and 7 on the round 13 code, in `rev-378d022/` | Done. On the current code 2027 has 11.3%, 13.6%, 9.2% and 9.4% of first choices not met, and 14 of the 30 stores short of money are still short. The two-seed runs of 09:05: In the calendar year 2027, 11.2% and 13.6% of first choices are not met (26.1% and 34.3% under the older rule). 2026 was 21.7% and 22.3%. So a store keeps getting better after its first year. Cash still grows about tenfold (5.3 to 55.8 million, 7.1 to 75.2) |
| Cold start | Why a run's first two months are bad, and a fix for the part that was ours | Done, pushed (`f6dfe68`, 09:22, 1,261 tests on a clean copy, GitHub's three checks pass). Two causes measured on four seeds. Ishnoor's: opening stock ignores which items sell (the top tenth of items get 42% to 48% of requests and 11% to 12% of the opening stock). Ours: in a run's first 27 days the owner divided a few days of sales by 28, so everything looked slow. Fixed test first. Round 14 (`rev-f6dfe68/`): January and February go from 50%, 44%, 46%, 34% of first choices not met to 47%, 40%, 43%, 28%, and the year from 21.7%, 22.2%, 19.0%, 15.2% to 21.0%, 21.5%, 18.4%, 14.3% |
| Small shops | Why six of the 128 stores miss more than half | Done at 09:45, measured, nothing changed. All six want to order on every evening of the year and have no free money: 98% to 99% of the order lines they want are put off. Our interim packs (1, 6 or 12 of one size) lock a small shop's money in stock that does not sell. A trial with packs of 1, 2 or 3 takes the worst store from 65%, 42%, 65%, 53% to 50%, 38%, 40%, 24%, and makes all stores together 1.3 to 2.0 points worse, because for a busy shop the big pack is a margin. Sent to Ishnoor (handoff 09:44): supplier terms are his to generate |
| Trends | Why seed 7 had a bad July, and how much of what is left comes from the generator's demand spikes | Done at 09:55, measured, nothing changed. Ishnoor's generator multiplies demand for an eighth of the styles in a region by 5 or 12 for a fortnight, about one fortnight in three. From March on, requests for a style in such a spike are 13% to 16% of all requests and 27% to 35% of all misses. In July of seed 7 they were 36% of requests. Requests outside a spike miss 14%, 15%, 11% and 9% on the four seeds. Whether a twelve-fold fortnight is believable is a question for the founders (recommendation 16) |
| Each switch off | A two-store quarter with each of the 14 switches off, and a two-store week made twice, on `f6dfe68` | Done at 09:59, in `rev-f6dfe68/`. The week came out identical twice. 13 of the 14 runs differ from the normal one. `--no-traffic-floor` is the same as normal for these two stores, as in round 11, because both are above the floor |
| Orders put off | A hidden table of the order lines an owner wanted and could not pay for, and a section for it in every run report | Done, pushed (`d80c650`, 10:30, 1,282 tests on a clean copy). An agent built it test first and broke the code 12 ways to check the tests. Nothing in the observed layer or an export changes (a test compares every other table). Every run's fingerprint changes, and runs saved before it cannot be read back with `read_hidden` (their reports, observed layers and exports still work). One kind of line is not counted: a refill that costs more than everything in the bank, which Ishnoor's rule drops without saying so. The agent found no such line in three test runs |
| Next | What the session does when it wakes | **(14:15) Now:** measure Ishnoor's five options on four seeds from `shaurya/wire-world` and reply to him; merge that branch into `shaurya/simulation` as soon as his two fixes arrive (handoff 13:22); then wire his per-store traffic rules (`world/traffic.py`) behind a switch and measure them; a short plan for Shaurya for replay under two policies and the dollars table before building it. The thousand-store item is done as a mechanism and is repeated on the frozen generator. Older notes follow. (0) **The day's plan (12:18):** watch `origin/ishnoor/simulation` for his answers to the five requests of handoff 12:18. For each push: trial merge on a clean copy, his files unchanged, full tests, merge, push, remake the four seeds, compare with `rev-d80c650/`, reply. Meanwhile on our side: the 90-day rule is in the baseline runner (done 12:33). Next, since training now waits for ML-4 (12:45): (a) make one seed write a thousand stores without holding them all in memory, and prove it writes the same files twice; (b) a short plan for Shaurya for replay under two policies and the table of policies in dollars, before building; (c) the comparison with real data waits until the founders name the dataset that stays closed. (1) Fetch Ishnoor's branch for his answers: the four questions of 08:20, the suggestion of 08:52 (never plan for less than the 1.3 allowance), and the two of 09:32 (opening stock that knows roughly which styles sell; whether he agrees with counting the evenings seen in a run's first 27 days, which departs from one line of his notes). When he pushes: trial merge on a clean copy, his files unchanged, merge, push, make the four seeds again, compare with round 14 (`rev-f6dfe68/`) using the scratch script `cmp_open.py`, reply. (2) If he asks for the 08:52 change on our side instead, it is one line in `_line` of `assembly_back_office.py`, test first. (3) Everything on the list of unexplained things is now measured (first two months, worst small shops, seed 7's July). What is left is waiting on Ishnoor or the founders: see "Read this first". The run report's section for orders put off is built (`d80c650`). A section for misses by trend spike is **not** to be built yet: which styles are in a trend is worked out by a private function of Ishnoor's (`_trend_group`), and our half should not lean on it. It waits for his answer about the spikes. (4) Hold pushes a few minutes when a code commit is waiting for GitHub's checks, because each new push cancels the run before it |

## The plan for the remaining steps

This is what the orchestrating session works from, so it can pick up again after a pause.

**S3a, the buying loop** (after S2 is committed). Each store keeps a purchase ledger (`world/commitments.PurchaseLedger`). Each morning: deliveries that are due arrive (`network.deliveries` decided them when the order was accepted; the schedule stays private), stock goes up by what was received, and the ledger posts the invoice. Prices for the day come from `world/promotions.prices` and go both to `choice.prepare` and to the checkout. After each close the owner's review runs on visible records only (`buying.plan`): orders are accepted and reserved, recounts and markdowns it proposes are carried out the next morning. Invoices are paid when due if there is cash. New observed tables: purchase orders, receipts, price changes, ledger postings. New hidden tables: what really arrived, the delivery schedule.

**S3b, what goes wrong** (after S3a). Returns (`return_after_days` from the shopper's intent, a refund, and back on the shelf only if sellable), stock lost without a record (theft, damage), receipts typed in wrong, sales that reach the records late, and recounts that correct the record. Each has a hidden cause.

**S3c, does the stock add up.** A pure function checks, per variant and day, that physical closing units = opening + receipts + sellable returns - sales - losses, and that the record has its own ledger. Exit test from the guide: 2 stores, 90 days, reconciles.

**S4b, runs on disk.** One store at a time to Parquet (the writer from S4a), time and memory per run, the run fingerprint to compare a repeated run, and the measurements the guide asks for: share of zero-sales periods, stockout duration, substitution rate, size concentration, variation by store.

**Data.** `ml/data/synthetic_v1/` (never committed): 2 stores x 7 days, 2 x 90, then 32 x 365, each with a manifest. A data card lists every assumption and its source. Distributions are looked at before any larger run. No training tonight unless all of this is done and looks sane.

**Benchmark adapter.** The observed layer as the weekly style-and-colour sales table the backtest harness reads (`check_sales_table`), so the ten baselines can run on generated stores.

## The datasets made so far

All from seed 42, first day 2026-01-05, code `b320b65`, in `ml/data/synthetic_v1/` (on this Mac only, never committed). Each folder has a `run_report.md` with the full measurements. **Not fit for training** (recommendation 7). They show that the pipeline works at full size and what the data looks like today.

| Run | Seconds | Rows | On disk | Visits | Requests | Units sold | Left with nothing | First choice unmet |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 stores, 7 days | 0.3 | 5,390 | 0.1 MB | 361 | 116 | 70 | 39.7% | 42.2% |
| 2 stores, 90 days | 1.1 | 67,027 | 0.7 MB | 5,049 | 1,622 | 997 | 38.5% | 52.8% |
| the same, no buying | 0.6 | 62,579 | 0.5 MB | 5,049 | 1,622 | 449 | 72.3% | 82.6% |
| the same, no campaigns | 1.1 | 66,364 | 0.7 MB | 5,049 | 1,622 | 998 | 38.5% | 52.8% |
| the same, no markdowns | 1.1 | 66,986 | 0.7 MB | 5,049 | 1,622 | 1,002 | 38.2% | 52.5% |
| the same, no store conditions | 1.1 | 66,977 | 0.7 MB | 5,113 | 1,630 | 982 | 39.8% | 54.0% |
| the same, no seasons | 1.1 | 66,981 | 0.7 MB | 4,994 | 1,607 | 1,005 | 37.5% | 51.9% |
| the same, no hourly pattern | 1.1 | 67,039 | 0.7 MB | 5,073 | 1,631 | 1,002 | 38.6% | 52.4% |
| 32 stores, 365 days | 91.6 | 7,021,063 | 72.3 MB | 1,236,219 | 446,608 | 172,310 | 61.4% | 74.1% |

**After Ishnoor's reorder fix** (code `bab69a7`, made at about 04:00, in `ml/data/synthetic_v1/rev-bab69a7/`):

| Run | Units sold | Left with nothing | First choice unmet | Variant-days with an empty shelf | Mean stockout |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 stores, 90 days, before | 997 | 38.5% | 52.8% | 49.7% | 47 days |
| 2 stores, 90 days, after | 1,104 | 31.9% | 45.9% | 39.6% | 34 days |
| 32 stores, 365 days, before | 172,310 | 61.4% | 74.1% | 47.2% | 69 days |
| 32 stores, 365 days, after | 213,660 | 52.3% | 66.0% | 28.3% | 34 days |

**With returns, losses and wrong receipts** (code `483bb4b`, made at about 04:10, in `ml/data/synthetic_v1/rev-483bb4b/`). The 7-day and 90-day runs were each made twice and came out identical. Nine more 90-day runs each have one effect switched off (buying, markdowns, campaigns, conditions, seasons, hourly pattern, returns, losses, wrong receipts), and each differs from the full run.

| 32 stores, 365 days | Value |
| --- | ---: |
| Time to make, memory at the peak, on disk | 98 seconds, 1,005 MB, 82.7 MB |
| Rows | 7,329,070 |
| Units sold | 236,638 |
| Left with nothing | 47.1% |
| First choice unmet | 61.2% |
| Variant-days with an empty shelf | 26.8% |
| Sales that came back | 14.4% (nine in ten went back on the shelf) |
| Units lost without a record | 2,065, or 0.87% of units sold |
| Deliveries typed in wrong | 995 of 33,153 |
| Counts that found a difference | 2,329 of 54,500 |
| Variant-days where the record and the shelf disagree | 4.0% (0.7% say stock when the shelf is empty) |
| Cash | never below zero. The middle store ends on 258 thousand, the richest on 2.1 million |

Unmet demand fell a little more (66% to 61%) because returned items go back on the shelf. The baselines were run again on this data (trial folder only): the best method scores a WRMSSE of 0.95 where it scored 0.84 before, so the newer data is harder to forecast, not easier. Sales now stop and start with the stock.

**With late sales and closed days** (code `a5a2144`, made at 04:36, in `ml/data/synthetic_v1/rev-a5a2144/`, 13 runs: the 7-day and 90-day runs made twice and identical, ten 90-day runs with one effect off each, and the 32-store year). The year: 98 seconds, 974 MB at the peak, 83.5 MB on disk, 7.3 million rows. 236,735 units sold, 47.1% left with nothing, 61.2% first choice unmet, 1,708 sales keyed in late. Every run report now has the table that matters most:

| How often a variant is asked for, per 28 days | Variants | Requests | First choice not met | Days with an empty shelf |
| --- | ---: | ---: | ---: | ---: |
| under 1 | 4,278 | 14,945 | 21% | 21% |
| 1 to 4 | 2,178 | 59,610 | 33% | 24% |
| 4 to 12 | 1,206 | 106,928 | 50% | 37% |
| 12 to 40 | 547 | 146,244 | 68% | 53% |
| 40 and up | 131 | 119,896 | 82% | 73% |

The baselines on this run (trial folder): the best scores a WRMSSE of about 0.96, the same as on the run before.

**After the late-sale fix** (code `623a084`, made at 04:57, in `ml/data/synthetic_v1/rev-623a084/`, 13 runs). The same picture as the round before: 96 seconds, 7,342,887 rows, 83.5 MB, 1,012 MB of memory at the peak, 236,745 units sold, 47.1% of shoppers left with nothing. New: **the 32-store year was made twice in two fresh processes and came out identical**, the first time the repeat check was run at full size.

**With Ishnoor's 04:48 changes** (code `e369a88`, made at 05:09, in `ml/data/synthetic_v1/rev-e369a88/`, 13 runs; the 7-day and 90-day runs repeat identically). A store's first buy is now the buyer's own guess of the sizes and no longer the true size curve, so a little more goes wrong: 233,691 units sold, 47.8% left with nothing, 61.8% of first choices not met (61.2% before). His "days in stock" input is not used yet in this round, so the best sellers are still the emptiest shelves. That is the next round.

**With the owner counting in-stock days** (code `9864826`, made at 05:38, in `ml/data/synthetic_v1/rev-9864826/`, 15 runs). The 32-store year was made with the new switch on (twice, identical) and off. Off has the same fingerprint as the round before, so nothing else moved.

| 32 stores, 365 days | Switch off | Switch on |
| --- | ---: | ---: |
| Units sold | 233,691 | 299,130 |
| Shoppers who left with nothing | 47.8% | 33.2% |
| First choice not met | 61.8% | 45.1% |
| The same for items asked for 40 times or more in 28 days | 81.8% | 54.9% |
| Days with an empty shelf | 26.7% | 22.3% |
| Record and shelf disagree | 3.9% of days | 5.7% of days |

- **The biggest step of the night, and the stores now settle.** First choices not met, month by month with the switch on: 83% in January, 53% in April, 36% in June, about 30% from September to December. (Corrected at 06:26. This line first said 74% for January, which had the four days of January 2027 mixed in.)
- **Why the first months are so bad:** a store opens with stock that has nothing to do with how busy it is. The busiest store opens with less than one week of what its shoppers will ask for, the quietest with more than a year. With deliveries that take four weeks, catching up takes half a year. Ishnoor has been asked to size opening stock to the store (handoff, 05:42).
- **Verdict, for the founders:** the second half of a run now looks like a store that is often out of a size, not like a shop that is mostly empty. Whether 30% of shoppers missing their first choice is believable for an independent shoe store is yours and Ishnoor's call. Until you decide, the data stays labelled not fit for training (recommendation 12).
- **A wrong stock record costs more now:** 24,851 first choices (5.5% of all requests) failed because the record said there was stock and the shelf was empty, so nothing was reordered. That is the count rule question already with Ishnoor.

The baselines on the switch-on year, test windows from August to December (trial folder, code `9864826`): stores sold 132,357 units and shoppers wanted 164,124, so sales now show 81% of demand in those months (61% in the round before). The best baseline scores 1.10 against sales and 1.52 against what was wanted (0.95 and 2.36 before). The gap a model has to close is smaller and still there.

**Two years** (code `9864826`, made at 05:50, same folder: 32 stores, 728 days, 15.2 million rows, 256 seconds, 171 MB, 1.3 GB of memory at the peak). Made to see whether the stores stay settled.

- **They do, until the suppliers have a bad autumn.** First choices not met stay between 28% and 35% from September 2026 to August 2027, then rise to 37% to 45% from September to December 2027. The cause is in the suppliers, not the owner: orders from three of the four suppliers wait longer (the middle wait goes from about 20 days to 28) and twice as many units are cancelled. The fourth supplier's items are as available as before. That is Ishnoor's supplier trouble doing what it is meant to do. (Note added at 07:30: this compared middle waits, which jump when suppliers promise only 14 or 28 days. Read it as "more orders came late in that autumn", not as a measured size.)
- **All stores of a run share the four suppliers**, so they all have the same bad autumn. One more reason to hold out whole seeds and not stores of one run.
- **Cash only grows:** the 32 stores together go from 1.9 million to 40.8 million in two years, while the stock on their shelves falls slowly from its peak. Nothing but stock costs money in this world (no rent, no wages), so cash never limits a busy store.
- **The "same week last year" baseline works on it** (it needs more than 504 days) and does not beat a plain average.
- **No new products after day 60.** Launches are counted from the run's first day, so the second year sells an ageing catalog. A run longer than a year is useful for the "same week last year" baseline and not much else yet.

Better, and still not a believable store: two in three shoppers miss their first choice. The reason has changed. Almost every item is ordered now, but **the best sellers are the emptiest shelves**: an item asked for 40 times a month is empty 80% of the time, and one asked for less than once a month only 19%. The owner's rule orders from recent sales, and an empty shelf has no sales, so the more something sells out the less of it is ordered. Deliveries also take twice as long as promised (28 days against 14), and busy stores sit on more than a million in unspent cash. All three went to Ishnoor with the numbers (handoff file, 04:03).

- **Repeatable.** The 7-day and 90-day runs were each made a second time in a fresh Python process and came out identical.
- **Cost of the full-size run.** 92 seconds to make, 148 seconds with measuring, 947 MB of memory at the peak (427 MB while making it), 2.3 MB on disk per store and year.
- **Over a year the unmet share gets worse, not better** (74% against 53% over 90 days): sold-out items are never reordered, so more and more of the shop is empty. Half of all variant-days end with an empty shelf.
- **Stores differ a lot.** Units sold in the year run from 192 to 15,902 per store, and visits from 2,091 to 112,705. A store selling one item every two days is hard to believe. Worth asking Ishnoor whether the low end is intended.
- **Campaigns and markdowns change almost nothing in stores 0 and 1** because their shoppers' response to a discount is exactly 0 in Ishnoor's generator. Other stores do react.

**With opening stock that fits the store** (Ishnoor's `edf583d`, code `761deb5`, made at 06:08, in `ml/data/synthetic_v1/rev-761deb5/`, 15 runs; the 7-day, 90-day and 365-day runs repeat identically).

| 32 stores, 365 days, stock-aware buying on | Round 7 | Round 8 |
| --- | ---: | ---: |
| Units in the stores on the first morning | 17,341 | 67,151 |
| Units sold | 299,130 | 340,793 |
| Shoppers who left with nothing | 33.2% | 24.1% |
| First choice not met | 45.1% | 35.7% |
| The same for items asked for 40 times or more in 28 days | 54.9% | 47.9% |

- **The warm-up is about two months now, not six.** First choices not met, month by month: 51, 54, 37, 33, 38, 31, 35, 33, 27, 27, 30, 33 percent (January corrected at 06:26 from 49, the same mix-up). The stores settle at about 30%, as before. The opening stock only decided how long it took to get there.
- **The test windows look the same as in round 7,** because they are in the settled months (August to December): 132,390 units sold against 164,399 wanted, 81%. The best baseline scores 0.97 against sales and 1.32 against what was wanted. A better opening only shortened the warm-up.
- **Both of tonight's changes are needed.** With the new opening stock and the old buying, 52% of first choices are not met all year.
- **The smallest stores got worse.** A store with five requests a week now opens with 22 units for its whole range and 89% of its shoppers miss their first choice. Sent to Ishnoor (06:09).
- **A wrong stock record is now the largest single cause of an unmet request:** 31,982 first choices (7.1% of all requests, one in five of the unmet ones) failed because the record said there was stock and the shelf was empty. The rule for when an owner counts is Ishnoor's, and he has been asked a third time, with a concrete suggestion. Measured at 06:14: such a spell lasts 6 days at the median, the owner's counts come before none of those failures, and a rule that counts an item once it has gone unsold for twice its usual gap would come before about a quarter of them with a third of the counts. A fix on our side (staff correct the record when a shopper finds the shelf empty) was not built, because it would write a hidden event into the observed data. That is a founders' call (recommendation 14).

**Four seeds, and Ishnoor's traffic floor and count rule** (his `56ed445`; rounds 9 and 10, made at 06:50 and 07:05, in `rev-817ba49/` and `rev-6378d09/`; seed 42 of round 10 was made twice and came out identical, fingerprint `2c30e943`). Round 9 is the code of round 8 with the scoring fixes, and seed 42 has round 8's fingerprint, so those fixes changed no data.

| 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Requests, round 10 | 454,306 | 610,810 | 273,693 | 358,746 |
| Units sold, round 10 | 354,157 | 447,049 | 217,251 | 295,540 |
| First choice not met, round 9 | 35.7% | 42.4% | 29.7% | 30.1% |
| First choice not met, round 10 | 32.9% | 37.8% | 28.0% | 26.2% |
| The same, July to December, round 9 | 30.9% | 42.9% | 27.0% | 29.9% |
| The same, July to December, round 10 | 26.0% | 35.5% | 23.8% | 23.9% |
| Failed on ghost stock, round 9 | 31,982 | 60,575 | 14,388 | 28,216 |
| Failed on ghost stock, round 10 | 4,918 | 8,061 | 1,695 | 3,842 |
| Worst store, round 9 | 89% | 62% | 92% | 54% |
| Worst store, round 10 | 64% | 52% | 62% | 51% |
| Stores with under five requests per item a year, round 9 | 5 | 5 | 3 | 2 |
| The same, round 10 | 0 | 0 | 0 | 0 |
| Count rows, round 10 (round 9) | 64,713 (50,232) | 70,059 (54,678) | 61,347 (48,008) | 63,968 (51,205) |

- **One seed is not the dataset.** Until 06:50 every number in this log was seed 42. On the same code seed 7 had 42% of first choices not met and did not improve over the year, while seeds 11 and 23 were at 30%. Any statement about "the data" now needs several seeds. This is my mistake to have waited so long to look.
- **The count rule works.** Ghost stock (the record says "in stock", the shelf is empty) caused about one in five failures and now causes about one in thirty, on every seed, for 25% to 29% more counts. Record and shelf disagree on 4.1% of evenings (7.9% before).
- **The traffic floor works.** No store is left with a handful of shoppers for 260 items. More opening cash was tried first and was not the fix (decision 28).
- **What is left is mostly best sellers running out.** On seed 42, 89% of the failures that remain are an empty shelf that the owner knows about. On seed 7, items asked for 40 times or more in 28 days fail 47% of the time, and the eight busiest stores hold 79% of all failures. Those stores have plenty of cash. **Corrected at 07:30:** I first wrote here that this was "one thing", late deliveries that take twice as long as promised. That was wrong. Line by line, 25% to 34% of orders come late, by about 16 days, and the average wait is 1.3 times the promise. Of the best sellers' misses, 38% to 45% happen while a delivery is late and 28% to 46% while one is on its way and on time (the data-card agent's measurement, which I repeated at 07:33 with its script and got the same). So the reorder target is too small even when suppliers keep their promise: it covers average sales over the wait and keeps no margin. Best sellers are 18% to 48% of all misses, depending on the seed. Sent to Ishnoor at 07:12, with numbers at 07:20 and the correction at 07:30.
- **One more cause, found at 07:36 by tracing single items:** the owner's review habit is drawn without regard to how busy the store is. The busiest store of seed 7 (80,710 requests) has an owner who looks at each item every 14 days and skips 35% of those looks, and it misses 52% of first choices. Stores whose owner skips 35% of reviews miss 37%, 41%, 28% and 30% on the four seeds, against 30%, 30%, 26% and 25% where the owner never skips. On seed 7, 62% of all requests are in such stores, which explains much of why it is the worst seed. It is not the main cause: owners who never skip still miss a quarter. Sent to Ishnoor (handoff 07:40).

**Round 13: the wait the owner has seen** (code `378d022`, made at 08:27, in `rev-378d022/`; seed 42 and the 2 x 90 run made twice and identical; seed 42's fingerprint is `0a0fa856`). The only change from round 12 is that the owner plans for the average delivery wait the store has seen from each supplier, where round 12 planned for 1.3 times the promise.

| 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Units sold, round 13 | 388,536 | 518,845 | 236,194 | 323,032 |
| First choice not met, round 12 | 21.7% | 23.9% | 17.9% | 15.0% |
| First choice not met, round 13 | 21.7% | 22.2% | 19.0% | 15.2% |
| The same, July to December, round 13 (round 12) | 12.3% (12.5%) | 16.0% (18.3%) | 12.6% (11.4%) | 10.6% (10.8%) |
| The same, best sellers, round 13 (round 12) | 27.1% (27.3%) | 29.2% (31.5%) | 29.7% (27.7%) | 19.0% (19.3%) |
| Units on the record per item, round 13 (round 12) | 13.5 (14.1) | 12.0 (11.8) | 9.3 (9.7) | 10.2 (10.3) |
| Units ordered, round 13 (round 12) | 443,072 (449,470) | 517,726 (508,746) | 290,406 (297,264) | 340,459 (341,517) |
| Worst store, round 13 | 62% | 42% | 61% | 52% |
| Store and supplier pairs whose seen wait ended below, at, above the 1.3 allowance | 67, 12, 49 | 36, 8, 84 | 98, 25, 5 | 56, 19, 53 |

- **The seen wait is not a gain on every seed.** It helps seed 7 (1.7 points fewer misses), does nothing on seeds 42 and 23, and costs seed 11 1.1 points. At 08:20 I told Ishnoor "the same service with about 4% less stock". That was seed 42 only, again one seed, though the four were already being made and the message said so.
- **Why, measured store by store:** the average wait a store has seen is not the same as the 1.3 allowance, and whichever is longer keeps more stock. Suppliers that promise 7 days took 13.5 days on average on seed 7 (the allowance is 10), so those owners now plan longer and miss less: the 26 stores of seed 7 whose seen wait is longer went from 22.8% to 21.0%. Suppliers that promise 28 days took 33 to 34 days (the allowance is 37), so those owners now plan shorter: all 32 stores of seed 11 have a seen wait shorter than the allowance, by 2 days on average, and went from 17.9% to 19.0%. Switching the seen wait off gives round 12 back exactly (seed 7, fingerprint `c48b9362`).
- **Two throwaway trials of the definition** (scratch copy only, restored, nothing committed; in the scratch folder `seen_trial/`):

| First choice not met over the year | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| The 1.3 allowance alone (round 12) | 21.7% | 23.9% | 17.9% | 15.0% |
| The average seen wait (round 13) | 21.7% | 22.2% | 19.0% | 15.2% |
| The longer of the two (trial M) | 20.6% | 21.6% | 17.8% | 14.7% |
| The wait three deliveries in four came within (trial Q) | not run | 21.1% | 20.0% | not run |
| Units on the record per item, trial M | 14.4 | 12.4 | 9.8 | 10.4 |

- **The longer of the two is the best on all four seeds,** for 0% to 5% more stock than round 12. The three-in-four wait is the best on seed 7 and the worst on seed 11: a delivery is either on time or about two weeks late, so when fewer than a quarter are late that figure is just the promise. Sent to Ishnoor as a suggestion for his rule (decision 37).
- **Single pairs, tried again** (decision 33 said to, once the target had its own margin; seeds 42 and 7 only, scratch folder `pack_trial2/`): 25.4% and 24.5% of first choices not met, against 21.7% and 22.2% with packs. Still worse, with 25% and 12% less stock. The worst store of seed 42 falls from 62% to 38%, so packs do hurt the smallest shops. Not adopted.

**Why the first two months are bad** (measured at 08:55 on round 13, four seeds; scratch scripts `early_cause.py`, `early_cover.py`, `early_decile.py`). In January and February 2026, 50%, 44%, 46% and 34% of first choices are not met.

| Inside each store, items ranked by the year's requests | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Top tenth of items: share of the year's requests | 46% | 42% | 43% | 48% |
| Top tenth of items: share of the opening stock | 12% | 11% | 11% | 11% |
| Top tenth of items: weeks of their own demand on the shelf at the start | 2.8 | 3.0 | 2.6 | 2.2 |
| Bottom 40% of items: share of the year's requests | 5% | 7% | 7% | 4% |
| Bottom 40% of items: share of the opening stock | 33% | 32% | 34% | 30% |
| Bottom 40% of items: weeks of their own demand at the start | 65 | 55 | 50 | 69 |
| Whole store: weeks of demand at the start | 10.5 | 11.1 | 9.7 | 8.9 |
| January and February misses on items that opened with under 4 weeks of their own demand, or none (items on offer from day one) | 72% | 78% | 78% | 81% |

- **A store opens with enough stock in total and it is on the wrong items.** Opening stock is spread almost evenly over items, and shoppers are not: a tenth of the items get nearly half the requests. So the items that sell most start with two or three weeks of stock, and the first delivery for them comes a month or more after day one (the middle case is 27 to 43 days for items that opened with under two weeks). The items nobody asks for start with a year of stock.
- **This is in the generator's code, not a guess:** `world/catalog.py` draws each style's opening depth without looking at the style's appeal to shoppers (`world/lifecycle.py` says so in a comment). The buyer's guess covers sizes only.
- **Where the misses of January and February happen** (shares of those misses on seeds 42, 7, 11, 23): the item opened with stock, sold out, and its first delivery is ordered but not here, 48%, 32%, 40%, 24%. A delivery has come before and it is empty again, 17%, 38%, 23%, 45%. It launched after day one and nothing has come yet, 15%, 12%, 15%, 7%. It opened empty, 14%, 14%, 14%, 15%. It opened with stock and nothing is ordered yet, 7%, 5%, 9%, 8%.
- A real shop on any day has years of history behind its shelves. Ours starts cold on day one. That is why the rule "do not test or train on the first 90 days" exists, and it stays.
- **Trial: opening stock that follows a style's appeal** (scratch copy of `world/catalog.py`, restored, nothing committed; scratch folder `open_trial/`). Half following it, January and February go from 49.8%, 44.2%, 46.4%, 34.3% of first choices not met to 41.1%, 39.3%, 40.5%, 30.7%. Fully following it: 38.2%, 38.5%, 39.5%, 30.5%. Over the year: 21.7%, 22.2%, 19.0%, 15.2% become 19.8%, 21.5%, 17.7%, 14.7% (half) and 19.1%, 21.4%, 17.5%, 15.0% (fully). So it is a real part of the cause and not all of it: even a buyer who knows every style's appeal misses 31% to 40% in the first two months.
- **A second cause, and this one was ours.** The owner works out how fast an item sells from its sales of the last 28 days, divided by the days it was in stock. In the first 27 days of a run our side passed "not known" for the days in stock, as one line of Ishnoor's notes asks for an incomplete history, and his rule then divides by 28. On day 7 of a run an item's pace was a quarter of the truth, on day 14 half. Seen in the data as late first orders: an item that opened with 4 to 8 weeks of its own demand got its first order on day 27 to 33 (the middle case), though with a supplier that promises four weeks the wait to cover is five weeks or more.

**Round 14: the owner counts the evenings it has seen** (code `f6dfe68`, made at 09:28, in `rev-f6dfe68/`; seed 42 and the 2 x 90 run made twice and identical; seed 42's fingerprint is `b433ec15`; all four fingerprints are those of the throwaway trial that came first). In a run's first 27 days the days in stock are now counted over the evenings so far. A missed evening, or a sale in the records from before the owner's first evening, still gives "not known".

| 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Units sold, round 14 | 390,654 | 522,688 | 237,339 | 325,180 |
| First choice not met, round 14 (round 13) | 21.0% (21.7%) | 21.5% (22.2%) | 18.4% (19.0%) | 14.3% (15.2%) |
| The same, January and February, round 14 (round 13) | 46.8% (49.8%) | 39.9% (44.2%) | 42.7% (46.4%) | 28.3% (34.3%) |
| The same, March to June, round 14 (round 13) | 22.5% (23.1%) | 21.5% (21.7%) | 17.2% (17.2%) | 12.9% (13.2%) |
| The same, July to December, round 14 (round 13) | 12.3% (12.3%) | 16.0% (16.0%) | 12.5% (12.6%) | 10.7% (10.6%) |
| The same, best sellers, round 14 (round 13) | 26.0% (27.1%) | 28.0% (29.2%) | 29.3% (29.7%) | 18.0% (19.0%) |
| Units on the record per item, round 14 (round 13) | 13.9 (13.5) | 12.4 (12.0) | 9.5 (9.3) | 10.3 (10.2) |
| Worst store, round 14 (round 13) | 65% (62%) | 42% (42%) | 65% (61%) | 53% (52%) |

- Better on every seed, and nearly all of it in the first two months, as it should be. The worst small stores did not get better (two got 3 to 4 points worse). Why they miss so much is not measured yet.

**Why the worst small shops miss more than half** (measured at 09:40 on round 14; scratch scripts `small_stores.py`, `trace_defer.py`). Six of the 128 stores miss more than half of first choices. All have 30 to 43 requests a week.

| | The six worst (seed and store) | Six small shops that do well |
| --- | --- | --- |
| Evenings of the year with an order put off for lack of money | 365 of 365, all six | 0, 2, 74, 138, 167, 284 |
| Share of the order lines the owner wanted that were put off | 98% to 99% | 0% to 91% |
| Free money on such an evening, the middle case | 120 to 310 dollars | |

| First choices not met, by the supplier's pack | Single units | Packs of 6 | Packs of 12 |
| --- | ---: | ---: | ---: |
| Stores under 60 requests a week (48 stores) | 23.5% | 26.5% | 34.6% |
| Stores with 60 and more (80 stores) | 24.3% | 17.9% | 14.4% |

- **The cause is money, and behind it our interim packs.** A supplier sells 1, 6 or 12 units of one size at a time (drawn per supplier, our interim value until Ishnoor generates supplier terms). A shop with 35 requests a week over 270 items that must take 12 of one size has bought a year or more of that size. The six ordered about twice what they sold. Their money sits on the shelf, every evening they want to order more and cannot, and the items from pack-of-12 suppliers miss 59% to 94%.
- **For a busy shop the same pack is a margin,** which is why it does better with bigger packs.
- **Trial: packs of 1, 2 or 3** (scratch copy, restored, nothing committed; scratch folder `pack_trial3/`). Worst store: 65%, 42%, 65%, 53% become 50%, 38%, 40%, 24%. All stores together: 21.0%, 21.5%, 18.4%, 14.3% become 22.7%, 22.8%, 20.4%, 15.7%, with 10% to 31% less stock. Not adopted (decision 41).
- At 06:40 I wrote that these shops "did not run out of money" (decision 28). True of the bank balance, wrong in effect: the balance is spoken for by open orders and bills, and what is free to spend is a few hundred dollars.

**An independent recheck of everything below written between 10:38 and 11:28** (11:30 to 11:36, an agent that did not write any of it, read-only, its scripts in the scratch folder `recheck_1130/`). It compared 516 table figures with its own measurements from the saved runs: 514 agree and 2 differ in the last digit (27.0% for 27.1%). The tables are right. The mistakes were in my sentences, and all are corrected in place (11:40):

- Wrong: the range trial as "the only one better or equal on every seed" (more cash is too), "costs nothing else" (18 stores miss more), seed 42's worst store "stays" (it is a different store), September 2027 as "the only month above 17%" (December has 17%), "the first refills take one to four weeks" (that is the promise, many take longer), the time and memory of the two-year runs given as if all four were alike, three ranges that I got by subtracting rounded numbers, and one stale range (12% to 17% for 12% to 16%).
- Overstated: "a deferred line is much milder in year two", "it is the ones that never get out that suffer", "from July to December the two years are close". Each now says what the numbers say.
- "Opening cash" in the 10:52 table was the cash at the close of the first day. It is now the opening balance (about $400 to $1,800 less; no conclusion changes).
- Rounding: seed 7's year is 21.48%, so "14% to 22%" is 14% to 21% and "21%, 22%, 18%, 14%" is 21%, 21%, 18%, 14%. Tables with one decimal (21.5%) were right.
- **The 09:55 spike table was joined by the wrong day, and is corrected** (traced at 11:40, scratch script `trend_local.py`). I had taken a request's day from its UTC time. The generator is called with the store's own day (`choice.py`), and 8% to 14% of requests fall on another UTC day, because a North American evening is already tomorrow in UTC. Joined by the store's day, every cell of that table moves by under one point (the share of misses in a spike is 31.5%, 27.1%, 35.4% and 32.8%, where it said 31.0%, 26.9%, 35.2% and 32.0%). The table now holds the corrected figures; no conclusion changes. The other by-hand spike figures of 09:55 to 10:16 (seed 7's July, best sellers in and out of a spike, September 2027) were joined the same way and are off by a similar small amount; they are not redone. The run report itself always used the store's day.

**How many stores are short of money** (10:38, the four seeds made again from `d80c650` into `rev-d80c650/`; the data is round 14's, the same 21.0%, 21.5%, 18.4% and 14.3% of first choices not met, with the new hidden table and so new fingerprints; a 2 x 90 run was made twice and came out identical; scratch script `deferred_read.py`).

| 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Order lines put off for lack of money | 151,770 | 48,706 | 227,463 | 150,230 |
| Order lines placed | 35,892 | 53,144 | 28,019 | 36,318 |
| Share of wanted lines put off | 81% | 48% | 89% | 81% |
| Stores short of money on 9 evenings in 10 or more | 8 | 3 | 10 | 9 |
| Their share of all requests | 3.6% | 1.0% | 7.7% | 7.2% |
| First choices not met in those stores | 40.0% | 32.8% | 39.1% | 26.9% |
| Stores short on fewer than 1 evening in 10 | 18 | 19 | 15 | 14 |
| Their share of all requests | 90.5% | 94.1% | 82.6% | 82.9% |
| First choices not met in those stores | 20.3% | 21.5% | 17.0% | 13.3% |
| Stores with a line put off in January 2026 | 17 | 13 | 19 | 18 |
| The same in December 2026 | 8 | 4 | 10 | 11 |

- **30 of the 128 stores cannot buy what they want on nearly any evening of the year.** I had this as "six small shops" at 09:45, counting only those that miss more than half. They are small, so they hold little of the demand and the totals hide them, but they are a quarter of the stores a model would see.
- **The share of lines put off looks worse than it is:** a line that waits 30 evenings is counted 30 times. The count of evenings per store is the fairer number.
- **Money is not what makes the first two months bad for the totals:** the stores that are hardly ever short hold 83% to 94% of the requests. It does mean that in January about half the stores (13 to 19 of 32) had something they could not pay for, and by December 4 to 11.
- Stores short of money on fewer than half the evenings do no worse than the rest. Those short on nearly every evening miss the most. In between it depends on the seed: on seed 7 the four stores short on half to nine tenths of evenings miss 28%, against 21% for the stores hardly ever short, and one of them is that seed's worst store (the recheck at 11:30 measured this; my first wording, "it is the ones that never get out that suffer", was too neat).
- **The new table changed nothing else** (10:43, scratch script `same_tables.py`): on each of the four seeds all 23 older tables, observed and hidden, are equal row for row between `rev-f6dfe68/` and `rev-d80c650/`. Only `deferred_orders` is added.

**Would more opening cash get them out?** (10:52, a throwaway trial in the scratch copy of `d80c650`: our interim opening cash times 2 and times 4, four seeds, nothing committed, the copy restored; results in the scratch folders `cash_trial/K2` and `cash_trial/K4`; scratch script `stuck_why.py` for the first table, corrected at 11:40: "opening cash" is now the opening balance itself, where the first version used the store's first cash record, which holds the first day's sales too. Canadian and US dollars are added as they are.)

What separates the 30 stores, as the data is now:

| All four seeds together | Stores | Requests a week (middle store) | Items carried | Opening cash | Opening cash against one pack of every item |
| --- | ---: | ---: | ---: | ---: | ---: |
| Short of money on 9 evenings in 10 or more | 30 | 41 | 270 | $20,100 | 0.19 (0.10 to 0.44) |
| In between | 32 | 53 | 248 | $30,100 | 0.36 (0.18 to 1.19) |
| Short on fewer than 1 evening in 10 | 66 | 344 | 245 | $181,700 | 2.17 (0.42 to 23.5) |

- **A small shop carries as many items as a large one** (about 250 to 270 sizes and colours) with an eighth of the shoppers and a ninth of the money. That range is Ishnoor's catalog; the money and the packs are ours.
- **Every one of the 30 opened with money for less than half of "one pack of each item".** The more of that a store can pay for, the fewer evenings it is short (rank correlation -0.89 over the 128 stores). It does not decide alone: 25 other stores under one half are not stuck.

The trial:

| 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Stores short on 9 evenings in 10: as it is | 8 | 3 | 10 | 9 |
| Twice the opening cash | 7 | 0 | 8 | 8 |
| Four times | 4 | 0 | 4 | 2 |
| First choices not met, all stores: as it is | 21.0% | 21.5% | 18.4% | 14.3% |
| Twice the opening cash | 20.5% | 21.2% | 17.1% | 13.6% |
| Four times | 20.1% | 21.0% | 16.2% | 12.9% |
| Worst store: as it is | 65% | 42% | 65% | 53% |
| Twice the opening cash | 60% | 33% | 46% | 49% |
| Four times | 61% | 33% | 39% | 37% |
| Stores missing more than half: as it is | 2 | 0 | 3 | 1 |
| Four times | 1 | 0 | 0 | 0 |

- **More cash helps on all four seeds and hurts none,** but slowly: twice the cash frees 7 of the 30 stores, four times frees 20. Ten are still stuck with four times the money, and seed 42's worst store hardly moves (65% to 61%).
- **Not adopted** (decision 43). Opening cash is already about 1.24 times what the opening stock cost (measured: 1.10 to 1.38 over the 128 stores). Four times that would be a shop that opens with five times the cost of its whole stock in the bank, which no small shop has, and stores' cash already grows tenfold in two years because stock is their only cost. The honest fix is a small shop that carries a small range, or a supplier that sells it small quantities, and both are choices about the business, not numbers for me to turn up (recommendation 17).

**A small shop with a small range** (10:58, a throwaway trial in the scratch copy of `d80c650`, four seeds, nothing committed, the copy restored; results in the scratch folders `range_trial/per200-floor6` and `range_trial/per100-floor8`; scratch script `trial_rows.py`). Every store has 24 styles today. In the trial a store gets 24 styles for every 200 (or 100) requests it expects in a week, never fewer than 6 (or 8) and never more than 24, and its opening stock per item is worked out for the range it has. The second part changes one of Ishnoor's rules, so this can only ever be a trial here.

| 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Stores short of money on 9 evenings in 10: as it is | 8 | 3 | 10 | 9 |
| Four times the opening cash (the trial above) | 4 | 0 | 4 | 2 |
| Range follows the store, 24 styles per 100 requests | 3 | 0 | 0 | 2 |
| Range follows the store, 24 styles per 200 requests | 2 | 0 | 0 | 1 |
| First choices not met, all stores: as it is | 21.0% | 21.5% | 18.4% | 14.3% |
| Four times the opening cash | 20.1% | 21.0% | 16.2% | 12.9% |
| 24 styles per 100 requests | 20.6% | 21.1% | 15.9% | 13.5% |
| 24 styles per 200 requests | 20.2% | 21.0% | 15.9% | 13.1% |
| Stores under 60 requests a week: as it is | 37.4% | 22.3% | 33.6% | 22.9% |
| Four times the opening cash | 25.5% | 14.2% | 14.8% | 11.4% |
| 24 styles per 100 requests | 28.1% | 15.9% | 10.9% | 13.3% |
| 24 styles per 200 requests | 21.7% | 13.2% | 10.0% | 12.0% |
| All other stores: as it is | 20.3% | 21.4% | 16.6% | 13.6% |
| 24 styles per 200 requests | 20.1% | 21.4% | 16.6% | 13.1% |
| Worst store: as it is | 65% | 42% | 65% | 53% |
| 24 styles per 200 requests | 56% | 33% | 22% | 53% |
| Items in the run (sizes and colours, all stores): as it is | 8,340 | 8,302 | 7,895 | 7,721 |
| 24 styles per 200 requests | 5,582 | 4,843 | 4,240 | 4,535 |

- **This is the cleanest of the three things tried.** With the stricter rule 3 stores of 128 stay short of money, against 30 now, 10 with four times the cash, and with no made-up money. Small shops then miss about as much as large ones or less, and large shops are unchanged. It is better or equal on all four seeds.
- **What it costs:** a third to a half fewer items in a run (the small shops' slow ones), so fewer series for a model, and the ones that go are the hardest kind (in a shop with 41 requests a week and 270 items, an item is asked for about 8 times a year).
- **What it does not fix, and what it makes worse** (rewritten at 11:40 after the recheck). Seed 23's worst store (`store-31`) stays at 53% and short of money on every evening: it has 41 requests a week and 45 of its 49 items come from the two suppliers that sell 12 of one size at a time. That fits the pack cause measured at 09:44, and it stays at 53% with all three suggestions on. Seed 42 is a different story from the one I first wrote: the store that was worst (`store-5`, 65%) falls to 30%, and another (`store-3`) rises from 48% to 56% and becomes the worst. With all three suggestions on, `store-3` is at 33%, so it is not simply the packs.
- **It is not free for every store.** Of the 128 stores, 18 miss more than before, 11 of them by more than a point and one by 7.9 points. With four times the cash only 2 stores miss more, by under a point. By group (small stores, large stores) the range is better or equal on every seed.
- **Not built** (decision 44). How much a shop carries is Ishnoor's to generate, and his traffic floor says on purpose "keep the same range and buyer". Sent to him with these numbers at 10:58.

**Every open suggestion at once** (11:05, a throwaway trial in the scratch copy of `d80c650`, four seeds, nothing committed, the copy restored; scratch script `all_trial.sh`, results in the scratch folders `all_trial/ALL` and `all_trial/ALL5`; read with `trial_periods.py`). This is where the data would land if Ishnoor took the three suggestions that are waiting for him: a small shop carries a small range (10:58), opening stock half follows which styles sell (09:32, k = 0.5), and the owner never plans for a shorter wait than the 1.3 allowance (08:52). The year and the July-to-December groups have a third line that also caps a demand spike at 5-fold (09:59), which is a question of what is believable and not a fix.

| First choices not met | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| The year: as it is | 21.0% | 21.5% | 18.4% | 14.3% |
| The three suggestions | 17.5% | 19.6% | 13.8% | 12.1% |
| And a spike at most 5-fold | 16.2% | 18.1% | 12.7% | 11.3% |
| January and February: as it is | 46.8% | 39.9% | 42.7% | 28.3% |
| The three suggestions | 37.6% | 34.2% | 35.7% | 23.3% |
| March to December: as it is | 16.5% | 18.1% | 14.4% | 11.6% |
| The three suggestions | 14.0% | 16.9% | 10.2% | 9.9% |
| July to December: as it is | 12.3% | 16.0% | 12.5% | 10.7% |
| The three suggestions | 10.3% | 15.1% | 9.3% | 9.5% |
| And a spike at most 5-fold | 9.6% | 13.3% | 8.2% | 8.7% |
| Best sellers: as it is | 26.0% | 28.0% | 29.3% | 18.0% |
| The three suggestions | 21.6% | 25.1% | 24.8% | 16.7% |
| Worst store: as it is | 65% | 42% | 65% | 53% |
| The three suggestions | 35% | 33% | 19% | 53% |
| Stores short of money on 9 evenings in 10: as it is | 8 | 3 | 10 | 9 |
| The three suggestions | 2 | 0 | 0 | 1 |

- **Together they are better on every seed and every line of the table but one** (seed 23's worst store does not move), by 2 to 5 points over a year. None of them was tuned: each uses the first value tried.
- **What stays after all three:** the first two months (23% to 38%, where 28% to 47% now), best sellers (17% to 25%), seed 7's second half (15%), and the one store of seed 23 that buys nearly everything in twelves (53%). With all three on, 10 single stores of the 128 still miss more than they do now, 5 by more than a point. And the cap on spikes is not better everywhere: seed 42's worst store is at 41% with the cap and 35% without it.
- **The first two months do not go away.** A run starts with stock a buyer chose without knowing what sells, and the first refills are promised in one to four weeks and often take longer (on the data as it is, 55%, 35%, 58% and 11% of first boxes take four weeks or more, as the data card says). So the rule "never test or train on the first 90 days of a run" stays whatever Ishnoor builds.
- **Which does what, from each one's own trial:** the range alone moves January and February by 1 to 2 points and best sellers hardly (between 0.4 points better and 0.3 worse), and gets the small shops out. The opening stock moved January and February by 4 to 9 points in its own trial (on the code before round 14). The wait alone moves best sellers by 1 to 2 points (to 24.4%, 27.3%, 26.8% and 17.2%), and the three together by 1 to 4. Each one's share inside the combination was not measured.
- **Nothing here is built.** All three are Ishnoor's rules. He has the numbers for each one.

**The two open suggestions tried together** (09:57, scratch copy of `f6dfe68`, restored, nothing committed; scratch folder `combo_trial/`). First choices not met over the year, and the worst store:

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Round 14 as it is | 21.0% | 21.5% | 18.4% | 14.3% |
| Never plan for less than the 1.3 allowance (the 08:52 suggestion) | 20.0% | 20.9% | 17.3% | 13.8% |
| Packs of 1, 2 or 3 | 22.7% | 22.8% | 20.4% | 15.7% |
| Both | 21.5% | 22.2% | 19.3% | 14.9% |
| Worst store, as it is | 65% | 42% | 65% | 53% |
| Worst store, both | 52% | 37% | 41% | 24% |
| Units on the record per item, as it is | 13.9 | 12.4 | 9.5 | 10.3 |
| Units on the record per item, both | 12.0 | 11.6 | 7.9 | 7.3 |

- The 08:52 suggestion is again a gain on every seed, now on top of round 14 (0.5 to 1.1 points).
- With both, small packs cost 0.5 to 0.9 points over the year against round 14, and nearly all of that is in the first months (July to December: 11.8%, 16.1%, 11.8%, 11.1% against 12.3%, 16.0%, 12.5%, 10.7%). The worst shops are much better, and the stores hold 7% to 29% less stock. So once the margin comes from the buying rule, big packs are no longer needed by busy shops. Still Ishnoor's and the founders' choice (decision 41, recommendation 15).

**Seed 7's bad July, and what the generator's demand spikes cost** (measured at 09:55 on round 14; scratch scripts `july7.py`, `trend_all.py`). Ishnoor's generator draws, per region and fortnight, one of eight style groups and a factor of 1, 1, 1, 0.2, 5 or 12 for it (`world/lifecycle.py`). So in about one fortnight in three an eighth of a store's styles are asked for 5 or 12 times as often as usual.

| Requests from March 2026 on | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Share for a style in a 5-fold or 12-fold fortnight | 15.9% | 12.4% | 16.4% | 13.9% |
| First choices not met, those requests, 12-fold | 36.0% | 43.0% | 35.6% | 32.6% |
| First choices not met, those requests, 5-fold | 26.8% | 26.6% | 20.7% | 22.7% |
| First choices not met, all other requests | 13.5% | 15.1% | 11.0% | 9.1% |
| Share of all misses that fall in such a fortnight | 31.5% | 27.1% | 35.4% | 32.8% |

- **July of seed 7:** four 12-fold fortnights fell in that month in the three regions that hold most of its shoppers. 36% of July's requests were for a style in a spike (2% to 17% in the other months from March on), and those missed 45%. The rest of July missed 17%.
- **A third of what is left after February is the spikes.** No owner could stock for a fortnight of twelve times the demand that comes without warning, and no forecast could see it coming from the store's own records. They have no switch (they are inside Ishnoor's generator), so a year without them was made as a throwaway trial (10:13, second scratch copy, restored, nothing committed; scratch folder `trend_trial/`):

| First choices not met | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| The year, round 14 | 21.0% | 21.5% | 18.4% | 14.3% |
| The year, a spike is at most 5-fold | 19.4% | 19.9% | 17.1% | 13.4% |
| The year, no spikes | 17.8% | 18.2% | 15.1% | 11.3% |
| July to December, round 14 | 12.3% | 16.0% | 12.5% | 10.7% |
| July to December, no spikes | 9.8% | 12.4% | 9.7% | 7.3% |
| Best sellers, round 14 | 26.0% | 28.0% | 29.3% | 18.0% |
| Best sellers, no spikes | 21.8% | 24.4% | 20.9% | 13.0% |

- **Without the spikes a settled store misses 7% to 12% of first choices** (July to December), against 11% to 16% with them, and a year has 3 points fewer misses on every seed. Capping a spike at 5-fold gives about half of that.
- **How much of "best sellers miss more" is the spikes** (measured at 10:05, scratch script `best_trend.py`; a best seller here is an item with 40 or more requests in the 28 days up to the request, which is close to the run report's grouping and not the same sum). From March on, best sellers in a spike miss 48%, 54%, 54% and 42% of first choices. Best sellers outside a spike miss 21%, 21%, 19% and 14%. All other items outside a spike miss 10%, 10%, 10% and 7%. So the spikes are 35%, 30%, 51% and 41% of the best sellers' misses, and without them a best seller still misses about twice as often as other items. That part is the buying rule's margin, not the spikes.

**Two years on the current code, four seeds** (11:13, `d80c650`, 728 days from 2026-01-05, made from the clean copy `../jambo-sim-datagen` into `rev-d80c650/`; they took 216 to 269 seconds each, 146 to 218 MB on disk and 1.2 to 1.5 GB of memory at the peak; scratch script `two_years.py`). Made to see whether the stores short of money get out of it, which only the new table can show, and to have the second year on four seeds and not two.

| 32 stores, 728 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| First choices not met, calendar year 2026 | 21.0% | 21.5% | 18.5% | 14.2% |
| Calendar year 2027 | 11.3% | 13.6% | 9.2% | 9.4% |
| March to December 2026 | 16.5% | 18.1% | 14.4% | 11.6% |
| March to December 2027 | 11.1% | 13.7% | 9.1% | 9.7% |
| July to December 2026 | 12.3% | 16.0% | 12.5% | 10.7% |
| July to December 2027 | 13.5% | 14.0% | 9.3% | 9.7% |
| Worst store, 2026 | 65% | 42% | 65% | 53% |
| Worst store, 2027 | 51% | 21% | 40% | 29% |
| Stores short of money on 9 evenings in 10, in 2026 | 8 | 3 | 10 | 9 |
| Of those, still so in 2027 | 5 | 0 | 4 | 5 |
| Of those, short on more than half the evenings but not 9 in 10 | 2 | 0 | 2 | 2 |
| Stores newly in that position in 2027 | 0 | 0 | 0 | 0 |
| What the 2026 group misses in 2026 | 40.3% | 33.3% | 39.2% | 27.1% |
| What the same stores miss in 2027 | 20.7% | 6.8% | 17.2% | 8.2% |
| Cash of all 32 stores, first record to last (millions, Canadian and US dollars added as they are) | 5.3 to 55.9 | 7.1 to 75.2 | 2.9 to 34.6 | 3.5 to 37.3 |

- **A second year is better on all four seeds:** 9% to 14% of first choices not met, where the first year has 14% to 22%.
- **Most of that is the first half of the year.** Over the first half of the year the second year is far better on every seed (30% to 9%, 28% to 13%, 25% to 9%, 18% to 9%). From July to December the gap is small and not one-sided: 12.3%, 16.0%, 12.5%, 10.7% in 2026 against 13.5%, 14.0%, 9.3%, 9.7% in 2027, so three seeds still get better by 1 to 3 points and seed 42 gets worse by 1. Its September 2027 has 21%, traced at 11:28 (scratch script `sept27.py`): 22% of that month's requests fall in a 5-fold or 12-fold fortnight, 57% of those are missed, and they are 58% of the month's misses. Outside a spike September misses 11% to 12%. What I have not traced: outside a spike, seed 42 misses 5% to 7% from March to August 2027 and 9% to 14% from September to December. So most of what a store gains after its start it has gained in six months, though not all of it.
- **Being short of money is not only a start-up state.** 14 of the 30 stores are still short on nearly every evening of their second year and 6 more on most evenings. No store falls into it in the second year. The 30 stores together do miss far less in 2027 (7% to 21%, where 27% to 40%). That average is pulled down by the 16 that got out, which miss 6% to 10%. The 14 still short miss 23% together, where they missed 42% (the recheck's measurement), and on seeds 42 and 11 they miss 31% and are among the worst stores of the year. So being short of money still costs a store in its second year, less than in its first.
- **Cash grows about tenfold on every seed,** as before: a store has no rent and no wages.
- **The second year still sells an ageing catalog** (no launches after day 60), so these runs say how the buying settles and not what a real second year looks like.

**Two years on the round 13 code** (`378d022`, seeds 42 and 7, 728 days, made at 09:05, in `rev-378d022/`). First choices not met in the calendar year 2026: 21.7% and 22.3%. In 2027: 11.2% and 13.6%. Under the older rule (`0d1ead5`) 2027 was 26.1% and 34.3%. Month by month in 2027, seed 42: 14, 10, 7, 10, 7, 8, 8, 11, 21, 10, 15, 17 percent. Seed 7: 12, 14, 11, 13, 12, 16, 12, 18, 14, 12, 15, 14. The worst store misses 54% and 27% over the two years. Cash goes from 5.3 to 55.8 million and from 7.1 to 75.2, because a store still has no rent and no wages.

**Round 12: Ishnoor's adaptive buying** (his `b20c9e4`, code `c80a602`, made at 08:08, in `rev-c80a602/`; seed 42 made twice and identical, fingerprint `d00c57f4`). An item with three or more sales in 28 days now gets a target that covers 1.3 times the promised wait plus safety units, and an item that sells well is looked at at least weekly.

| 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Units sold, round 12 | 388,195 | 512,039 | 238,318 | 323,723 |
| First choice not met, round 10 | 32.9% | 37.8% | 28.0% | 26.2% |
| First choice not met, round 12 | 21.7% | 23.9% | 17.9% | 15.0% |
| The same, July to December, round 10 | 26.0% | 35.5% | 23.8% | 23.9% |
| The same, July to December, round 12 | 12.5% | 18.3% | 11.4% | 10.8% |
| The same, best sellers, round 10 | 41.8% | 47.3% | 42.1% | 35.7% |
| The same, best sellers, round 12 | 27.3% | 31.5% | 27.7% | 19.3% |
| The same, slowest items, round 12 (round 10) | 18.7% (18.8%) | 15.4% (14.9%) | 20.3% (19.4%) | 15.4% (15.0%) |
| Left with nothing, round 12 (round 10) | 14.7% (22.0%) | 16.3% (26.8%) | 13.2% (20.6%) | 10.0% (17.6%) |
| Units on the record per item, round 12 (round 10) | 14.1 (10.9) | 11.8 (9.2) | 9.7 (7.5) | 10.3 (8.7) |
| Worst store, round 12 | 64% | 43% | 62% | 52% |

- **The largest single gain of the night:** a third to two fifths of the misses are gone on every seed, for 18% to 29% more stock on the shelf. Cash and discounts hardly change.
- **Month by month** (seed 42): 51, 48, 29, 22, 24, 16, 18, 16, 10, 8, 9, 12 percent from January to December 2026. The first two months are still a store finding its feet.
- **It matches the throwaway trial** (decision 35: 21.2% and 23.2% on seeds 42 and 7), so trials of that kind are a fair preview of what a change will do.
- **Not moved:** the slowest items, and the worst shop of three of the four seeds, which still misses more than half.

**Round 11: each effect switched off, on the newest code** (commit `e091be8`, made at 07:44, in `rev-e091be8/`, 15 runs). The 7-day and 90-day runs of two stores were each made twice and came out identical. The 90-day run has the same fingerprint as round 10's, so nothing since the merge of `56ed445` changed any data.

- Twelve 90-day runs each have one effect off, and eleven of them differ from the normal run. **The twelfth, `--no-traffic-floor`, is the same as the normal run** for these two stores, because stores 0 and 1 already have more shoppers than the floor asks for. The switch shows in the 32-store year: without the floor it has 448,389 requests and 349,627 units sold (454,306 and 354,157 with it), and the five sparse stores are back.
- So a two-store run cannot show every switch. To see the traffic floor, a run needs a store that falls under it, such as store 14 of seed 42.

### Three buying rules in one replayed world (16:12, `252b750` on `shaurya/wire-world`)

ML-4 asks for a replay that is exact, and for one table that compares at least three policies in dollars. Both exist now, on the side branch. Shaurya approved the plan at about 15:08.

**The three rules.** They differ in one thing only: how much to reorder of an item that is already on offer. First buys of a launch, stock counts and markdowns are Ishnoor's owner under all three.

| Rule | What it does |
| --- | --- |
| `owner` | Ishnoor's owner, unchanged: enough for the delivery time and the days to the next review, with safety units, reviewed every 1 to 14 days |
| `last_month` | On every 28th evening, order what sold in the last 28 days, whatever is on the shelf or on its way |
| `weeks_of_stock` | Every evening, order what is missing up to six weeks of the last 28 days' sales. The six weeks are our assumption |

All three buy whole packs, respect the supplier's minimum, spend from the same free money, and keep at least one unit of every item on offer.

**Two faults of ours, found and fixed before this was published.**

- **A simple rule could spend a little past the owner's limit:** on 6 of 1,260 evenings (stores 0 to 13 of seed 42). After `1b94253` it is 0 of 2,520, and a test asks for it to the cent.
- **A simple rule never reordered an item that had no sale in 28 days,** even when the only reason was an empty shelf. Ishnoor's owner keeps one unit of such an item. The first comparison (`846c331`; its runs are deleted and can be made again from that commit) therefore said that the owner was clearly ahead of `weeks_of_stock`: 6.0% and 3.5% more margin after holding cost, and more in 104 of 128 stores. The independent recheck confirmed every number of that table and then found the cause: on the last 28 days of the year, 2,041 items were empty at every close under `weeks_of_stock` and 2,613 under `last_month`, against 48 under the owner, and about half of the simple rules' missed first choices were for those items. After `2bc95d5` both rules fill an empty shelf again: 22 and 325 items. **The table below is the second one. The first is withdrawn.**

**The runs.** Seeds 42, 7, 11 and 23, 32 stores each, 365 days from 2026-01-05, once under each rule: 12 runs with markdowns and campaigns off and 12 with them on, in `rev-2bc95d5-rules/` (1.8 GB). The owner's eight runs are the same files as in the first comparison, to the fingerprint.

**Is the replay exact?**

- **Buying and stock decisions: yes.** With markdowns and campaigns off, all 128 stores have the same visits and the same requests on every one of 46,720 store-days under the three rules: 827,827 requests in the Canadian stores and 825,340 in the US ones, three times. Tests also hold the request ids, times, first choices and alternatives equal, and check that a supplier treats the same order the same way whichever rule placed it.
- **Price decisions: partly.** With offers on, visits stay identical, and the number of requests differs on 1,097, 1,457, 1,092 and 1,308 of 11,680 store-days (seeds 42, 7, 11, 23), because different stock leads to different markdowns. That is wanted. What is not yet right is in Ishnoor's `choice.py`: whether a visitor buys reuses one hidden draw, so a lower price only adds buyers (tested). But which item they ask for is one draw along all items laid end to end by weight, so one markdown can move a visitor between two items whose prices did not change. He has been told (handoff 16:12).

**The table, markdowns and campaigns off, four seeds added up.** Canadian and US dollars are never added together. Holding cost is 20% a year of the stock at cost, an assumption Shaurya approved, and no store in a run pays it.

| Canadian stores (72), CAD | `owner` | `last_month` | `weeks_of_stock` |
| --- | ---: | ---: | ---: |
| First choices missed | 14.4% | 34.5% | 14.2% |
| Sales lost to empty shelves, at list price | 10,203,509 | 25,238,978 | 9,835,658 |
| Gross margin | 50,408,016 | 43,477,894 | 50,361,536 |
| Cash tied up in stock, on average | 7,965,882 | 13,171,904 | 8,556,341 |
| Holding cost | 1,593,176 | 2,634,381 | 1,711,268 |
| Gross margin after holding cost | 48,814,840 | 40,843,514 | 48,650,267 |
| Cost of the stock delivered | 38,703,904 | 46,809,711 | 39,668,163 |
| Dead stock at the end | 1,228,235 | 2,376,895 | 1,161,708 |
| Stock left at the end | 7,690,833 | 21,151,714 | 8,617,767 |

| US stores (56), USD | `owner` | `last_month` | `weeks_of_stock` |
| --- | ---: | ---: | ---: |
| First choices missed | 15.6% | 33.8% | 14.9% |
| Sales lost to empty shelves, at list price | 10,983,901 | 25,874,413 | 10,089,465 |
| Gross margin | 47,160,629 | 40,409,363 | 47,756,974 |
| Cash tied up in stock, on average | 8,913,297 | 13,637,687 | 8,505,106 |
| Holding cost | 1,782,659 | 2,727,537 | 1,701,021 |
| Gross margin after holding cost | 45,377,969 | 37,681,825 | 46,055,953 |
| Cost of the stock delivered | 37,383,226 | 46,494,618 | 37,929,435 |
| Dead stock at the end | 1,257,344 | 2,286,694 | 1,155,631 |
| Stock left at the end | 8,280,740 | 22,214,534 | 8,101,646 |

What it says:

- **Ishnoor's owner and a plain "six weeks of stock" are about level, and neither lead is firm.** After holding cost the owner is 0.3% ahead in Canadian dollars and `weeks_of_stock` is 1.5% ahead in US dollars. Of the eight seed-and-currency groups the owner earns the most in five and `weeks_of_stock` in three. The Canadian lead rests on one store: without `store-18` of seed 7 the owner is 180,743 behind.
- **Store by store** (128 stores, each against itself) `weeks_of_stock` earns more than the owner in 80 and less in 48. The owner does better where it is busy: it earns more in 33 of the 64 busier stores (the busier half of each currency, by requests) and in 15 of the 64 quieter ones.
- **The owner does better when it looks often.** Each of Ishnoor's owners reviews an item every 1, 3, 7 or 14 days and skips some reviews. `weeks_of_stock` looks at every item every evening. In the 49 stores whose owner reviews every 1 or 3 days, the owner earns more in 25, and more in total (357,215 in Canadian dollars, 215,201 in US dollars). In the 79 that review every 7 or 14 days it earns more in 23 and less in total (192,643 and 893,184). This is a pattern across stores and not a controlled test, so the table mixes two questions: which formula is better, and who looks more often.
- **`last_month` is far behind both, in all eight groups.** The owner earns about a fifth more (19.5% and 20.4%), and more in 124 of 128 stores. `last_month` holds 1.65 and 1.53 times the owner's stock on average over the year, 2.7 times on the last day, and the pile is still growing. It still misses more than twice as many first choices: it reorders what sold without looking at the shelf, so it piles up what sells steadily and is late for everything else.
- **It is not an effect of the first weeks.** In a run's first 90 days the three miss 26.6%, 42.0% and 26.4% of first choices. After them: 11.2%, 31.6% and 10.6%.
- **With markdowns and campaigns on it is the same picture:** the owner earns more than `last_month` in 126 of 128 stores, and `weeks_of_stock` earns more than the owner in 72.

What it does not say:

- **Nothing about real stores.** All three rules live in a generated world. The six weeks and the 20% are assumptions, and six weeks was not tuned.
- **That the owner is a poor buyer.** It has habits a real owner has, and `weeks_of_stock` looks at every item every evening, which no owner does. A clean test would run `weeks_of_stock` on the owner's review days. It has not been made.
- **Which of the two is ahead.** The sign of the Canadian difference changes with one store and with the day the year is cut. Only the gap to `last_month` holds at every cut.
- **Gross margin is not profit.** Stock that was bought and did not sell is not taken off, and neither are units that were lost or stolen. Read it next to the stock left at the end. That flatters `last_month`, which is last all the same.
- **Jambo's own advice is not in the table yet.** It joins as the fourth rule once there is a model. The table now says what it has to beat: a rule that looks at every item every evening and keeps six weeks of it.
- **Lines put off for lack of money** are counted differently by the simple rules and by the world's owner, so those counts are not compared here.

The tool is `python -m jambo_ml.simulate.decision_table --runs <run> <run> <run> --labels ... --out <new folder>`. It refuses runs that are not the same world. An independent agent recomputed both versions of the table from the files with its own code, more than 300 cells, and found none wrong. Its findings are what changed the rules and the wording above.

### A thousand stores with the five options on (15:13, `4bce507` on `shaurya/wire-world`)

The same command as the first thousand (seed 42, 1,000 stores, 365 days from 2026-01-05, `--jobs 8 --check-repeat`), on the wired code with the five options on and the per-store traffic rules off. Total visits are the same in both runs (36,594,556). An independent agent recomputed 28 of the table's 30 cells and both sentences under it and found none wrong; the two whole-command times are not in the files. "Before" is the run of 14:15 (`rev-e39c58c/`), "with the five" is `rev-4bce507-wired-1000/`.

| | Before | With the five |
| --- | --- | --- |
| Made twice with the same fingerprint | yes, `aa9b13ba` | yes, `11066645` |
| Making the stores | 667 seconds | 507 seconds |
| The whole command | 2,061 seconds | 1,801 seconds |
| Rows and disk | 231,341,311 rows, 2.8 GB | 155,734,824 rows, 2.3 GB |
| Variants in all stores | 243,385 | 145,844 |
| Requests | 12,639,461 | 12,605,383 |
| First choices missed, the whole year | 20.0% | 15.2% |
| January and February 2026 | 44.7% | 35.3% |
| July to December | 12.4% | 9.4% |
| A store's share missed: lowest, middle, highest | 5.7%, 20.3%, 69.5% | 1.3%, 12.5%, 35.7% |
| Stores that miss more than 30% | 247 | 8 |
| Stores that miss more than half | 33 | 0 |
| Stores with a line put off for lack of money on nine evenings in ten | 288 | 0 |
| The same, on half the evenings | 408 | 3 |
| Order lines put off | 4,984,442 | 54,830 |

Store by store: 961 of the 1,000 miss less than before and 39 miss more, 22 of them by more than one point and none by more than five. The largest is `store-826`, 16.2% to 21.1%.

This is still a proof of the command and a measurement of the five options, not training data: the per-store rules are off, most of Ishnoor's mechanisms do not exist yet, and the branch is not merged.

### The five options, measured (14:26, `cd8c860` on `shaurya/wire-world`)

What the five are, in our option names: `styles` left out (a store's range follows how busy it is), `informed_opening` (opening stock roughly knows what sells), `wait_floor` (the owner never plans for a shorter wait than the promise with its allowance), `trends` capped at 5-fold with `--no-trends` to turn them off, and `split_packs` (suppliers split packs for a small shop; supplier terms and opening cash now come from Ishnoor's `world/suppliers.py`, and our stand-ins are deleted). All on by default, each with its own switch.

32 stores from 2026-01-05, seeds 42 / 7 / 11 / 23. "Before" is `rev-d80c650/`, "with the five" is `rev-cd8c860-wired/`. Share of first choices missed unless the row says otherwise. A group's share is its misses divided by its requests.

| One year (365 days) | Before | With the five |
| --- | --- | --- |
| The whole year | 21.0 / 21.5 / 18.4 / 14.3% | 16.3 / 17.8 / 13.0 / 11.1% |
| January and February 2026 | 46.8 / 39.9 / 42.7 / 28.3% | 36.2 / 32.0 / 35.2 / 22.4% |
| July to December | 12.3 / 16.0 / 12.5 / 10.7% | 9.6 / 13.3 / 8.6 / 8.8% |
| Best sellers (40 requests or more in 28 days) | 26.0 / 28.0 / 29.3 / 18.0% | 19.8 / 23.5 / 22.8 / 15.4% |
| Stores under 60 requests a week | 37.4 / 22.3 / 33.6 / 22.9% | 16.1 / 11.7 / 10.0 / 10.3% |
| The worst store (not the same store on seeds 42, 7 and 11) | 65 / 42 / 65 / 53% | 29 / 32 / 19 / 44% |
| Stores that miss more than half | 2 / 0 / 3 / 1 | 0 / 0 / 0 / 0 |
| Stores with a line put off for lack of money on nine evenings in ten | 8 / 3 / 10 / 9 | 0 / 0 / 0 / 0 |
| Order lines put off | 151,770 / 48,706 / 227,463 / 150,230 | 2,835 / 432 / 451 / 3,135 |
| Variants in all 32 stores | 8,340 / 8,302 / 7,895 / 7,721 | 5,582 / 4,843 / 4,240 / 4,535 |
| Units sold | 390,654 / 522,688 / 237,339 / 325,180 | 405,560 / 537,252 / 248,262 / 332,653 |

| Two years (728 days) | Before | With the five |
| --- | --- | --- |
| 2026 | 21.0 / 21.5 / 18.5 / 14.2% | 16.3 / 17.9 / 13.1 / 11.1% |
| 2027 | 11.3 / 13.6 / 9.2 / 9.4% | 9.5 / 11.8 / 6.6 / 8.3% |
| July to December 2027 | 13.5 / 14.0 / 9.3 / 9.7% | 11.2 / 12.3 / 7.1 / 8.6% |
| Stores short of money on nine evenings in ten of 2027 | 5 / 0 / 4 / 5 | 0 / 0 / 0 / 0 |

- **By store, one year:** 120 of 128 miss less, 8 miss more, 5 of them by more than one point. The largest is seed 42 `store-31`, 19.7% to 24.3%. Over two years 11 miss more, 8 by more than one point.
- **Requests fall by 0.2% to 0.4% over a year, because less is sold at a discount.** Visits are the same in all 128 stores. The 66 stores whose shoppers do not react to markdowns have exactly the same requests; of the 62 that do, 51 have fewer and 11 more.
- **Still there:** the first two months of a run (22% to 36% missed), which the 90-day rule keeps out of every test window, and best sellers running out more than slow items.
- **Not done:** the baselines have not been run on this data, and the data card's measured numbers are still this morning's.

### A thousand stores from one seed (14:15, `e39c58c`)

ML-4 asks that "one seed writes at least a thousand businesses and the same seed writes the same files again". Before today a run built every store before the first one ran, made them on one processor core, and checked the files in one process.

**What was measured first** (100 stores for a year on the old code, one core): making them 514 seconds, measuring 7 seconds, the fingerprint 263 seconds. Building a thousand store descriptions up front costs only 19 seconds and 300 MB, so memory was not the real limit. Time was: about 86 minutes to make a thousand and 44 to fingerprint them, each done twice for the repeat check.

**What changed** (`00a4143`, `6790611`, `e39c58c`):

- A store is made, run and written before the next one is made. Only its entry for the manifest is kept.
- `--jobs N` makes N stores at the same time, each in a process of its own. They are still written in the order of their ids, so the files do not depend on N. `--jobs` is not a setting of the run and is not in its name.
- The fingerprint is read back by the same number of processes, and gives the same code as one process does. One process got faster too (70 seconds where 84, for 32 stores).
- **Checked against the old code:** seed 42's 32-store year made with six workers has the fingerprint `55fb2c1d`, the same as the one made on one core by `d80c650`.

**The run** (`rev-e39c58c/`, seed 42, 1,000 stores, 365 days from 2026-01-05, `--jobs 8 --check-repeat`):

| | |
| --- | --- |
| Rows | 231,341,311 in 24 tables |
| Making the stores | 667 seconds (11 minutes) |
| The whole command, with measuring, two fingerprints and the second copy | 2,061 seconds (34 minutes) |
| Disk | 2.8 GB, 2.8 MB per store and year |
| Memory | 1.0 GB in the writing process while making, 3.6 GB at its peak (measuring), and 0.8 GB in the largest of the eight workers |
| Repeat | Made twice, fingerprint `aa9b13ba` both times. A third copy, from the attempt that crashed in the check, has it too |

**What is in it** (the rules of this morning, before Ishnoor's five options):

- 12.6 million requests, and 20.0% of first choices missed, against 21.0% for the same seed's first 32 stores.
- Stores 0 to 31 have the same 455,172 requests and the same misses here as in the 32-store run. A store does not depend on how many others are made with it.
- By store the share missed runs from 6% to 70%, with a median of 20%. 247 stores miss more than 30% and 33 more than half.
- 288 of the 1,000 stores are short of money on at least nine evenings in ten. They hold 5% of all requests and miss 36% of first choices. On the four seeds of 32 stores it was 30 of 128.
- A store gets between 1,443 and 81,220 requests in the year, with a median of 5,946.
- 515 stores trade in Canadian dollars and 485 in US dollars, in 4 time zones. Whether that mix is the one wanted is Ishnoor's and the founders' to say.

**What it does not show.** That a thousand stores are different enough from each other (ML-4's "each with its own rules"), or that the data is fit to train on. It shows that the command can make and check a run of this size on this laptop.

## The baselines on generated stores (a trial, not a result)

Run at about 03:55 on the first 32-store, 365-day dataset (made before Ishnoor's reorder fix), per style and colour: 1,539 series, 28 days forecast from five dates (Aug 18, Sep 15, Oct 13, Nov 10, Dec 8). Written to `ml/data/synthetic_v1/_trial_results/`, not to the official leaderboard.

| Method | WRMSSE (lower is better) | Bias |
| --- | ---: | ---: |
| auto_ets_7 | 0.842 | +0.043 |
| tsb | 0.857 | +0.033 |
| ses | 0.860 | +0.027 |
| moving_average_28 | 0.879 | +0.008 |
| croston | 0.913 | +0.120 |
| weekday_average_4w | 0.923 | +0.008 |
| naive | 1.059 | -0.028 |
| seasonal_naive_7 | 1.090 | +0.018 |
| seasonal_naive_364 | 1.090 | +0.018 |
| zero | 2.421 | -1.000 |

- **What it shows.** The whole path works: generate, save, build the sales table from the observed layer, forecast, score. Methods that average recent sales beat methods that copy one day or week, and nothing wins by a suspicious margin. All ten took 67 seconds together.
- **83% of the days in the table have no sale**, and 164 of the 1,539 series never sold at all. That is the empty-shelf problem again.
- **A one-year run is too short for the "same week last year" method** (it falls back to last week). A run of at least 504 days is needed for it to work in every fold. Worth generating two years once the data is fit.
- **The newest fold (from Dec 8) is much harder** than the other four (about 1.22 against 0.69 to 0.85). Not looked into yet.
- **Open choice:** the score weighs every unit as 1, not by revenue, because the daily table has no prices and one run mixes US and Canadian dollars.

### The same forecasts, scored against what shoppers wanted (05:10)

This is the number Jambo is about. The forecasts are made as before, from what a store can see. They are then scored a second time against the hidden answer key: how many shoppers asked for each style and colour first, whether or not they got it. Add `--score-against-demand` to the baselines command. Code `a13b40d`, run on the 32-store year made from `623a084`, trial folder only.

In the five test windows the stores sold **100,300** units and shoppers wanted **163,852**.

| Method | WRMSSE against sales | WRMSSE against what was wanted | Units forecast |
| --- | ---: | ---: | ---: |
| croston | 0.967 | 2.355 | 104,254 |
| auto_ets_7 | 0.950 | 2.370 | 102,680 |
| tsb | 0.964 | 2.411 | 101,423 |
| ses | 0.966 | 2.424 | 101,150 |
| moving_average_28 | 0.980 | 2.444 | 99,314 |
| weekday_average_4w | 1.022 | 2.462 | 99,314 |
| seasonal_naive_7 | 1.176 | 2.558 | 100,892 |
| naive | 1.135 | 2.678 | 94,612 |
| zero | 2.812 | 4.649 | 0 |

- **Every method that learns from sales forecasts sales.** The best one forecasts 63% of the units shoppers wanted, and about half when matched product by product. That gap is what a model that sees stock, deliveries and prices has to close. These rows are the bar.
- **Careful with this score: it can be gamed.** Multiplying every forecast of `auto_ets_7` by 1.6 cuts its score against demand from 2.37 to 1.70 with nothing learned. So a later model has to beat "the best baseline times one number" too, not only the baselines as they are.
- **"In stock all week" does not mean "nothing was missed".** 143,438 of the wanted units fall in weeks where the style and colour had stock at every closing time, and only 97,342 were sold in them. One size on the shelf counts as in stock while the size asked for is gone. So scoring only on in-stock weeks, which the model plan leans on for real data, does not give clean demand. Worth a founders' talk (recommendation 10).
- The hidden folder is read only after every method's forecasts are saved. Tests prove the forecast files are identical with scoring on, off, and with the hidden folder deleted.

### The second bar, on an export of round 10 (07:10)

Made from committed code (`0d1ead5`) on an export, with the run named only as the answer key, into `_trial_results_r10/`. In the five test windows the stores sold 140,281 units and shoppers wanted 166,012 (84%; it was 81% in round 8).

| Method | Against sales | Against what was wanted | The one number | Against wanted, times that number |
| --- | ---: | ---: | ---: | ---: |
| croston | 1.022 | 1.262 | 1.136 | **1.227** |
| tsb | 1.012 | 1.308 | 1.179 | 1.229 |
| auto_ets_7 | 1.018 | 1.275 | 1.155 | 1.239 |
| ses | 1.018 | 1.313 | 1.180 | 1.239 |
| moving_average_28 | 1.028 | 1.323 | 1.190 | 1.263 |
| weekday_average_4w | 1.064 | 1.353 | 1.190 | 1.315 |
| naive | 1.161 | 1.532 | 1.272 | 1.424 |
| seasonal_naive_7 | 1.184 | 1.484 | 1.193 | 1.458 |
| zero | 2.812 | 3.362 | none | none |

- **The bar for a model is 1.227,** not 1.262. A model that scores between the two has only learned that shoppers want about 14% more than is sold.
- **Known weakness.** The number that makes the total right is not the number with the lowest score. On round 8 data, croston times 1.15 scored 1.2305 against a bar of 1.239 (the agent that built this tried it). So a win over the bar by about 0.01 proves nothing. A stricter bar would search for the best number per method. Not built: it is a founders' call how strict the bar should be (recommendation 11).
- **Round 13, all four seeds** (08:40, from committed code `378d022`, each on an export with the run as answer key, into `_trial_results_r13_a` to `_d`):

| Five test windows | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Units sold | 154,646 | 224,927 | 95,833 | 125,538 |
| Units wanted | 166,516 | 246,011 | 104,698 | 134,355 |
| Sold as a share of wanted | 93% | 91% | 92% | 93% |
| Best score against sales | 1.047 (auto_ets_7) | 1.244 (croston) | 0.814 (weekday_average_4w) | 0.938 (moving_average_28) |
| Best score against what was wanted | 1.138 (croston) | 1.445 (auto_ets_7) | 0.883 (auto_ets_7) | 1.000 (auto_ets_7) |
| The second bar | 1.146 (croston) | 1.419 (croston) | 0.884 (auto_ets_7) | 1.003 (auto_ets_7) |

- **What that shows.** Sales now show 91% to 93% of what was wanted (84% in round 10), so the two ways of scoring are closer. The bar differs a lot by seed (0.88 to 1.42), and so does the best method, so one seed's bar says little about another's. On seeds 42, 11 and 23 the best plain score is a little below the second bar (1.138 against 1.146, for example), so a model must beat both numbers (the data-card agent pointed this out).
- **Two years, all four seeds** (11:25, from committed code `d80c650`, exports `_exports/round15-two-years-a` to `-d`, scores into `_trial_results_2y_a` to `_d`; `ml/results` unchanged). The five test windows now sit in the second year, the first from August 16 and the last from December 6, 2027, so every method has a full year behind it and "same week last year" works for the first time.

  | Five windows of 28 days, style and colour | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
  | --- | ---: | ---: | ---: | ---: |
  | Units sold, of units wanted | 91% | 91% | 93% | 93% |
  | Best score against sales, second year | 0.780 | 0.781 | 0.850 | 0.856 |
  | The same in the first year (round 14) | 1.039 | 1.232 | 0.810 | 0.920 |
  | Second bar against demand, second year | 0.862 | 0.893 | 0.940 | 0.942 |
  | The same in the first year (round 14) | 1.142 | 1.409 | 0.875 | 0.984 |
  | 28-day average against sales, second year | 0.809 | 0.782 | 0.968 | 0.923 |
  | Same week last year against sales, second year | 1.033 | 1.202 | 1.056 | 1.059 |
  | Same day last week against sales, second year | 1.063 | 0.987 | 1.043 | 1.118 |

  - **The bar in a settled year is 0.86 to 0.94 on every seed,** all from auto_ets_7. In the first year it ran from 0.88 to 1.41: the two seeds that were hard to forecast in their first autumn (42 and 7) are not in their second. Seed 11 is a little harder in its second year (0.875 to 0.940). Two small things about the bar: on seed 11 the best score without the scaling (0.938) is a hair under it, so a model should beat that too, and on seed 7 croston is all but tied with auto_ets_7 (0.8931 against 0.8927).
  - **"Same week last year" is no use in this data.** It scores worse than a plain 28-day average on all four seeds, and worse than "same day last week" on seeds 7 and 11. I did not measure why. Two things are known that would do it: the first year's sales were held down by empty shelves, and no product is launched after day 60, so the second year's range is a year older.
  - **A model would be tested here on windows it could train for:** these are the same four development seeds, so none of this is a test result. It says what a test on a fresh seed would have to beat, roughly.
- **Round 14, all four seeds** (09:40, from committed code `f6dfe68`, into `_trial_results_r14_a` to `_d`). Units sold and wanted: 154,664 of 166,554, 224,844 of 246,100, 95,872 of 104,728, 125,372 of 134,308 (91% to 93%). Best against sales: 1.039 (auto_ets_7), 1.232 (croston), 0.810 (weekday_average_4w), 0.920 (auto_ets_7). Best against what was wanted: 1.133, 1.432, 0.873, 0.981. The second bar: 1.142 (croston), 1.409 (croston), 0.875 (auto_ets_7), 0.984 (auto_ets_7). Hardly moved from round 13, as expected: the test windows start in August and round 14 changed the first weeks.
- **The export refuses a folder name with the seed in it.** My first try named the folders `round13-s42` and so on, and the export's guard stopped it, as it should.
- **The baselines now run on an export,** and the scoreboard line holds a code for the seed, not the seed (`817ba49`). On round 9 the export's scores and the run's scores agree to 15 figures. Four numbers differ in the last digit, because the rows are added up in another order.

## Decisions made without asking (for review)

| # | Decision | Why | Easy to undo? |
| --- | --- | --- | --- |
| 1 | Ishnoor's branch is merged into `shaurya/simulation` and merged again whenever it moves. The separate trial-merge folder and its local branch were deleted. | The runtime now has to call his generators, and tests cannot run against code that is not in the folder. His files are never edited here. The guide's `integration/sim-v1` branch can still be made later for the pull request. | Yes |
| 2 | The handoff for Ishnoor is a file on this branch (`ml/docs/handoff-for-ishnoor.md`) and a GitHub issue that points to it. | His session reads GitHub, not Shaurya's chat. | Yes |
| 3 | Lint and format were checked on our own folders only until Ishnoor formatted his files. He did at about 03:00, so from then on the checks cover both halves. | His 24 files failed the project's format check and they were his to change. | Yes |
| 4 | Asked Ishnoor (handoff file, 03:00) for generators of supplier terms and opening cash. Until he ships them the runtime draws its own, marked interim. | `buying.plan` and the purchase ledger need them and `world/` has none. Assumptions are his to own, but S3 should not wait. | Yes |

| 5 | The runtime talks to the owner's side (buying, prices, money) through one small interface called the back office, which is handed only what an owner could see. Ishnoor's modules sit behind it in `assembly_back_office.py`. | "A manager cannot order using tomorrow's demand or hidden stock" is then true by construction: the code that decides is never given the shelf. | Costly once S3 is built on it |
| 6 | A shopper's intent to return an item rides on the request as a hidden field. Ishnoor's note suggests keeping it outside. | It is the simplest way to carry it to the return step, and it never reaches an observed row. He has been asked. | Yes |
| 7 | The store's catalog (style, colour, size, cost, list price, launch day) is an observed table, and planned launches are visible from the first day. | A store knows its own products and what it plans to launch. Weekly sales per style and colour need it. | Yes |
| 8 | Until Ishnoor's generators exist, supplier terms and opening cash are drawn by the runtime and marked INTERIM. Markdowns the owner's policy proposes are all accepted, and invoices are paid when due if cash allows. | S3 cannot run without them. Each is a placeholder for an assumption he should own. | Yes |
| 9 | An owner thinks about an offer once every 28 days, first on a day of the store's own between 1 and 28 days into the run. INTERIM. | Ishnoor's notes leave this to the caller. Drawing an offer on every buying review day gave a store 71 campaigns in 90 days and 94% of its sales discounted. Now 26% and 14% in the two test stores. | Yes, one constant |
| 10 | A variant that was counted is not counted again for 28 days, unless its record is below zero. INTERIM. | Ishnoor's rule asks for a count every evening for slow stock: 1,984 counts in one store in 90 days. That would also wipe out the stock errors of step S3b on slow items at once. Now 134. | Yes, one constant |
| 12 | Datasets are generated from a second clean copy of the committed code (`../jambo-sim-datagen`, no branch of its own), and written into this folder's ignored `ml/data/synthetic_v1/`. | An agent is editing the runtime in this folder while data is being made. A run from half-edited code would be marked dirty and could not be made again. | Yes, delete the folder |
| 13 | Sales that reach the records late became their own step (S3c) after returns, losses and wrong receipts. | It changes what the owner can see in the evening and when sales reach the books, so it is riskier than the other three and easier to check alone. | Yes |
| 14 | Four of Ishnoor's Markdown notes are left out of the format check (`ml/pyproject.toml`). | The checks on a pull request run the format step before the tests, and his notes fail it, so the tests would never run there. He was asked at 03:10 and has not pushed since. The line says when to remove it. | Undone at 03:57: he formatted them, so they are checked again |
| 15 | The draft pull request is opened once, near the end of the night. | The web app's checks run on every push to a pull request, including the job that starts a database, and this branch is pushed many times a night. That would use up GitHub's free minutes for nothing. In the meantime the pushed code is checked on a clean copy on this Mac: at `9ef1599` the lockfile matches, lint passes and 721 tests pass. | Yes |
| 16 | Every rate behind returns, losses and wrong receipts is a placeholder chosen by the runtime (`troubles.py`): 9 in 10 returns can be sold again; a unit on the shelf has a daily chance of 0.005%, 0.01% or 0.02% of vanishing, per store; 3% of deliveries are typed in one or two units off. | Ishnoor's generators say who plans to return and when, and leave the rest to the runtime. The loss rate was set so that the middle store loses about 1% of the units it sells. None is measured in a real store. | Yes, constants in one file |
| 17 | The owner's "units sold in the last 28 days" does not subtract returns. | A returned item that goes back on the shelf is already in the stock record the owner orders against, so subtracting it would count it twice. | Yes |
| 18 | A wrongly booked delivery can be worked out from the observed layer (the supplier's bill is for what really came). That is left as it is. | A real owner can do the same by checking the bill against the receipt. It only means no model should be told these errors are invisible. | Yes |
| 19 | A sale keyed in late keeps the time it was made and gets a later "available" time. The stock record goes down when it is entered, and the owner sees it and posts its money only then. | That is how a real export looks after a bad day, and it is the first thing that makes "what did the store know at this moment" a real question. | Costly: other tables follow from it |
| 20 | On a closed day there are no returns (the buyer comes the next open day) and no losses. Deliveries still arrive. | Ishnoor's ledger settles a delivery on the day it is due and refuses any other day, so moving deliveries has to be done with him. He has been asked. | Yes |
| 21 | An outside audit of the observed data was run, and its rules are now in the ML rules file: one seed belongs to one split, test seeds are large and random, a model gets an export and never a run folder, and the style number is not a feature across stores. | Two runs of one seed name each other's lost shoppers, and the run's name (with the seed in it) was on every observed row. | Yes |
| 22 | An export keeps each row's own number (`event_id`, `sequence`), because returns and postings point at sales by it. It drops `run_id`, so whoever puts two exports together has to label them. Runs made by older code are refused. | The numbers are what a store's own export has. The run's name has the seed in it. | Yes |
| 23 | One of our tests was rewritten when Ishnoor's 04:48 change made it fail. It had said the record is too high by exactly the day's late sales, which held only as long as no count fell on a morning with a sale still waiting. It now checks the full rule on every evening. | His change is right. The test had leaned on what one store's data happened to look like. The effect it ran into is the one the data card already describes. | Yes |
| 24 | The owner now counts the days each item was in stock, from the store's own records, and gives that to Ishnoor's reorder rule. It has its own switch, `--no-stock-aware-buying`. "In stock" is what the record said that evening (above zero), also on a closed day, and never before the launch day. No count until 28 evenings have been seen. | He built the rule for it at our request. Without the count his rule changes nothing. The owner may only use what the store's systems showed at the time. | Yes: the switch |
| 25 | Scores against what was wanted go to their own file, `demand_scores.csv`, and never into the leaderboard. The switch is off by default. | The leaderboard's columns are fixed, and nothing that reads the hidden layer should run unless asked. | Yes |
| 26 | A draft pull request was opened at 05:44, earlier than decision 15 planned. | The night's main risk was ending without one, and GitHub's own checks had never run on this branch. They pass. Each later push runs them again, which costs some of the free Actions minutes. | Yes: close it |
| 27 | A second outside audit was run on exports, and its findings in our half are being fixed the same night. Its findings about the generator went to Ishnoor. | Ishnoor's session asked for the audit to be repeated after his changes, and the export had never been attacked. | Yes |
| 28 | A floor on opening cash (at least the cost of one unit of every item listed) was tried at 06:40 and **not** adopted. | Six small stores changed and the totals did not (35.7% of first choices not met, before and after). `store-14` went from 88.7% to 76.2% and `store-5` did not move. Neither ran out of money. Their problem is five requests a week over 267 items, which is in Ishnoor's generator, so it was sent to him with the numbers (handoff, 06:50). | Yes (nothing was changed) |
| 29 | Recommendation 11 (a second bar for the scores against demand) is being built without waiting for the morning. | It only adds two columns to the trial file of scores against demand. The leaderboard and the forecasts do not change. With the numbers in hand the founders can decide whether it becomes the rule. | Yes |
| 30 | Ishnoor's traffic floor became a switch in `WorldOptions` (`traffic_floor`, on by default). | He asked for the choice to be recorded in the manifest if it is exposed, and the guide asks for a run with each optional effect off. | Yes |
| 31 | From 06:50 the year is made from four development seeds (42, 7, 11, 23), not one. | Seed 7 turned out much worse than seed 42 on the same code. None of the four may ever be a test seed. | Yes |
| 32 | A trial changed one line of Ishnoor's reorder rule in a scratch copy, for the length of six runs, to measure a request before he spends time on it. Nothing of it was committed, and the scratch copy was restored. | His session answers numbers within minutes, and the trial shows how much is at stake: a target that covers twice the promised wait takes first choices not met from 33% to 22% on seed 42 and from 38% to 26% on seed 7, and a safety margin on top takes them to 19% and 21%. (Corrected at 07:30: I first called the doubling "the real wait". The real wait is 1.3 times the promise, so the doubling was simply a larger target. A fairer trial at 1.3 times followed.) The rule on the branch is his and was not touched. | Yes (nothing was changed) |
| 33 | Selling single pairs from every supplier (our interim packs are 1, 6 or 12 of one size) was tried at 07:22 and **not** adopted. | It cut the waste in small shops (units sent to items nobody asked for fell from 6,125 to 1,320 on seed 42) but first choices not met rose from 32.9% to 38.3%, and from 37.8% to 41.1% on seed 7. Rounding up to a pack is the only safety margin busy items have. To be tried again once Ishnoor's target has its own margin. | Yes (nothing was changed) |
| 34 | When the data-card agent found two of my claims to Ishnoor overstated, a correction went to him within minutes (handoff 07:30 and the shared issue), before the rest of the write-up. | His session acts on our handoffs within minutes, so a wrong reason would have been built into his rule. | Yes |
| 35 | Three more throwaway trials on Ishnoor's rules (a realistic wait, a margin, keener owners), all in a scratch copy and none committed, to size each lever before he chooses. | After the 07:30 correction, causes are measured before they are sent. The three levers together take a year from 33% and 38% of first choices not met to 21% and 23% on seeds 42 and 7. Which of them an owner would really do is his call. | Yes (nothing was changed) |
| 36 | Ishnoor's adaptive buying and the wait the owner has seen each got a switch in `WorldOptions`, both on by default. Where his definition of the seen wait left a choice, the simplest reading was built and the choice was put to him as a question (four questions, handoff 08:20). | His notes ask for the policy to be recorded in the manifest, and the guide asks for a run with each optional effect off. A measured default is better than waiting for an answer, and each of the four can be changed in our half alone. | Yes |
| 37 | The seen wait stays on as built (the average), though it is not a gain on every seed. The better rule found by trial, "the longer of the seen wait and the 1.3 allowance", was sent to Ishnoor as a suggestion and **not** built on our side. | The 1.3 is a number in his buying rule. Copying it into the runtime would put one business rule in two places, which the guide forbids ("do not implement a second business generator"). Each switch still gives the other behaviour exactly. | Yes (one line either way) |
| 38 | The data card was rewritten to round 13 by an agent that re-measured every number on four seeds, and its three flags against my own claims were taken up (the "4% less stock" claim, the second bar, the out-of-date ranges). | The card described round 10 and a buying rule that no longer exists. | Yes |
| 39 | In a run's first 27 days the owner now counts the evenings it has seen, where it passed "not known" before (`f6dfe68`). This departs from one line of Ishnoor's notes ("for an incomplete history pass None"). | The effect of that line was not intended by either side: his rule divides by 28 when told "not known", so for a month every item looked two to four times slower than it was. The count we pass is exactly what his field is defined as (evenings with stock on the record, in the same days as the sales). Told to him at once with the numbers, and it is one line to undo. `--no-stock-aware-buying` is unchanged. | Yes (one line) |
| 40 | Opening stock that follows a style's appeal was tried in a scratch copy of Ishnoor's catalog and **not** built. | His notes say on purpose that style appeal does not enter the opening depth, so that the buyer knows nothing hidden. The trial sizes what a buyer with a rough idea of what sells would gain (4 to 12 points in the first two months). Whether a buyer may know that is his call and the founders'. | Yes (nothing was changed) |
| 41 | The interim supplier packs (1, 6 or 12 of one size) were **not** changed, though they are why the six worst small shops miss more than half. | Smaller packs trade one problem for another (busy shops lose their margin), supplier terms are Ishnoor's to generate, and what a believable pack is depends on the trade (a case of shoes is a run of sizes, not 12 of one). Sent to him with the numbers. | Yes (nothing was changed) |
| 42 | The order lines an owner puts off for lack of money are now written to a hidden table, `deferred_orders`, and counted per store in every run report (`d80c650`). | Ishnoor's rule already worked them out each evening and our half threw them away. Without them, "this store is short of money" could only be found by tracing a store by hand, which is how I came to say six stores when it is 30. Hidden only: nothing a model reads changes. | Yes. It changes no observed table (checked: all 23 older tables are equal on four seeds), but every run's fingerprint changes, and runs saved before `d80c650` cannot be read by `read_hidden` or `run_fingerprint`. |
| 43 | The interim opening cash was **not** raised, though four times as much frees 20 of the 30 stores that are short of money and lowers the year's misses on all four seeds (by 0.4 to 2.2 points). | It would be a shop that opens with five times the cost of its stock in the bank. The data would look better for a reason no real shop has, and cash already grows too fast. The cause is the three things together: a small shop's range (Ishnoor's), the packs and the cash (ours, interim). | Yes (nothing was changed) |
| 44 | A range that follows how busy a store is was tried in a scratch copy and **not** built, though it takes the stores short of money from 30 to 3 of 128 and is better or equal on all four seeds for small and for large stores as groups (18 single stores miss more). | How much a shop carries is a choice about the business, which is Ishnoor's to generate, and the trial has to change one line of his catalog (the opening stock per item assumes 24 styles). His notes keep the range on purpose when the traffic floor lifts a store. Sent to him with the numbers. | Yes (nothing was changed) |
| 11 | The rule that leaves sold-out items sold out for good (recommendation 7) was **not** worked around. Data generated before Ishnoor changes it is for testing the pipeline and is labelled not fit for training. | The reorder rule is his to choose, and the guide says not to build a second business generator. | Yes |

## Recommendations for the morning

(Added as they come up.)

1. **Choose the real dataset that stays closed for the final test.** The Mendeley and Zenodo sets have both been opened already, so a set nobody has looked at would be a cleaner final test. Not needed until a model is first tested on real data.
2. **Experiments D and E in the model plan were kept as comparisons only** (an open pretrained model trained further on simulated data, and a method fitted on a real test set's own history). Your decision said "only simulated data" for Jambo's own model, which is experiment A. Say if D and E should go too.
3. **True demand as a training target.** The guide allows the simulator's hidden demand to be the thing a model learns to predict, once the policy is settled. The plan only says hidden data is never a model input. Settle this before any training (ML-5).
4. **There is no second simulator to cross-check against** now that Jambo-Frontier is retired. Real data is the only outside check.
6. **Five questions were put to Ishnoor about his generators** (handoff file, 03:10). The two that matter most for the product: 40% of launched variants open with zero stock, and a shopper whose size the store does not carry is recorded as a browser, so that lost demand is invisible even in the hidden layer.
7. **The biggest problem found so far, half fixed overnight: an item that sells out was never ordered again.** Ishnoor's session fixed the permanent part at 03:46 (see "After Ishnoor's reorder fix" above). What is left is that best sellers are still mostly empty, so the verdict below stands. The original finding: Ishnoor's reorder rule buys from the last 28 days of sales, and an empty shelf sells nothing. After 90 days about 40% of each test store's items are empty with nothing on order, and more than half of all shoppers do not get their first choice (52% and 56%, against 85% and 77% with no buying at all). No real store runs like that, and a model trained on it would learn that stockouts are permanent. He has the numbers and a request to change the rule (handoff file, 03:35). **Until it changes, the generated data is good for testing the pipeline and not for training.** It is worth raising with him first thing.
8. **Read the leak audit** (`ml/docs/leak-audit-2026-12-27.md`, two pages). It decides how the data may be split for training and testing, which is yours and Ishnoor's to agree on. The short version: never use two runs of one seed together, and use large random seeds for anything a model is tested on.
9. **Three habits of the generator would be learned by a model and are not true of real stores** (same audit, all three in Ishnoor's half): the same style number trends the same way in every store, a supplier's trouble cancels every order of a fortnight or none, and opening stock gives away the true size curve.
10. **"In stock all week" is not "no demand was missed"** (see the scores against what was wanted, above). The model plan scores real data on in-stock periods to get around lost sales. In the generated stores three in four missed units are in weeks that look fully stocked, because another size was there. Decide whether in-stock should mean every size.
11. **Scores against true demand need a second bar**, "the best baseline times one number", or a model can look good by forecasting more of everything. **Built at 07:11 as two extra columns in the trial file** (decision 29). Still yours to decide: whether it becomes the rule, and whether the bar should be the stricter one (the best number per method, not the one that fixes the total).
12. **Decide when the generated data is fit for training.** After tonight the second half of a year has about 30% of first choices not met (it was 74% at 03:40). Suggested rule until you say otherwise: never test or train a forecast on the first 90 days of a run (it was 180 days before Ishnoor's opening stock), and ask Ishnoor's session for opening stock that fits the store. **Update, 07:10:** that 30% was seed 42 only. On four seeds, after Ishnoor's 06:51 change, a year has 26% to 38% not met and July to December has 24% to 36%. A fair question for the two of you is what a real shop's number is. If nobody knows, that is worth one phone call to a shop owner before any training. **A note on the 90-day rule (11:56):** nothing in the code enforces it. It holds in practice for the usual run: with 365 days the first of the five test windows starts on day 225. The baseline runner accepts a run as short as 168 days, and then its first window would start on day 28. I did not change the runner, because the number 90 is yours to confirm first; once you do, it is a small change (the runner's `MIN_HISTORY_DAYS`). **Done at 12:33, after Shaurya confirmed it:** the runner now refuses a run or export shorter than 230 days (90 to settle, then five windows of 28), and says why. The history a method reads may still reach back into the first 90 days; only the test windows are kept out of them. **Update, 11:05:** on the newest data a year has 14% to 21% not met and July to December 11% to 16%. If Ishnoor takes the three suggestions waiting for him, a trial puts those at 12% to 20% and 9% to 15% ("Every open suggestion at once", in the datasets section). The question of what a real shop's number is has not changed.
13. **Decide where the scores of a test seed may be written.** The file of scores against demand holds how many units shoppers wanted in the test windows. Anyone tuning a model can use that total. The audit suggests keeping a test seed's scores out of the repository.
14. **Should staff fix the stock record when a shopper finds the shelf empty?** Real staff often do. In the simulator it would cut the largest remaining cause of unmet requests, and it would also leave a trace of a lost shopper in the observed data (a stock correction right after). That trace is real signal a product like Jambo could use, and it is also exactly what the hidden layer is meant to keep apart. Not built. Yours and Ishnoor's to decide. **Update, 07:10:** less urgent now. Ishnoor's count rule of 06:51 cut these failures by 85% to 88% without it, so ghost stock is about 3% of what is left.
15. **What may a supplier make a small shop buy?** Our interim suppliers sell 1, 6 or 12 units of one size. That is the reason the six worst small shops miss more than half (they have no free money; counted properly 30 of 128 stores are in that position, see 17), and also a useful margin for busy shops. You both know how independents really buy shoes and clothes: a case with a run of sizes, a minimum per order, single pairs at a higher price? Whatever is true should replace the interim value.
16. **Is a twelve-fold fortnight believable?** Ishnoor's generator gives an eighth of a store's styles 5 or 12 times their usual demand for two weeks, about one fortnight in three per region. From March on those fortnights hold about a seventh of all requests and a third of all misses. If real shops see spikes like that (a viral shoe, a school list), they belong in the data and a model should be scored knowing they cannot be forecast from a store's own records. If not, they make the data harder than the truth. Yours and Ishnoor's to decide. A switch for them would have to be built in his half.
17. **How much does a small shop carry, and with what money?** In the generated data a shop with 40 shoppers a week carries the same 250 to 270 sizes and colours as one with 350, opens with about $20,000, and must buy 6 or 12 of a size at a time. A quarter of the stores (30 of 128) cannot pay for what they want on nearly any evening of the year. I tried the two values that are ours: smaller packs help the worst shops and hurt the busy ones (recommendation 15), and four times the cash frees 20 of the 30 but is not a believable shop (decision 43). A small shop with a small range was tried last (10:58) and is the cleanest: 3 stores of 128 stay short instead of 30, small shops then miss about as much as large ones, large shops as a group are unchanged, a run has a third to a half fewer items, and 18 single stores of the 128 miss more than before (11 by more than a point, one by 8 points). It is Ishnoor's catalog, so it is a trial and not built. You two know what a small shop's back room looks like: say whether a shop with 40 shoppers a week really carries 50 sizes and colours or 270, and whether a quarter of pilot-sized stores being this short of money is close to real life or far from it.
5. **The January audit's first file reader** is now "the POS the first store uses" instead of Shopify's export, because the Shopify choice came from a retired simulator. Change it back if you prefer.

## What Ishnoor pushed

| When (IST) | His commit | What we did |
| --- | --- | --- |
| 02:50 | `d557f81` | Merged. 389 tests pass together. |
| 03:02 | `72a6c14` | Merged (`git merge`, his files unchanged). He formatted his files to the project's settings and renamed the two variables, so lint and format now pass on both halves. He also added `tests/world/test_s1_checkout.py`, which replays his shopper intents through our S1 checkout: 45 of his tests pass here. |
| 03:46 | `c77ba02`, `3e59a64` | His session read the 03:35 handoff and answered within ten minutes. `c77ba02`: an established item now has a reorder target of at least one unit, so a sold-out item is ordered again (he calls it an uncalibrated assumption). `3e59a64`: his four Markdown notes are formatted. Merged at 03:56 (`da6b000`), his files unchanged. On a clean copy 724 tests pass and lint and format pass on every file, so the format exclusion of decision 14 was removed again (`bab69a7`). |
| 04:48 | `e9d8ea3`, `ac4f18d` | His answer to the 04:40 audit and to the 04:03 request, again within minutes. `e9d8ea3`: a style number no longer shares a trend across stores, a supplier's trouble cancels order lines one by one, and a store's first buy follows the buyer's own guess of the sizes. `ac4f18d`: his reorder rule takes the days an item was in stock. Merged at 05:05 (`e369a88`), his files unchanged, 1,062 tests on a clean copy. One of our tests had to be rewritten first (decision 23). All three audit checks were run again on new data and all three habits are gone (numbers in the audit write-up). |
| 05:48 | `edf583d` | His answer to the 05:42 handoff, in six minutes. Opening stock now follows how busy a store is (6 to 10 weeks of its expected requests), refills are ranked by the corrected pace, and a buyer orders a launch two weeks earlier. Merged at 05:56 (`761deb5`), his files unchanged, 1,113 tests on a clean copy. Dataset round 8 is being made from it. |
| 06:51 | `56ed445` | His answer to the 06:09 handoff (written before the 06:50 one reached him, and it answers that too). A floor under store traffic: each store gets at least 30 to 40 requests in a usual week. And a count is asked for when an item that was selling goes quiet for twice its usual gap. Merged at 06:59 (`6378d09`), his files unchanged, 1,217 tests. Measured on four seeds within fifteen minutes: failures on ghost stock fell by 85% to 88%. Reply sent at 07:12. |
| 07:48 | `b20c9e4` | His answer to the handoffs of 07:12 to 07:40, including the 07:30 correction, which his notes cite. A buyer is now "adaptive": an item with three or more sales in 28 days gets a target that covers 1.3 times the promised wait (or the wait the owner has seen, if we supply it) plus safety units, and an item that sells well is reviewed at least weekly with at most 10% of reviews skipped. The supplier's promise is untouched. Merged at 07:58 (`c80a602`), his files unchanged, 1,238 tests. |
