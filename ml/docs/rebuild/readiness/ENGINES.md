# The five engines, capability by capability

The evidence behind [READINESS.md](READINESS.md), which has the classes, the exact missing pieces and the order of experiments. 1 January 2027.

**How to read a score.** Take one case that came true and one that did not. The score is how often a single number, known on the evening of the decision, ranks the true one higher. 0.50 is a coin, 1.00 is always right. "In a shop" is the same inside one shop, for the middle shop: it leaves out what only tells shops apart. **Nothing was fitted:** each signal is ranked as it is.

**Where the figures come from.** Unless another source is named: 60 made-up shops (seeds 2203, 2309 and 2411, 20 each, never used before), two years from 5 January 2026, every setting of `REBUILT` at `6c7b99e0`, computed once. Every rate inside that world is somebody's assumption. A score says what can be learned *in this world*, and nothing about a real shop.

**Words for the machinery:** *in place* (runs in `REBUILT` and was seen working in these runs), *experimental* (runs, but its numbers are guesses nobody checked), *incomplete* (a part is missing), *absent*.

---

## 1. Inventory discrepancy detection

**What makes a record wrong here.** All causes occur, and shops differ. Middle shop of those that have them, over two years: 180 pairs stolen or broken (50 shops of 60), 92 pairs put back in the wrong box (50), 39 sales rung up as another size (48), 32 deliveries typed wrong (51). On a middle day 6 of 100 sizes are wrong, and by shop from 0.5 to 57.

### 1.1 Which records are wrong tonight

- **Predict:** for each size on an evening, the chance that the record differs from what is in the building.
- **Inputs a shop has:** units on record, sales, deliveries, earlier counts and what they found.
- **Target:** `snapshots.recorded_units` against the hidden `balances.physical_units`, with boxes still in the back added. Both there every day.
- **Machinery:** in place. Rates experimental.
- **Information:** yes. Units on record 0.81 (0.75 in a shop), movements since the last count 0.79 (0.73), days since the last count 0.68 (0.63).
- **How often:** 31,940 of 357,560 cases (9 of 100), all 60 shops.
- **Shortcuts:** part of the pooled score only tells careless shops from careful ones (share of earlier counts that found something: 0.77 pooled, 0.57 in a shop). Score inside shops.
- **Real-world catch, no blocker:** here every size has an answer. A real shop only learns it for the sizes it counts.

### 1.2 The record says some, the shelf is empty

- **Predict:** recorded above 0 and really 0. **Target:** as in 1.1.
- **Information:** some, and not where the textbooks look. Few units on record 0.76, days since a count 0.72 (0.65 in a shop). **The classic sign, a good seller that falls silent, says almost nothing: 0.52 (0.55 in a shop).** 83 of 100 sizes are not asked for once in four weeks, so silence is normal. Among sizes that sell every other week it is still only 0.56.
- **How often:** 1.6 of 100 sizes that show stock, 3,800 cases, 51 shops with enough to score.
- **Limits:** rare. Needs shops with fast sizes to be worth much.

### 1.3 Why a record was wrong

- **Predict:** once a count has found a gap: swapped box or wrong ring, delivery typed wrong, or a pair that is gone.
- **Inputs:** direction and size of the gap, an opposite gap in the same style, whether the delivery since then disagreed with its order.
- **Target:** hidden `wrong_boxes`, `wrong_rings`, `receipt_errors`, `losses`, tied to the count that found them.
- **Information:** yes. Losses are downward in 99.5 of 100 cases, and the others go both ways. 60 of 100 wrong records have an opposite one beside them in the same style.
- **How often:** 41,516 counts that moved a record. About 78 of 100 can be tied to a cause. The rest (9,250) have none since the last count: wrong before the first day, or entered late. Leave them out or call them "unknown".
- **Limits:** several causes together in 1 of 10.

### 1.4 Stolen or broken

- **Information: none.** The size of the gap scores 0.50, and a shop has no other trace. In the world a broken pair is thrown away without a note, always.
- **Machinery:** incomplete: no written-off pair exists in the shop's records.

### 1.5 A delivery typed in wrong

- **A comparison, no prediction.** Typed units against the order and against the bill: where both disagree, 4,828 of 5,316 lines are wrong (91 of 100). That finds 4,828 of 4,899 mistakes (99 of 100). The true number stands on the order or the bill in 99.5 of 100.
- **Shortcut to know about:** here every size has its own line on a bill that comes the same morning. A small shop often has one total. With the order alone the check still finds 99 of 100, but only 35 of 100 flags are right.

### 1.6 How much vanishes in a shop

