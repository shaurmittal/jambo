# Can we begin training experiments? Five engines, 47 capabilities

**For Shaurya and Ishnoor.** 1 January 2027, by the independent checker, on the simulator of today (`b55f44eb`, all of `REBUILT` on). **Nothing was trained, fitted or tuned.** The reserved datasets stayed closed, and no file of the simulator was changed. Every figure is explained in [ENGINES.md](ENGINES.md).

## The answer

**Yes, for five capabilities, if you approve.** Eleven more can be tried within limits. Seventeen need no training, because arithmetic does the job. Fourteen have to wait, each for one named thing.

**Corrected on 2 January:** 3.5 and 5.5 stood under C. Their answers can be worked out from rows that the simulator writes already, so they need no change to it (`ml/arithmetic/reasons.py`). The arithmetic of class E is written and tested in [`ml/arithmetic/`](../../../arithmetic/README.md), and the bench for experiment 1 stands beside it.

**Measured again on the joined code,** on 60 fresh shops: no class changes. See [JOINED.md](JOINED.md). And once more on the base of 2 January: [PLANS.md](PLANS.md), and on the same base with the stock mends: [ALL-FOUR.md](ALL-FOUR.md). Four years: [FOUR-YEARS.md](FOUR-YEARS.md). The seasons, winters, streets and prices by their rules alone: [ON-PAPER.md](ON-PAPER.md). What has to hold at the very end, written before it is run: [LAST-GATE.md](LAST-GATE.md). The three rules for stock, and a lead that failed: [THREE-RULES.md](THREE-RULES.md). Which shops close, by size and by their bills: [WHO-CLOSES.md](WHO-CLOSES.md). The rule that lets ranges renew again: [BUYS-AGAIN.md](BUYS-AGAIN.md).

| Class | Meaning | How many |
| :---: | --- | ---: |
| **A** | Ready for experimental training, if you approve | 5 |
| **B** | Ready for limited experiments | 11 |
| **C** | The simulator needs one specific thing first | 12 |
| **D** | Needs evidence from real stores | 2 |
| **E** | Better as arithmetic or optimisation than as a trained model | 17 |

- **Deadstock and purchasing are the most ready.** Four of the five A's are there, and one forecast of demand serves all four.
- **Inventory is ready to predict, and worth little in this world.** Perfect records earn a shop 0.2 points of sales, which cannot be told from nothing.
- **Supplier reliability is mostly chance.** A plain share of late boxes is close to the best that anything could do.
- **Cash is mostly arithmetic.** Two faults of the world get in the way: 18 of 60 shops closed within two years, and the others sell about a seventh less in the second year.

"Ready" means that the question, the inputs, the true answer and a fair comparison exist, and that there is something to find. **It never means that a result would hold in a real shop.** Nothing here was compared with one.

## The matrix

"Score" is how often one plain number, known on the evening itself, ranks a true case above a false one (0.50 a coin, 1.00 perfect, in brackets inside one shop). "Agreement" is rank agreement (0 none, 1 perfect). 60 shops, two years, computed once. This morning's version, with 60 other shops, gave the same classes.

### 1. Inventory discrepancy detection

| Capability | Class | What was found | What holds it back |
| --- | :---: | --- | --- |
| 1.1 Which records are wrong tonight | **A** | 7 of 100 are. Score 0.80 (0.74) | Nothing for an experiment |
| 1.2 Record says some, shelf is empty | **B** | 1.5 of 100. Score 0.74 by few units. A good seller falling silent says nothing (0.52) | Rare. Judge by lists |
| 1.3 Why it was wrong: swap, typing, gone | **B** | 79 of 100 gaps can be tied to a cause | One gap in five has no known cause |
| 1.4 Stolen or broken | **C** | Score 0.54 | No broken pair is ever written down |
| 1.5 Delivery typed in wrong | **E** | Order and bill find 99 of 100 | |
| 1.6 How much vanishes | **E** | Counts rank the shops at 0.87 | |
| 1.7 What to count next | **E** | 20 counts catch 10 of 100 wrong dollars, by chance 1, at best 29 | |
| 1.8 What counting more is worth | **C** | No counts at all: -0.7 points of sales | Counts cost nothing and are never wrong |

### 2. Supplier reliability intelligence

