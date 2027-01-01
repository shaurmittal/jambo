# The five engines, capability by capability

The evidence behind [READINESS.md](READINESS.md), which has the classes, the exact missing pieces and the order of experiments. 1 January 2027.

**Where the figures come from.** 60 made-up shops on the simulator of today (`b55f44eb`, all of `REBUILT` on), seeds 3301, 3407 and 3511, 20 shops each, two years from 5 January 2026. I had measured the same on the version of this morning (`6c7b99e0`, seeds 2203, 2309, 2411). The last section sets the two side by side. Each set was computed once, with seeds nobody had used. Every rate in that world is somebody's assumption, so a score says what can be learned *in this world*.

**How to read a score.** Take one case that came true and one that did not. The score is how often a single number, known on the evening of the decision, ranks the true one higher. 0.50 is a coin, 1.00 is always right. The figure in brackets is the same inside one shop, for the middle shop: it leaves out what only tells shops apart. **Nothing was fitted.** "Agreement" is rank agreement: 0 none, 1 perfect.

**Words for the machinery:** *in place* (runs in `REBUILT`, and its rows were there), *experimental* (runs, and its numbers are guesses), *incomplete* (a part is missing), *absent*.

**Needed first, for all of them alike:** your approval, an answer table, and splits by whole run. They are in READINESS.md and not repeated below.

---

## 1. Inventory discrepancy detection

**What makes a record wrong.** Middle shop of those that have it, over two years: 234 pairs stolen or broken (48 shops of 60), 174 pairs in the wrong box (49), 71 sales rung up as another size (43), 57 deliveries typed wrong (46). On a middle day 6 of 100 sizes are wrong, and by shop from none to 40.

### 1.1 Which records are wrong tonight
- **Predict:** for each size on an evening, the chance that the record is not what is in the building.
- **Inputs:** units on record, sales, deliveries, earlier counts and what they found.
- **Target:** `snapshots.recorded_units` against the hidden `balances.physical_units`, plus boxes not unpacked. There every day.
- **Machinery:** in place, rates experimental.
- **Information:** yes. Units on record 0.80 (0.74), movements since the last count 0.79 (0.76), days since the count 0.65 (0.61).
- **Frequency:** 7 of 100 cases, some 30,900 of 436,146, in all but one shop.
- **Shortcut:** how often a shop's earlier counts found something scores 0.74 over all shops and 0.58 inside one. That tells careless shops from careful ones. Score inside shops.
- **Before an experiment:** nothing. **Later:** in a real shop the answer is known only for sizes that were counted.

### 1.2 The record says some, the shelf is empty
- **Predict:** recorded above 0 and really 0. Inputs and target as in 1.1.
- **Information:** few units on record 0.74 (0.75), days since a count 0.69 (0.63). **The classic sign, a good seller that falls silent, says nothing: 0.52, and 0.47 among the sizes that sell every other week.** 83 of 100 sizes are not asked for in four weeks, so silence is normal.
- **Frequency:** 1.5 of 100 sizes that show stock, about 4,200 cases, 50 shops with enough to score.
- **Before:** nothing. **Limit:** rare, so judge it by lists. Few units on record is partly arithmetic: one missing pair empties a shelf of one.

### 1.3 Why a record was wrong
- **Diagnose:** after a count has found a gap: swapped box or wrong ring, delivery typed wrong, or a pair that is gone.
- **Inputs:** direction and size of the gap, an opposite gap in the same style, the last deliveries against their orders.
- **Target:** the hidden `wrong_boxes`, `wrong_rings`, `receipt_errors` and `losses` since the count before.
- **Information:** yes. Losses go down in 99.7 of 100 cases, the other causes go both ways. 63 of 100 wrong records have an opposite one in the same style.
- **Frequency:** 47,796 counts that moved a record. 79 of 100 can be tied to a cause.
- **Limit:** the others (10,088) have no cause since the last count: wrong before the first day, or a sale entered late. Call them "unknown". About 1 in 12 has several causes.