- **Adding up.** What the counts took off, less what they added, for each pair held, ranks the shops by true loss at 0.80. First year against second: 0.63.
- **Limits:** the range drawn (1 to 15% of the stock a year) is a guess.

### 1.7 What to count next

- **Objective:** dollars put right for each count. **Ranking, no training.** Twenty counts an evening, chosen by units on record times cost, catch 15 of 100 wrong dollars. Chosen at random 1.3. The best possible list 28. The gap between 15 and 28 is what 1.1 could add.
- **What counting is worth** cannot be read today: see the experiment in READINESS.md.

---

## 2. Supplier reliability intelligence

**What is there:** 713 pairs of a shop and a brand, 24,000 boxes, 156,739 order lines. A middle shop buys from 6 or 7 brands, and has **12 boxes of each in two years**. 43 of 100 pairs have under ten.

### 2.1 Will this box be late

- **Predict:** on the evening of the order, the chance that most of it comes more than two days after the promised day. (Most brands bring nothing at a weekend and promise it all the same. Counted from one day, 29 of 100 are "late".)
- **Inputs:** the brand's earlier boxes in this shop, promised day, size of the order. **Target:** hidden `delivery_plans.arrives_day`.
- **Machinery:** in place (kinds of brand, bad fortnights that hit all a brand's boxes). Rates lean on one founder's answer.
- **Information:** little. The brand's own past in the shop: 0.63 (**0.54 in a shop**). Knowing the brand's share from ten or more other boxes, later ones too: 0.69 (0.61 in a shop). So **most of it is chance, and a plain share of late boxes is already close to all there is.**
- **How often:** 16 of 100 late, 5 of 100 over two weeks.
- **Shortcut:** the *booking* day is not the *arrival* day. Of boxes booked in late, 32 of 100 came in time and waited in the back. Who learns from booking days blames the brand for the shop's own back room.

### 2.2 When an overdue box will come

- **A table of waiting times.** Overdue and not there: half come within 3 more days. After a week 8 more, after two weeks 10 more, and 9 in 10 within a month. How late a brand was before hardly says how late it will be now (agreement 0.09). One table for all brands does it.

### 2.3 Is a brand in trouble right now

- **Diagnose:** a bad spell, from other boxes of the brand that are overdue.
- **Information:** some. With another box of the brand overdue, 25 of 100 come late, without it 13. Score 0.60 (0.56 in a shop), close to what the brand's whole history gives.
- **Machinery:** in place. Bad spells run on fixed blocks of 14 days that are the same for all brands. A model with the date could find the grid, and no real brand has one.

### 2.4 Will something be missing

- **How often:** 3.2 of 100 lines, in 13.5 of 100 boxes. Apart from that, 6.7 lines are refused at once and 2.6 called off by the owner. **Three different things in one column** (`cancelled_units`): keep them apart.
- **Information:** mostly arithmetic. More lines, more chances: 0.78. The brand's share 0.71 (0.57 in a shop).

### 2.5 Will the brand have it at all

- **How often:** 10,577 lines refused, all 60 shops. 42 of 100 for good.
- **Information: none worth the name.** Refused before, the same size: 0.49. The brand's share: 0.59 (0.55 in a shop). What a brand has goes by hidden runs that no shop hears of.
- **Machinery:** incomplete. What a brand answers is in `supplier_answers`, and that table is left out of every export. Nobody has decided whether Jambo is told.

### 2.6 Wrong bills

- **A comparison.** Bill against order price times units typed in flags 12,282 of 134,556 bills and misses 25 wrong ones. 7,646 of the flagged are the brand's mistake. The others are the shop's own typing. Too high by 221,000 dollars together (US and Canadian added as they stand), in all 60 shops. 3,480 of 5,717 too high bills were credited.

### 2.7 How good is a brand: a score for the owner

- **Counting, with a pull to the average when there are few boxes.** First year against second in one shop: late 0.42, anything missing 0.69.
- With 12 boxes a brand the honest answer is often "too few to say".

### 2.8 Is a brand getting worse

- **Absent.** A brand's habits are drawn once for the whole run: the average moves by 2 boxes of 100 from year to year, which is chance. There is nothing to detect, and a detector trained here would learn that brands never change.

### 2.9 Whom to order from

- **Absent.** No shoe is sold to a shop by two brands. There is no choice to learn.

---

## 3. Deadstock prediction

**What is there:** 36,118 shoes (a style in a colour) in stock at five cut-off days, 52 shops. **65 of 100 pairs on the shelf are not asked for in the next 26 weeks**, by shop from 36 to 87. These shops hold 48 weeks of stock in the middle. Ishnoor's answer was 13 to 20 weeks, and 9 of 100 shops here are in that range. So dead stock is *too common* here. That does not stop an experiment, but no rate or dollar figure from it may be quoted.

### 3.1 Which shoes are slow: the list

- **Arithmetic.** Stock divided by the best of (last 13 weeks, same season last year): 0.86, and **0.90 in a shop** with a year of history. A list of 20 by that rule holds 93 of 100 of the dollars of the best possible list. A random list holds 32.

### 3.2 How many pairs will be left in 26 weeks

- **Predict:** pairs of a shoe nobody asks for by then. **Target:** first wishes from the answer key, so neither the owner's markdowns nor an empty size can bend it. Use real sales beside it.
- **Information:** yes. The rule above ranks at 0.81 in a shop, and stock alone at 0.71. **But the rule is too low:** 13.3 million dollars against 18.5 in truth. It takes last year for this one, and old shoes fade. That gap is what a model could win.
- **Frequency:** ample (two shoes in three). **Machinery:** in place, ageing rates are guesses (RB-006).

### 3.3 A new shoe that will not make it

- **Predict:** the same for shoes on sale for less than 13 weeks. **Information:** yes, 0.78 to 0.82 by stock against the first sales.
- **How often:** 1,834 cases, 26 shops with enough. Half are slow.

### 3.4 Asleep or dead

- **Predict:** nothing sold for 13 weeks: will half its pairs still be asked for in the next 26? **Information:** yes, 0.75 (0.78 in a shop) by last year's sales. 15 of 100 wake up, 11,416 cases.
- **Why it matters:** who clears everything silent throws away one shoe in seven before its season.

### 3.5 Why a shoe is dead

- **Incomplete.** The world has the causes (too many bought, season over, last year's model, next version out, too dear), but no row says which one it was. Some stand only in a run's private settings. There is no answer key to learn from.

### 3.6 Broken size runs

- **Counting** the sizes that are left needs no model.
- **That a broken run sells worse is absent.** Each size left sells as well or better in a broken run (3.3 to 4.3 pairs a size against 2.7 to 2.9 before). Ishnoor marks such shoes down on purpose. Nothing here would teach that.

### 3.7 What a markdown does to sales

- **Predict:** how many more pairs sell at 20 or 40 percent off. **Inputs:** there (60,000 cuts, 1 to 45 depths a shop). Depth hardly follows what the shop saw (0.04), which is good luck for learning.
- **The trap:** owners cut what has stopped selling. In the coin experiment before-and-after says a cut does next to nothing (1.06 times), and the truth for the same shoes is 1.74 times.
- **Machinery:** in place, strengths are guesses. What was missing is chance in who gets a cut. See the experiment.

### 3.8 Whether, when and how deep to mark down

- **The world's answer is not one to learn.** Never marking down still wins (experiment in READINESS.md, and the World lane's page `WHY-MARKDOWNS-LOSE.md`). Six of ten extra pairs come from the same shop's other shoes, a full shelf costs no room, and idle money earns nothing.

### 3.9 What leftover stock still fetches

- **Absent as a question.** One price for each shop for ever (5 to 50% of cost), one way out. Ishnoor: 10 to 30% *of the tag*, and also packing away or a tent sale. Only real offers can settle it.

---

## 4. Purchasing optimisation

**What is there:** 1,012,116 first wishes. 64 of 100 were met, 12 took something else and 24 left with nothing. 156,739 order lines in three kinds: refills (114,384), for a season (17,423, ordered 190 days ahead), first buys of new shoes (24,932).

### 4.1 How many will be wanted

- **Predict:** wishes for a shoe in the next 4 and 13 weeks. **Target:** first wishes (`truth.py`), met or not.
- **Information:** yes. Recent sales agree at 0.55 to 0.61 in a shop, last year's at 0.34 to 0.46. Plain rules miss by 0.74 units for each unit wanted over 4 weeks and 0.64 over 13 (guessing nothing misses by 1.00).
- **Hard part:** 60 of 100 shoes are not wanted at all in a given four weeks.
- **Shortcut:** `style_id` is never a feature across shops. Takings fall in the second year (see 5).

### 4.2 Demand that sales do not show

- **Predict:** wishes for a size while it was gone. **Target:** hidden. In the 28 days measured, sizes that were empty throughout had 37,406 wishes and 710 sales.
- **Information:** weak for one size: its pace before it went agrees at 0.21 with what was asked. And that pace says 68,000 wishes where there were 36,500, so what it did before it sold out flatters it. Two likely reasons, not taken apart: luck, and a season that was ending.
- **Inputs:** the notebook is in 15 of 60 shops and has 7 of 100 wishes that were not met.

### 4.3 How to split an order over sizes

- **Counting.** A shop's own sales of one year put 5 of 100 pairs at a wrong size for the next year. The average of all shops puts 22 there. No model is needed for a shop with a year of sales.

### 4.4 A shoe nobody has sold yet

- **Information: none, by construction.** Price -0.07, the brand's pace 0.01, the colour's pace 0.00, what the owner bought 0.07 (40 shops, 3,601 new shoes). A shoe's appeal is a throw of its own for each style and colour, tied to nothing a shop can see. The catalogue has no kind of shoe either.

### 4.5 Reading a new shoe after two weeks

- **Predict:** wishes in weeks 3 to 13 from the first two. **Information:** yes, 0.57 in a shop. 3,601 shoes, 40 shops, 17 of 100 with no wish at all.

### 4.6 What to reorder, how much, when

- **Optimisation** on 4.1, lead times (2.1, 2.2), packs and money. Lead times and pack sizes can be read off earlier orders. What the world pays for it: see the experiment.

### 4.7 What to buy for a season, and how deep

- **Incomplete.** How deep can be asked. **Which shoes cannot:** the owner never chooses a style (RB-084), ordering early earns nothing (RB-047, being built), and nobody asks for a shoe the shop does not carry (NF-05). With 4.4 there is also nothing to choose *by*.

### 4.8 Filling an order to the brand's minimum

- **Optimisation.** An order line was held back 13,376 times because the whole was too small for the brand (5,906 sizes, 52 of 60 shops at least).
- **Missing on paper:** the brand's minimum, its pack and its terms are in no table a shop's export has. A real owner knows them by heart.

### 4.9 Closeout offers

- **Arithmetic on top of 4.1.** 1,927 offers in 57 shops, 21 to 60% off, open for about 8 days. Of the sizes offered, 18 of 100 would have been asked for again within 26 weeks. Of those the owner took (161), 73.
- **Blocked on paper:** `supplier_offers` is left out of every export, by choice and until the founders decide.

### 4.10 Learning to buy from what owners did

- **Not from these owners.** How well the simulated owner buys was never set against a person (RB-075). A model that copies them learns our assumptions.

---

## 5. Cash-flow intelligence

**The books add up.** In 35,276 shop-days the lines explain the bank balance to the cent.

**Two things about this world that touch every cash question:**

1. **28 of 60 shops closed within two years**, 8 in the first and 20 in the second. All tests so far ran one year. We know of no source for anything like half of existing shops closing in two years. This is the largest new finding.
2. **The shops that survive shrink.** As many people set out for them as before (1.01 and 1.02 times), but takings are 0.82 and 0.83 of the same half-year before, in 27 and 25 of 32 shops. They ask for less (0.84 and 0.89), and orders fall first (0.59). Nobody has explained it.

### 5.1 What the shop will take in

- **Predict:** takings of the next 30 and 60 days. **Information:** yes. "As the last 30 days" misses by 25%, "as last year" by 35%.
- **Limits:** the slide above. A model will learn that the second year is worse.

### 5.2 Which bills are coming

- **A list.** Every bill has its due day. Of what goes out in the next 30 days the bill is in the books for 48 of 100 dollars, for 60 days 33. Rent, wages and power come on known days, and open orders have a promised day and terms.

### 5.3 The balance in 30 and 60 days

- **Information:** there, and plain adding up does not find it. "As today" misses by 27% of a month's takings, and adding up the known parts by 34 to 36%. Owners spend what comes in, so goods and takings move together. With both known the miss falls to 13%.

### 5.4 Running low

- **Predict:** the bank falls under one week of takings within 60 days. **Information:** very clear: weeks of bills in the bank, 0.98. For shops not there yet 0.95. 31 of 100 cases, 38 shops. **A division does nearly all of it.**

### 5.5 Which bills will go late

- **Two different things in one.** Of bills to brands that go 1 to 7 days late, the money was there in 83 of 100: the owner had not got round to it. Over 30 days late it was there in 12 of 100. No record says which.
- **Information:** over a week late within 60 days: 0.71 by cash (0.66 in a shop).

### 5.6 Will the shop close

- **Information:** weeks of bills in the bank 0.85. Only 28 closings, and far too common (above).

### 5.7 Whom to pay first

- **Absent.** Bills are paid oldest first, rent and wages before brands (RB-057). The World lane is building a choice (`pays_first`). What paying late costs: see the experiment.

### 5.8 How much is free for stock

- **Arithmetic** on 5.1 to 5.3, with a reserve the owner picks.

### 5.9 Borrowing

- **Experimental and off.** `credit_line` is left out of `REBUILT`. Six loans in 60 shops.

### 5.10 What would happen if

- **The simulator itself.** The same shop, twice, with one thing changed. No model is needed, and its worth is that of the world it runs in.