| Capability | Class | What was found | What holds it back |
| --- | :---: | --- | --- |
| 2.1 Will this box be late | **B** | 15 of 100 are. Score 0.64 (0.58), and 0.68 (0.63) with more history than a shop has | Mostly chance |
| 2.2 When will an overdue box come | **E** | A week over: half come within 8 more days | |
| 2.3 Is the brand in trouble now | **B** | Another box overdue: 25 of 100 late, else 12 | Trouble comes in fixed fortnights |
| 2.4 Will something be missing | **B** | 2.9 of 100 lines. Score 0.76 by number of lines, 0.72 (0.65) by brand | Mended on 2 January: the dates tell the three causes apart in 96 of 100 lines. By hand 0.79, inside shops 0.76 |
| 2.5 Will the brand have it at all | **C** | Score 0.48 to 0.62 | What a brand answers is in no export |
| 2.6 Wrong bills | **E** | A plain check misses 25 of 11,860 | |
| 2.7 A score for each brand | **E** | Year to year: late 0.57, missing 0.75 | 18 boxes a brand in two years |
| 2.8 Is a brand getting worse | **C** | Brands never change here | The event does not exist |
| 2.9 Whom to order from | **C** | No shoe has two sellers | The choice does not exist |

### 3. Deadstock prediction

| Capability | Class | What was found | What holds it back |
| --- | :---: | --- | --- |
| 3.1 The list of slow shoes | **E** | Weeks of cover: 0.90 in a shop. 91 of 100 of the best list's dollars | |
| 3.2 Pairs left in 26 weeks | **A** | A plain rule ranks at 0.78 and comes out a quarter too low | Nothing for an experiment. Rates are too high to quote |
| 3.3 New shoe that will not make it | **B** | 0.78 (0.83) | 23 shops have enough new shoes |
| 3.4 Asleep or dead | **A** | 18 of 100 silent shoes wake up. Score 0.79 (0.81) | Needs a year of history |
| 3.5 Why it is dead | **B, read by the third cloud Claude** | On the joined code 49 of 100 faded, 27 were never wanted. A rule by hand gets 47 of 100 right, always saying "faded" 49 | The reason is worked out from the seed, and the shop never sees it |
| 3.6 Broken size runs: finding them | **E** | Counting | |
| 3.7 Broken size runs: what they cost | **C** | The sizes left sell as well or better | The effect does not exist |
| 3.8 How much more sells at a discount | **B** | By a coin toss 2.4 times as much, and 1.50 on the joined code. Before-and-after says 1.1 and 0.83 | Only on runs made with the coin. Average effect, no best depth |
| 3.9 Whether and when to mark down | **C** | Never doing it wins | Freed money earns nothing |
| 3.10 What leftovers still fetch | **D** | One price a shop, for ever | Real offers |

### 4. Purchasing optimisation

| Capability | Class | What was found | What holds it back |
| --- | :---: | --- | --- |
| 4.1 How many will be wanted | **A** | Agreement 0.61 to 0.66 in a shop. Plain rules miss by 0.66 to 0.69 a unit | Nothing for an experiment |
| 4.2 Demand that sales do not show | **B** | Empty sizes: 50,506 wishes, 1,097 sales. Pace before agrees at 0.25 | How many leave without a word is a guess |
| 4.3 Split over sizes | **E** | Own year puts 4 of 100 pairs wrong, everybody's average 26 | |
| 4.4 A shoe nobody has sold yet | **C** | Agreement 0.24 at best | Appeal is a throw tied to nothing visible |
| 4.5 Reading a new shoe after two weeks | **A** | Agreement 0.53 in a shop, 3,819 shoes | Nothing for an experiment |
| 4.6 What to reorder, how much, when | **E** | Six weeks of stock +0.7 points, twelve lose | |
| 4.7 What to buy for a season | **C** | How deep can be asked, which shoes cannot | The owner never chooses |
| 4.8 Filling up to a brand's minimum | **E** | Lines held back 20,612 times | The minimum is in no export |
| 4.9 Closeouts | **E** | 21 of 100 refused sizes were wanted again | Offers are in no export |
| 4.10 Learning to buy from owners | **D** | | Nobody knows how good these owners are |

### 5. Cash-flow intelligence

| Capability | Class | What was found | What holds it back |
| --- | :---: | --- | --- |
| 5.1 Takings in 30 and 60 days | **B** | "As last month" misses by 20% and 26% | Shops shrink in the second year |
| 5.2 Bills that are coming | **E** | Half of a month's payments are in the books already | |
| 5.3 Bank balance in 30 and 60 days | **B** | "As today" misses by 26%. With takings and goods known, 10% | The same |
| 5.4 Running low within 60 days | **E** | Weeks of bills in the bank: 0.91 | |
| 5.5 Which bills go late | **E, read by the third cloud Claude** | Told apart: late for want of *money* 0.92 by weeks in the bank. Late for want of *time* 0.53, a coin | |
| 5.6 Will the shop close | **C** | Score 0.92 on 18 closings | Too many closings to believe |
| 5.7 Whom to pay first | **C** | Two weeks late costs nothing | No choice yet, and paying late is nearly free |
| 5.8 Free for stock | **E** | | |
| 5.9 Borrow or not | **C** | Eight loans in 60 shops | Switched off |
| 5.10 What would happen if | **E** | The simulator run twice | |