### 1.4 Stolen or broken
- **Information: next to none.** The size of the gap scores 0.54, and a shop has no other trace.
- **Machinery:** incomplete. A broken pair is never written off in the shop's records.

### 1.5 A delivery typed in wrong
- **A comparison, no prediction.** Typed units against the order and the bill. Where both disagree, 4,784 of 5,707 lines are wrong (84 of 100). That finds 4,784 of 4,837 mistakes (99 of 100).
- **Shortcut:** every size has its own line on a bill that comes with the box. Many real bills may not. With the order alone the check still finds 99 of 100, and only 24 of 100 flags are right.

### 1.6 How much vanishes in a shop
- **Adding up.** What counts took off less what they added, for each pair held, ranks the shops by true loss at 0.87. First year against second: 0.72.

### 1.7 What to count next
- **Objective:** dollars put right for each count. **Ranking, no training.** Of the dollars that are wrong, 20 counts an evening chosen by movements or by units times cost catch 10 of 100. At random 1, and the best possible list 29. That gap is what 1.1 could win.

### 1.8 What counting more is worth
- **Optimise:** hours of counting against what wrong records cost.
- **Machinery:** incomplete. A count is always right and costs no hours (RB-031).
- **What it is worth here** (the experiment in READINESS.md): records without any mistake give +0.2 points of sales, which cannot be told from nothing. No counts at all: -0.7. **So in this world a perfect detector earns very little.** Part of the reason is built in: who finds the shelf empty mostly puts the record right the same day.

---

## 2. Supplier reliability intelligence

**What is there:** 716 pairs of a shop and a brand, 32,663 boxes, 253,478 order lines. A middle shop has **18 boxes of a brand in two years**, and a third of the pairs have under ten.

### 2.1 Will this box be late
- **Predict:** on the evening of the order, the chance that it comes more than two days after the promised day. (Most brands promise weekends and bring nothing then. Counted from one day, 28 of 100 are "late".)
- **Inputs:** the brand's earlier boxes in this shop, promised day, size of the order. **Target:** hidden `delivery_plans.arrives_day`.
- **Machinery:** in place: kinds of brand, and bad fortnights that hit all boxes of a brand.
- **Information:** little. The brand's own past: 0.64 (0.58). Knowing its share from ten or more other boxes, later ones too: 0.68 (0.63). **The rest is chance, and a plain share is already close to all there is.**
- **Frequency:** 15 of 100 late, 5 over two weeks.
- **Shortcut:** the day a box is *booked* is not the day it *came*. Of boxes booked late, 31 of 100 came in time and waited in the back room. Who learns from booking days blames the brand for the shop's delay.

### 2.2 When an overdue box will come
- **A table of waiting times.** Due and not there: half come within 3 more days. After one, two or four weeks: 8 to 9 more days, and 9 in 10 within 27. How late a brand was before says little (agreement 0.19).

### 2.3 Is a brand in trouble right now
- **Diagnose:** a bad spell, from the brand's other overdue boxes. **Information:** with another one overdue 25 of 100 come late, without it 12. Score 0.60 (0.56).
- **Shortcut:** bad spells run on blocks of 14 days that start on the same days for all brands. A model that is given the date could find the grid. Leave the date out.

### 2.4 Will something be missing
- **Frequency:** 2.9 of 100 lines, in 15 of 100 boxes. Apart from that, 6.5 lines are refused at once and 4.8 called off by the owner. **Three different things in one column** (`cancelled_units`), so the answer table has to keep them apart. **It does now** (2 January): `why_missing` in `ml/arithmetic/answers.py` has the truth, and a rule on the dates alone gets 96 of 100 lines right.
- **Information:** number of lines 0.76, which is arithmetic (more lines, more chances). The brand's share 0.72 (0.65).

### 2.5 Will the brand have it at all
- **Frequency:** 16,472 lines refused, in all 60 shops, 36 of 100 for good.
- **Information: hardly any.** Refused before, the same size: 0.48. The brand's share: 0.62 (0.57). What a brand has goes by hidden runs that no shop hears of.
- **Machinery:** incomplete. The brand's answers (`supplier_answers`) are left out of every export, because nobody has decided whether Jambo is told.

### 2.6 Wrong bills
- **A comparison.** Bill against order price times units typed in: flags 16,410 of 215,533 bills and misses 25 of 11,860 wrong ones. The other 4,575 flags are the shop's own typing. Too high by about 285,000 dollars together (US and Canadian added as they stand), and 5,817 of 8,853 were credited.

### 2.7 A score for each brand
- **Counting, pulled to the average when there are few boxes.** First year against second in the same shop: late 0.57, anything missing 0.75 (brands with eight boxes or more in each year).

### 2.8 Is a brand getting worse
- **Absent.** A brand's habits are drawn once for the whole run, and the share of late boxes moves by 0.6 of 100 from year to year. A detector trained here would learn that brands never change.

### 2.9 Whom to order from
- **Absent.** No shoe is sold to one shop by two brands. There is no choice to learn.

---

## 3. Deadstock prediction

**What is there:** 46,626 cases of a shoe (a style in a colour) in stock at a cut-off day, 55 shops. **58 of 100 pairs are not asked for in the next 26 weeks**, by shop from 10 to 82. By my count these shops hold 32 weeks of stock in the middle (48 this morning). Ishnoor's answer was 13 to 20. So dead stock is still too common. That does not stop an experiment, but no rate or dollar figure from it may be quoted.

### 3.1 The list of slow shoes
- **Arithmetic.** Stock divided by the best of (last 13 weeks, same season last year): 0.86, and **0.90 in a shop** with a year behind it. A list of 20 by that rule holds 91 of 100 of the dollars of the best possible list. A random one holds 27.

### 3.2 How many pairs will be left in 26 weeks
- **Predict:** pairs of a shoe that nobody asks for by then. **Inputs:** stock and sales by size. **Target:** first wishes from the answer key, so that neither the owner's markdowns nor an empty size bend it. Show real sales beside it.
- **Machinery:** in place. How fast a shoe ages is a guess (RB-006).
- **Information:** yes. The rule above ranks at 0.78 in a shop, stock alone at 0.63. **But the rule is a quarter too low:** 10.4 million dollars against 14.0 in truth, because it takes last year for this one and old shoes fade. That gap is what a model could win.
- **Frequency:** ample. **Before:** nothing. **Later:** believable stock levels.

### 3.3 A new shoe that will not make it
- **Predict:** the same for shoes on sale for under 13 weeks. **Information:** 0.78 to 0.79 (0.83) by stock against first sales. **Frequency:** 1,970 cases, 23 shops with enough. **Limit:** few shops.

### 3.4 Asleep or dead
- **Predict:** nothing sold for 13 weeks: will half its pairs still be asked for in the next 26? **Information:** last year's sales 0.73 (0.77), with a whole year behind it 0.79 (0.81). **Frequency:** 15,269 cases, 18 of 100 wake up. Nearly half are asked for at least once.
- **Shortcut:** two pairs reach "half" sooner than twenty, so small stock alone scores 0.76 (0.80). Use pairs asked for as the target, or judge within equal stock.