## The controlled experiments

**The same 18 shops, one year, one thing changed.** On this morning's version (`6c7b99e0`, seeds 2503, 2609, 2711). Points of a shop's own sales after 26 weeks of selling what is left. In brackets: where the middle shop lands in 90 of 100 draws of shops.

| Changed | Points of sales | Shops that gain / lose over a point | First wishes missed, points |
| --- | --- | ---: | ---: |
| No mistakes in the records | +0.2 (0.0 to +0.6) | 2 / 1 | -0.2 |
| The same, and nothing stolen or broken | **+0.9 (+0.6 to +1.4)** | 9 / 1 | -0.3 |
| Nobody ever counts | **-0.7 (-1.9 to -0.2)** | 1 / 8 | +4.2 |
| Brands always on time | +0.4 (0.0 to +0.8) | 5 / 1 | -1.1 |
| Brands three weeks later | **-2.2 (-3.6 to -0.6)** | 4 / 11 | +7.7 |
| Pays brands 14 days late | 0.0 (-0.4 to +0.4) | 4 / 5 | +0.5 |
| Pays brands 45 days late | -0.7 (-3.2 to +1.2) | 6 / 8 | +5.6 |
| Refills to 3 weeks | -0.2 (-1.7 to +2.1) | 8 / 6 | +5.3 |
| Refills to 6 weeks | **+0.7 (+0.3 to +1.6)** | 8 / 1 | -0.3 |
| Refills to 12 weeks | -1.4 (-4.3 to +0.8) | 5 / 11 | -4.0 |
| Never marks down | **+1.5 (+0.3 to +2.4)** | 10 / 1 | -0.6 |

- **The most that better records or punctual brands can earn is small here.** So judge those two engines by whether they find the fault, and not by profit.
- **Two rewards point the wrong way:** never marking down, and paying late. No model should learn *decisions* from this world there.

**A coin for markdowns.** Each time an owner was about to cut a shoe for the first time, a coin decided. On today's version, 16 shops, 1,595 shoes: cut shoes sold 37 of 100 in 13 weeks, the others 15. That is 2.4 times as much in the middle one of 13 shops (1.1 to 11.4). Before-and-after on the same shoes says 1.1. So a model trained on plain history would conclude that markdowns hardly work.