### 3.5 Why a shoe is dead
- **Diagnose:** of a shoe with over half its pairs left after 26 weeks: never wanted, faded, out of season, or too many bought. **Target:** `why_left` in `ml/arithmetic/answers.py`, from everybody's first wishes. (Corrected on 2 January: I had said that there was no answer key.)
- **Frequency:** 13,300 dead shoes in 47 shops: 27 of 100 were never wanted, 27 faded, 7 are out of season, 5 were too many, and **34 had too few wishes to say.** (Corrected on 2 January, after the third cloud Claude read it: I had called half of them faded. A slow shoe that is wanted as ever reaches half of last year by luck alone in up to 46 of 100 cases.)
- **Information:** some. Where the answer is clear, a rule by hand on the shop's own sales is right in 66 of 100, and always saying the commonest reason in 41. It takes most faded shoes for "too many", because it cannot see a fade coming.
- **Better since:** `why_dead` in `ml/arithmetic/rate.py` goes by the rate behind the wishes and says what a fade came from: nearly always the shoe itself. Figures in [JOINED.md](JOINED.md).

### 3.6 Broken size runs: finding them
- **Counting** the sizes that are left.

### 3.7 Broken size runs: what they cost
- **Absent.** Each size that is left sells as well or better: 2.5 pairs before and 4.4 after where under a third of the run is left. Ishnoor marks such shoes down on purpose. Nothing here would teach that.

### 3.8 How much more sells at a discount
- **Predict:** extra pairs at 20 or 40 percent off. **Inputs:** there (61,934 price cuts, one to 46 depths a shop).
- **The trap:** owners cut what has stopped selling. So before-and-after says a cut does next to nothing (1.1 times), and a coin toss says 2.4 times for the same shoes.
- **Machinery:** in place, strengths are guesses. With a coin for each proposed first cut the question can be asked today (READINESS.md).
- **Limit:** 95 of 100 tested cuts were 20 to 29%, so the average effect can be learned and the best depth cannot. And about six of ten extra pairs are taken from the shop's other shoes (World lane's count).
- **On the joined code** (`c8930fef`, 20 shops, 400 days, seed 5011, the coin as a setting): 1.43 times as much (1.06 to 1.88). By eye 0.82, so an owner would think that the cut hurt. 840 shoes were cut and 872 kept their price. By chance the cut ones had sold less before (44 against 53 of 100 pairs), so this one run is rough.

### 3.9 Whether and when to mark down
- **The world's answer is not one to learn:** never marking down still wins. +1.5 points in my 18 shops of this morning, +0.8 in 24 shops of the checks lane on today's version. A wall with an end did not change it (`WALL-ROOM.md`). Money that is freed earns nothing.

### 3.10 What leftovers still fetch
- **No evidence.** One price for each shop for ever, one way out (17,895 rows, 51 shops). Only real offers can settle it.

---

## 4. Purchasing optimisation

**What is there:** 1,325,591 first wishes. 60 of 100 were met, 12 took something else, 29 left with nothing. Order lines: refills 194,162, first buys of new shoes 35,895, for a season 23,421 (182 days ahead).

### 4.1 How many will be wanted
- **Predict:** wishes for a shoe in the next 4 and 13 weeks. **Inputs:** sales, stock, day. **Target:** first wishes (`truth.py`), met or not.
- **Machinery:** in place, with the one answer table and comparison harness that exist already.
- **Information:** yes. Recent sales agree at 0.61 to 0.66 in a shop, last year's at 0.40 to 0.52. Plain rules miss by 0.69 units for each unit wanted over 4 weeks and 0.66 over 13 (guessing nothing misses by 1.00).
- **Hard part:** 59 of 100 shoes are not wanted at all in a given four weeks. **Shortcut:** the second year is weaker than the first. Score them apart.

### 4.2 Demand that sales do not show
- **Predict:** wishes for a size while it was gone. In four weeks, sizes that were empty all but always had 50,506 wishes and 1,097 sales.
- **Information:** weak for one size: its pace before it went agrees at 0.25 with what was asked. And that pace says 94,000 wishes where there were 47,000. Two likely reasons, not taken apart: luck, and a season that was ending.
- **Limit:** a notebook of what was asked is in 18 of 60 shops and has 8 of 100 such wishes. How many leave without a word is a guess.

### 4.3 How to split an order over sizes
- **Counting.** A shop's own sales of one year put 4 of 100 pairs at a wrong size for the next year. The average of all shops puts 26 there.

### 4.4 A shoe nobody has sold yet
- **Information: almost none, by construction.** Agreement with the wishes of 13 weeks: price -0.11, the brand's pace 0.02, the colour's -0.02, what the owner bought 0.20, number of sizes 0.24 (3,819 shoes, 38 shops). A shoe's appeal is a throw of its own, tied to nothing that a shop can see. The catalogue has no kind of shoe either.

### 4.5 Reading a new shoe after two weeks
- **Predict:** wishes in weeks 3 to 13 from the first two. **Information:** yes, 0.53 in a shop. **Frequency:** 3,819 shoes, 38 shops, 19 of 100 with no wish at all. **Before:** nothing.

### 4.6 What to reorder, how much, when
- **Optimisation** on 4.1 and 2.2, with pack sizes and money. In the experiment six weeks of stock earn a little (+0.7), three weeks nothing for sure, twelve weeks lose in 11 shops of 18.
- **Incentive to watch:** it turns on how leftovers are valued. Judge at 26 weeks.

### 4.7 What to buy for a season
- **Incomplete.** How deep can be asked. **Which shoes cannot:** the owner never chooses a style (RB-084), and nobody asks for a shoe that the shop does not carry (NF-05). With 4.4 there is also nothing to choose *by*. Ordering early earns nothing yet (RB-047).

### 4.8 Filling an order to the brand's minimum
- **Optimisation.** Lines were held back 20,612 times because the order was too small, in 57 shops. **Missing on paper:** the minimum is in no table that an export has. An owner would simply tell us.

### 4.9 Closeout offers
- **Arithmetic on top of 4.1.** 2,078 offers in 56 shops, 18 to 60% off, open for about 9 days. Of the sizes that were refused another pair was wanted within 26 weeks in 21 of 100, of the 421 that were taken in 69.
- **Missing on paper:** `supplier_offers` is left out of every export until the founders decide.

### 4.10 Learning to buy from what owners did
- **Not from these owners.** How well the simulated owner buys was never set against a person (RB-075). Who copies them learns our assumptions.

---

## 5. Cash-flow intelligence

**The books add up.** On all 38,906 shop-days the lines explain the change of the bank balance to the cent.

**Two things touch every cash question:**

1. **18 of 60 shops closed within two years,** 5 in the first and 13 in the second. This morning's version: 28 of 60. I have no measured closing rate to set beside it, but nearly a third in two years is a lot for shops of which most existed before. The shops that close are small (takings of 70,000 dollars in the first half-year against 256,000), and rent, wages and the like take 46 of 100 dollars there against 33.
2. **The shops that survive shrink.** In the second year as many people set out for them (0.99 and 0.95 of the same half-year before), and takings are 0.87 and 0.84, lower in 31 of 42 shops. People ask for less (0.82), and orders fall first (0.62). Nobody has explained it.

### 5.1 What the shop will take in
- **Predict:** takings of the next 30 and 60 days. **Information:** yes. "As the last 30 days" misses by 20%, over 60 days by 26%. "As last year" by 35 and 33%.
- **Limit:** the slide. A model will learn that second years are worse.

### 5.2 Which bills are coming
- **A list.** Every bill has its due day. Of what goes out in the next 30 days, 51 of 100 dollars are in the books already, for 60 days 36. Rent and wages come on known days, and open orders have a promised day and terms.

### 5.3 The balance in 30 and 60 days
- **Predict:** the bank balance. "As today" misses by 26% of a month's takings, and adding up the known parts by 29%. With the true takings and payments for goods known it falls to 10%. **So there is something to win, and it lies in those two together:** knowing one of them alone hardly helps.

### 5.4 Running low
- **Predict:** the bank falls under one week of takings within 60 days. **Information:** weeks of bills in the bank 0.96, for shops not there yet 0.91. **A division does nearly all of it.** 24 of 100 cases, 29 shops.