**Why shops close.** Ten shops over two years (seed 3001, this morning's version), four of which close. If the owner takes no money out: none. With a credit line: two. If no street loses people for good: three. **That points at what owners take out of small shops.** Ten shops are a hint and no proof.

## What is really in the way, and what is not

**In the way of every experiment:**

1. **Your yes.** Nobody trains before that.
2. **An answer table for each target.** Only demand has one (`truth.py`). The scripts beside this page already work the others out.
3. **Splits by whole run.** More than one shop buys from the same brand in 28 of 100 cases, and half of the brand names come back in other runs for *another* brand. So hold out whole runs, and never give a model an id or a name.

**In the way of some:** the list of allowed inputs (`FEATURE_ALLOWLIST`) has four columns: units sold, price paid, corrections and units on record. **That is enough for all five A's.** Brands, discounts and bills need more columns. Adding them is a decision and a test.

**Not in the way**, good to mend later: believable stock levels, sales tax, staff who leave, the worth of a notebook, bills with one total, exact rates of theft or late boxes, and the skill of the simulated owner. They matter for quoting a figure or judging a decision. They do not stop a forecast from being tested.

## What C and D still need: the exact thing, and the smallest step

| Capability | Exactly what is missing | Smallest step that is enough |
| --- | --- | --- |
| 1.4 Stolen or broken | A broken pair that somebody writes down | Book a part of the broken pairs as written off, with the reason. Or drop the question: 1.3 can say "gone" for both |
| 1.8 Worth of counting | A count that takes hours and is sometimes wrong | Those two rules in `stock_counts`. Then one paired run: none, as now, twice as many |
| 2.5 Will the brand have it | Anything a shop hears of a brand's stock | **You decide** whether Jambo is told what brands answer. If yes, export `supplier_answers`. Only a stock list from the brand would make it a forecast |
| 2.8 Brand getting worse | A brand that changes | For some brands one lasting change on a drawn day, and a hidden row that says when |
| 2.9 Whom to order from | A shoe with two sellers | Ask an owner whether they ever have that choice. If not, drop it |
| 3.7 Cost of a broken run | Shoppers who mind | One factor for a shoe with under a third of its sizes, drawn from a range that *includes no effect* |
| 3.9 Whether to mark down | A reason to clear a shelf | An owner's answer first: is it room, money or looks? Room was tried today and did not change it. Then that one rule, and never a rule chosen so that markdowns win |
| 3.10 Worth of leftovers | Real prices | **From outside:** five to ten real offers for leftover shoes, with pairs, cost, tag and month |
| 4.4 Shoe never sold before | Something visible that goes with what sells | Let the brand and the kind of shoe carry a drawn part of its appeal (the range may begin at nothing), and put the kind in the catalogue |
| 4.7 Buying for a season | A choice | 4.4 first. Then a collection that shows more styles than the owner takes (RB-084) |
| 4.10 Learning from owners | A real owner to compare with | **From outside:** one season of one owner's orders, with the stock and sales they had in front of them (RB-075) |
| 5.6 Closing | A believable number of closings | Repeat the trial without `owner_pay` on 40 shops. If it holds, let owners of small shops take less when the bank is low. Set the result beside a published closing rate |
| 5.7 Whom to pay first | A choice, and a price for being late | Connect `pays_first` (built, waiting), and let a brand that waited 90 days end it, as the World lane proposes |
| 5.9 Borrowing | A line that is switched on | `credit_line` on in a trial, after 5.6. Otherwise it only hides the closings |

## The order of experiments I propose

Each has a plain rule to beat, chosen now, and a point at which it is dropped. All on new made-up shops, held out by whole run, scored inside shops, and the first and second year apart. The thresholds are my proposal.

| | Experiment | Serves | The rule to beat | Go on if | Drop if |
| ---: | --- | --- | --- | --- | --- |
| 0 | **No training.** Write the arithmetic of class E as tested functions | All five | | They repeat the figures here | |
| 1 | **One forecast of wishes for a shoe** over 4, 13 and 26 weeks, with a range | 4.1, 4.5, 3.2, 3.4, then 3.3 | Last 28 days (misses 0.69), half recent and half last year (0.66), cover rule for what is left (0.78) | It misses a tenth less on shops it never saw | It wins only in the first year, or only between shops |
| 2 | **Wrong records** | 1.1, 1.2, then 1.3 | The better of two lists by hand on the same shops, 12 to 15 of 100 wrong dollars (`BENCH.md`, 2 January) | 3 more than that (best possible 28 to 30) | Under 1 more |
| 3 | **Discount effect, with the coin** | 3.8 | One average effect for all shoes | It says better than the average which shoes gain | The gain is only taken from the shop's other shoes |
| 4 | **Takings and bank balance** | 5.1, 5.3 | "As last month" (20%), "as today" (26%) | A fifth better | It has only learned the slide |
| 5 | **Deliveries** | 2.1, 2.3, 2.4 | The brand's share, pulled to the shop's average (0.64) | 0.03 better inside shops | Less, **which I expect** |
| 6 | **From forecast to order,** in paired runs | 4.6 | Refills to six weeks | It earns more in most shops and closes none | It wins only when leftovers count at cost |

- **Experiment 1 first.** It serves five capabilities, its inputs are allowed already, and most of its answer key exists.
- **Before 4,** find out why shops shrink and close.
- **Size:** 60 shops over two years took 44 minutes to make here. 200 would take about two and a half hours.

## What I could not check

- **Whether any of this holds in a real shop.** No real data was used.
- **Whether a model beats the plain rules.** The scores show that there is something to find, and not that it can be found. I ranked one number at a time, so signals that only work together were not seen.
- **Today's version in every experiment.** The table of 18 shops and the trial on closings ran on this morning's. The matrix and the coin ran on today's.
- **Luck.** Each world was run once. Scores inside a shop for running low and closing rest on 2 to 7 shops and say little.
- **A conflict that I did not solve:** Ishnoor said that 35 to 65 of 100 records are wrong when a shop counts everything. On a middle day I find 6 of 100 sizes wrong. The two are not the same measure, and they are far apart.

## How to repeat it

From `ml/` of a checkout of `b55f44eb`, with `D` the folder `scripts` beside this page. It writes to `data/`, which git ignores. No row was committed.

```bash
for s in 3301 3407 3511; do PYTHONPATH=src python $D/make_runs.py ready-$s $s 20 730 4; done
```

```bash
export READY_RUNS=ready-3301,ready-3407,ready-3511; for t in stock suppliers dead buying cash years more last shrink; do PYTHONPATH=src python $D/$t.py; done
```

```bash
PYTHONPATH=src python $D/cuts.py run 3103,3209 8 365 4 && PYTHONPATH=src python $D/cuts.py table
```

The paired shops, from a checkout of `6c7b99e0`:

```bash
PYTHONPATH=src python $D/arms.py 2503,2609,2711 6 365 4 && PYTHONPATH=src python $D/arms.py table
```

The trial on closings: `arms.py 3001 10 730 4` with the arms `"as it is"`, `"owner takes nothing out"`, `"with a credit line"` and `"no street loses people for good"`. `cuts.py` ran on `b55f44eb`.