### 5.5 Which bills will go late
- **Two different things in one.** Of bills to brands that went 1 to 7 days late, the money was there in 88 of 100: the owner had not got round to it. Over 30 days late it was there in 17 of 100. **The answer key has both** (corrected on 2 January): the hidden evenings of the owner say when bills were left for want of time. Of 27,178 late bills 21,365 had no time, 5,462 no money, and 351 something else, mostly a dispute.
- **Information:** both together 0.65 by weeks in the bank. **For want of money alone 0.92,** for want of time 0.53. So the first is a division and the second a coin.
- **For the owner:** of the bills that are overdue on an evening over half could be paid that evening (353 of 634). That list needs no model.

### 5.6 Will the shop close
- **Information:** weeks of bills in the bank 0.92. **Frequency:** only 18 closings, and too common to believe (above).

### 5.7 Whom to pay first
- **Absent in what runs today.** Bills are paid oldest first. The World lane has built a choice (`pays_first`), and it is not connected.
- **Incentive:** paying every brand two weeks late costs nothing here (0.0 points). Six weeks late costs something in some shops (-0.7, and the range takes in zero). Advice from this world would be "pay late".

### 5.8 How much is free for stock
- **Arithmetic** on 5.1 to 5.3, with a reserve that the owner picks.

### 5.9 Borrow or not
- **Experimental and off.** `credit_line` is not in `REBUILT`. Eight loans in 60 shops.

### 5.10 What would happen if
- **The simulator itself:** the same shop twice, with one thing changed. Worth as much as the world it runs in.

---

## The same questions on two versions, 60 different shops each

| | This morning (`6c7b99e0`) | Now (`b55f44eb`) |
| --- | ---: | ---: |
| 1.1 Record wrong, by movements since the count | 0.79 (0.73) | 0.79 (0.76) |
| 1.2 Empty shelf, by silence | 0.52 | 0.52 |
| 1.4 Stolen or broken, by size of the gap | 0.50 | 0.54 |
| 1.5 Typing mistakes found by two papers, of 100 | 99 | 99 |
| 1.7 Wrong dollars caught by 20 counts, by value, of 100 | 15 | 10 |
| 2.1 Late box, by the brand's past | 0.63 (0.54) | 0.64 (0.58) |
| 2.1 The same, knowing ten other boxes | 0.69 (0.61) | 0.68 (0.63) |
| 2.5 Refused, by refused before | 0.49 | 0.48 |
| Weeks of stock, middle shop | 48 | 32 |
| Pairs not asked for in 26 weeks, of 100 | 65 | 58 |
| 3.1 Slow shoe, by cover with last year, a year behind it | 0.89 (0.90) | 0.88 (0.90) |
| 3.2 Pairs left, agreement with the rule | 0.81 | 0.78 |
| 3.4 Asleep or dead, a year behind it | 0.75 (0.78) | 0.79 (0.81) |
| 3.8 A cut sells this many times as much, by the coin | 1.7 (6 shops) | 2.4 (13 shops) |
| 4.1 Plain rules, miss a unit over 4 and 13 weeks | 0.74, 0.64 | 0.69, 0.66 |
| 4.3 Pairs at a wrong size by the shop's own year, of 100 | 5 | 4 |
| 4.4 New shoe, best single sign | 0.15 | 0.24 |
| 4.5 New shoe after two weeks | 0.57 | 0.53 |
| 5.3 Bank in 30 days "as today", miss | 27% | 26% |
| 5.4 Running low, not there yet | 0.95 | 0.91 |
| Shops closed in two years, of 60 | 28 | 18 |
| Takings in the second year against the first, by half-year | 0.82, 0.83 | 0.87, 0.84 |

No class changed between the two. The shops differ as well as the version, so a small difference is not the work of today's changes.
