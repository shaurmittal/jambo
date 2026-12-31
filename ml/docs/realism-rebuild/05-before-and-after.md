# Before and after

Written anew on Dec 31, 2026 (night). It replaces the version of that afternoon, which an audit took apart (`06-independent-audit.md`). What the audits found, run again; what the rebuilt rules change; what they do not change. For both founders.

**Read this first.**

- Every number here is from a simulated world. None says anything about a real shop.
- "Built" means the code is there and its own tests pass. **Nothing here is validated.** No real shop's records were used to set or to check a number.
- Each table is 12 shops for one year, computed once. Where a second seed exists it is shown. Where a run is still to come the report says so and writes no number in its place.
- No model was trained. Every "assistant" below is a plain rule of a few lines.

## The three worlds

Three sets of code are compared. They are not three steps of one line, so a number from one must not be set beside a number from another.

| World | What it is | Code | Runs |
| --- | --- | --- | --- |
| **Audited** | The settings the three reality audits ran (`EVERYTHING` at `b289c9c`), scored with the rebuild's scorecard | `shaurya/realism-rebuild` at `5cf2e6e` | `b42`, `b7` |
| **This lane's line** | The audited settings and five more (`REBUILT`): the price moves shoppers, the owner hears some of what was asked for, extra stock is paid for, an owner who does not always follow advice, returns on the scale of a shop | `shaurya/realism-rebuild` at `5cf2e6e` | `r42`, `r7` in part |
| **Joined base** | Every lane's work joined by the checks lane, with 16 settings on. This is where the work goes on. This lane's line is not joined into it whole: the base has its own price rule and its own adviser | `ishnoor/realism-rebuild` at `7912a77` | `*-42` |

## How to read the tables

- **The same shops, the same shoppers, one thing changed.** Each row is a run that differs from its control in the one setting named.
- **Money columns** are the change in the middle shop's result for the year, as a share of that shop's takings in the control. After the comma: in how many shops of 12 the result went up.
- **Four results, because leftover stock has no one price.** "At cost" values what is on the shelf at the end at what was paid for it. "26 weeks" and "13 weeks" value only what the shop's own demand would take in that time. "Sold up" values none of it. A plan that fills the shelf looks good at cost and bad sold up. These are for comparing two runs of one shop. They do not say what a shop earned (`simulate/scorecard.py`).
- **Results are after returns, card fees, what the goods cost and every bill.** A shopper who took another shoe is a sale and not a miss. A shop that closed is sold up.
- The commands are at the end.

## 1. The audited world: the audits' findings, run again

12 shops, 365 days, seeds 42 and 7. Seed 11 is still to run.

| What was changed | Seed | Units | At cost | 26 weeks | Sold up | Closed |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| No markdowns, no offers | 42 | −0.2% | +6.1%, 12 of 12 | +5.3%, 12 of 12 | +5.2%, 12 of 12 | 0 |
| | 7 | +1.8% | +11.2%, 12 of 12 | +10.9%, 12 of 12 | +7.6%, 12 of 12 | 0 |
| Every price times 1.25 | 42 | 0.0% | +21.1%, 12 of 12 | +20.3%, 12 of 12 | +20.3%, 12 of 12 | 0 |
| | 7 | +3.5% | +23.3%, 12 of 12 | +22.4%, 12 of 12 | +19.9%, 12 of 12 | 0 |
| Every price times 0.8 | 42 | 0.0% | −17.1%, 0 of 12 | −16.9%, 0 of 12 | −15.9%, 0 of 12 | 1 |
| | 7 | −5.3% | −16.3%, 0 of 12 | −14.3%, 0 of 12 | −12.4%, 0 of 12 | 3 |
| Three times the opening stock, for nothing | 42 | +6.5% | −0.2%, 6 of 12 | −10.0%, 2 of 12 | −12.2%, 2 of 12 | 0 |
| | 7 | +17.9% | −0.2%, 6 of 12 | −9.8%, 2 of 12 | −12.5%, 1 of 12 | 0 |
| Staff hours never cut | 42 | 0.0% | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0 |
| | 7 | 0.0% | −0.7%, 0 of 12 | −0.7%, 0 of 12 | −0.5%, 0 of 12 | 1 |
| No record errors | 42 | +0.2% | +0.8%, 10 of 12 | +0.1%, 9 of 12 | 0.0%, 7 of 12 | 0 |
| | 7 | +0.7% | +0.8%, 12 of 12 | +0.5%, 9 of 12 | +0.4%, 11 of 12 | 1 |
| A rule: six weeks of stock, in place of the owner | 42 | +9.9% | +2.7%, 7 of 12 | +0.7%, 6 of 12 | −0.9%, 6 of 12 | 0 |
| | 7 | +8.7% | −0.3%, 6 of 12 | +1.1%, 8 of 12 | −2.5%, 5 of 12 | 1 |

On seed 7 one shop of 12 closes in the control. The owner in that world misses 26.0% of first wishes on seed 42 and 31.6% on seed 7 (the middle shop).

**The audits were right on this code.**

- **A higher price is free money.** A quarter on every tag loses no sale and adds a fifth of takings to the result in 24 shops of 24. Nobody minds a tag.
- **Never marking down earns more in every shop** on both seeds.
- **Extra stock costs nothing** unless somebody values the leftover. Valued at what would sell, three times the stock loses a tenth of takings. No tool valued it before the scorecard.
- **Cutting staff hours changes no sale.** The hours come off the wage bill and nothing else follows.
- **Wrong records cost under one percent.**
- **A one-line rule does about as well as the owner**, so the owner's skill is not set against anything (register RB-075).

## 2. This lane's line: the same questions

`REBUILT` at `5cf2e6e`, 12 shops, 365 days, seeds 42 and 7. The control's owner misses 24.4% of first wishes on seed 42 and 28.6% on seed 7, and no shop closes in either control. Seed 11 is still to run.

| What was changed | Seed | Units | At cost | 26 weeks | 13 weeks | Sold up | Closed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No markdowns, no offers | 42 | −7.3% | +8.3%, 12 of 12 | +6.8%, 12 of 12 | +6.8%, 12 of 12 | +6.7%, 12 of 12 | 0 |
| | 7 | −10.4% | +10.3%, 12 of 12 | +10.3%, 12 of 12 | +10.0%, 12 of 12 | +8.9%, 12 of 12 | 0 |
| Every price times 0.8 | 42 | +21.7% | −9.7%, 0 of 12 | −9.3%, 0 of 12 | −9.4%, 0 of 12 | −10.2%, 0 of 12 | 0 |
| | 7 | +11.7% | −13.8%, 0 of 12 | −13.0%, 0 of 12 | −11.4%, 0 of 12 | −11.0%, 0 of 12 | 3 |
| Every price times 1.25 | 42 | −29.2% | −3.0%, 4 of 12 | −3.6%, 4 of 12 | −3.3%, 4 of 12 | −3.6%, 4 of 12 | 0 |
| | 7 | −21.0% | +1.5%, 7 of 12 | +1.1%, 7 of 12 | +1.1%, 7 of 12 | +1.6%, 8 of 12 | 1 |
| Opening stock times 1.5, paid for | 42 | +2.2% | −0.4%, 5 of 12 | −1.7%, 4 of 12 | −1.9%, 4 of 12 | −2.4%, 4 of 12 | 1 |
| | 7 | +4.6% | −1.9%, 4 of 12 | −3.3%, 1 of 12 | −3.9%, 1 of 12 | −5.1%, 1 of 12 | 3 |
| Opening stock times 0.7 | 42 | −0.7% | 0.0%, 6 of 12 | +0.2%, 6 of 12 | +0.3%, 8 of 12 | +0.4%, 9 of 12 | 0 |
| | 7 | −2.0% | 0.0%, 5 of 12 | +0.3%, 7 of 12 | +0.6%, 8 of 12 | +1.2%, 8 of 12 | 0 |
| Opening stock times 3, paid for | 42 | +4.5% | −4.1%, 5 of 12 | −12.0%, 2 of 12 | −12.7%, 2 of 12 | −13.3%, 2 of 12 | 3 |
| | 7 | −46.7% | −27.8%, 3 of 12 | −21.5%, 1 of 12 | −20.3%, 1 of 12 | −17.8%, 0 of 12 | 7 |
| The owner hears nothing | 42 | −0.5% | −0.1%, 2 of 12 | −0.1%, 3 of 12 | −0.1%, 4 of 12 | −0.1%, 4 of 12 | 0 |
| | 7 | −0.5% | −0.3%, 3 of 12 | −0.3%, 1 of 12 | −0.2%, 2 of 12 | 0.0%, 4 of 12 | 0 |
| Staff hours never cut | 42 | 0.0% | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0 |
| | 7 | 0.0% | −0.4%, 0 of 12 | −0.5%, 0 of 12 | −0.4%, 0 of 12 | −0.3%, 0 of 12 | 1 |
| Every shop keeps a request book, the owner buys as before | 42 | 0.0% | 0.0%, 4 of 12 | 0.0%, 5 of 12 | 0.0%, 7 of 12 | 0.0%, 7 of 12 | 0 |
| | 7 | 0.0% | 0.0%, 3 of 12 | 0.0%, 3 of 12 | 0.0%, 2 of 12 | 0.0%, 1 of 12 | 0 |

- **A price is a decision, and its answer differs by shop and by seed.** Cheaper sells a tenth to a fifth more and earns less in 24 shops of 24. A quarter dearer sells a fifth to three tenths fewer: it earns more in 4 shops of 12 on one seed and in 7 or 8 of 12 on the other.
- **Stock is paid for and can close a shop.** Three times the stock closes 3 shops of 12 on one seed and 7 on the other, and loses an eighth to a fifth of takings once the leftover is valued. Half again as much loses in 8 to 11 shops of 12 and closes 1 to 3.
- **Never marking down still earns more, in 24 shops of 24.** This line did not mend it.
- **Staff hours and what the owner hears still change next to nothing.** Never cutting hours costs the wage and brings no sale. An owner who hears nothing loses a tenth to three tenths of a point.

## 3. The joined base

`ishnoor/realism-rebuild` at `7912a77`, the base's own tool (`python -m jambo_ml.simulate.audit.paired`), seed 42, shops 0 to 11, 365 days, the 16 joined settings on. In the control 24.1% of all first wishes are missed and no shop closes. Money here is in points of the shop's sales, and the three counts are the shops that earned more at cost, at 26 weeks and sold up. Seed 7 follows at the end of this section. The checks lane ran seeds 101 and 202 by itself and reads them the same way: no markdowns up in 21 shops of 24, a tenth off every tag up in 3 of 24, three times the stock up in none and 14 closed.

### The price level

| Every tag times | Units | Margin | Earned at cost | At 26 weeks | Sold up | Shops that earned more |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0.8 | +25.4% | −21.8% | −10.5 | −9.7 | −10.0 | 0 / 0 / 0 of 12 |
| 0.9 | +11.1% | −11.5% | −4.7 | −4.0 | −4.3 | 0 / 0 / 0 |
| 1.1 | −16.4% | −7.0% | −2.5 | −2.4 | −1.1 | 2 / 2 / 4 |
| 1.25 | −36.4% | −20.2% | −7.6 | −7.9 | −6.1 | 0 / 1 / 3 |

No price level is a money pump. The drawn tags are close to the best level for most shops, a little higher pays in 2 to 4 of 12, and **a lower level pays in no shop**. That last part is one-sided: a shop that is priced too high for its street cannot be found in these 12. The cause is in the rule: of the buyers a lower tag wins only 45 to 75 of 100 are new to the shop, and a dearer tag loses the whole reaction, so every shop's demand has a kink at its own tags (N-80). For one shoe that is one shoe taking sales from the next. For every tag at once nothing in the shop got cheaper beside anything else, and the rule damps the gain all the same.

### Markdowns and offers

| What was changed | Units sold at a cut, points | Units | Margin | Dead stock | Earned at cost | At 26 weeks | Sold up | Shops that earned more |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| No markdowns and no offers | −23.5 | −6.5% | +8.9% | +24.1% | +4.1 | +2.1 | +2.3 | 11 / 11 / 12 of 12 |
| No markdowns, offers kept | −18.8 | −5.9% | +8.7% | +24.5% | +3.6 | +1.7 | +2.0 | 11 / 11 / 12 |
| No offers, markdowns kept | −1.8 | −0.5% | 0.0% | +0.9% | 0.0 | 0.0 | 0.0 | 6 / 4 / 6 |

**Never marking down still earns more in 11 shops of 12, and it is the owner's markdowns and not the offers.** About 19 of 100 units go at a markdown and about 6 fewer are sold without any, so two in three marked-down pairs would have sold at the full price. Dead stock is a quarter higher without markdowns and the shop still earns more, even sold up. One measured chain found that more than half of its promotions did not pay (evidence R6-113, abstract only), so an offer that loses is no fault by itself. **What is missing is a single case where clearing something pays.**

### What the markdowns are made of

Looked at item by item in four of the 12 shops (`store-0`, `store-1`, `store-2`, `store-2000003`): two datasets of the same year, one without the owner's markdowns, offers kept in both (`base_sample.py`, read with `markdown_split.py`). 7,500 pairs go at a markdown in the year.

| Items | How many | Pairs sold, with markdowns | Without | Sold at a discount | What the markdowns gained, unsold pairs at cost | Unsold pairs at nothing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First marked down on the first evening of the run | 1,120 of 4,122 | 7,217 | 5,154 | 4,413 | −10,750 | −14,119 |
| All others | 3,002 | 26,444 | 25,332 | 6,552 (3,070 of them at offers that the other run has too) | −46,351 | −26,410 |

Two causes can be named, and both are in how the rule is drawn and not in what a shopper does.

1. **The first evening (N-83).** The shop opens on Jan 5 holding shoes that are out of season. The owner's rule takes each for a leftover and cuts it, and it cuts shoes in season too, because its pace is the last 28 days' units divided by 28 and one day has been sold. Logged in three shops: 61 of 88 shoes, 50 of 120 and 85 of 117 are cut that evening, holding 60%, 25% and 52% of the units on hand. They sell 1,392 pairs at a discount in the first three months, a fifth of the year's marked-down pairs, and carry a fifth to a third of the loss. **This part is an artefact of where a run begins.**
2. **The rule cuts every pair when a third are too many (N-84).** It cuts when the stock is over 1.0 to 2.0 times what would still sell in the season. At 1.5 two thirds of the pairs would sell at the full price by the rule's own sum. Measured outside the first evening: 3,482 pairs sold at a markdown, 1,112 pairs more than without, so 68 of 100 would have sold anyway. With half of a sale kept and a quarter to a third off, a cut pays only when fewer than a third to a half would.

Both causes were then tested, and the second did not hold as the larger part (the next two headings).

### The first evening mended, and run again

The first cause is mended on a branch of its own (`shaurya/mend-first-evening`, `e8b171b`, cut from the base at `e273d4f`, not joined). An owner makes no first cut in season before the days they look back on have passed, opening stock for a season that has not come yet is no leftover, a classic is not dead for days before the run began, and the pace is divided by the owner's own look-back days. The same 12 shops and seed, computed once:

| Comparison | Units sold at a cut, points | Units | Dead stock | Earned at cost | At 26 weeks | At 13 weeks | Shops that earned more |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| The base as it is, then with the mend | −3.6 | −0.5% | +2.8% | +0.6 | +1.1 | +1.1 | 11 / 11 / 10 of 12 |
| Before the mend: markdowns, then none (the row above) | −18.8 | −5.9% | +24.5% | +3.6 | +1.7 | +2.0 | 11 / 11 / 12 |
| After the mend: markdowns, then none | −15.7 | −5.3% | +20.1% | +2.3 | +1.2 | +1.2 | 11 / 11 / 11 |
| After the mend: markdowns and offers, then none | −19.1 | −5.8% | +21.4% | +2.5 | +1.4 | +1.2 | 11 / 11 / 11 |

**The mend is worth about one point of sales to the middle shop, and never marking down still earns more in 11 shops of 12,** by 1.2 to 2.3 points where it was 1.7 to 3.6. With markdowns switched off the mended code gives the same rows as the base, field for field in every shop, so the mend moves nothing else.

### Is it the owner's aim? A test that did not hold

If the rule's fault were that it cuts shoes that would have sold, owners who cut only deep excess should do better than owners who never cut. That was tried as a diagnostic: the same owners on the mended code, who make a first cut only on a shoe with more than 32 weeks of stock at the pace of the days they look back on. It is a script that replaces the rule's test in one process, and no setting. Seed 42, the 12 shops, computed once, each against never marking down:

| Owners | Units at a markdown, of 100 | Dead stock | Earned at cost | At 26 weeks | At 13 weeks | Shops that earn more than with no markdowns |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| The rule as it is, first evening mended | 15.7 | −16.8% | −2.3 | −1.2 | −1.2 | 1 / 1 / 1 of 12 |
| A first cut only on deep excess | 10.4 | −10.3% | −1.3 | −0.5 | −0.4 | 1 / 2 / 2 |

**Better aim halves the loss and does not turn it.** So the second cause above is real and is not the larger part, and what this report said on Dec 31 was wrong on that point.

Item by item in the four shops, on the mended code, by the weeks of stock a shoe had when it was first cut:

| Weeks of stock at the first cut | Shoes | Pairs on hand | Sold after the cut, with markdowns | Without | What the markdowns gained on these shoes, unsold at cost | Unsold at nothing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Under 8 | 74 | 515 | 2,776 | 2,141 | −6,076 | −3,290 |
| 8 to 32 | 108 | 1,765 | 2,060 | 1,369 | −11,481 | −781 |
| Over 32 | 61 | 4,245 | 2,945 | 1,007 | +8,700 | +16,709 |
| Nothing sold in 28 days | 227 | 2,581 | 1,165 | 650 | −7,441 | −206 |
| All shoes that were ever marked down | 470 | 9,106 | 8,946 | 5,167 | −16,298 | +12,432 |
| **Every shoe in the four shops** | | | 33,483 in the year | 30,486 | **−48,850** | **−21,575** |

Three things follow, each a reading of one seed and four shops.

1. **A markdown on deep excess gains on the shoe itself,** and on anything else it loses. That is two sides of one decision, and it can be read from what an owner sees.
2. **Two thirds of the loss is on shoes that were never marked down.** The marked-down shoes sell 3,779 pairs more and the four shops 2,997 more, so about one extra pair in five was taken from a shoe at the full price. That is the rule by which one shoe takes buyers from the next (0.45 to 0.75 of what a cheaper shoe wins is new to the shop), and it is why even the well-aimed cuts lose for the shop as a whole.
3. **Marked-down shoes are bought again.** Of the 3,779 extra pairs, 3,047 were replaced by new orders, so the shelves were hardly cleared. In the one shop of the four whose owner refills a marked-down shoe at the lower tag (three owners in ten do, `markdown_steps`) 8 of 100 ordered pairs are for a shoe that stands marked down that day, and 2 of 100 in the other three.

**So the open question is what a cleared pair is worth, more than when an owner cuts.** Here it is worth little: a bank below zero costs nothing, so freed money buys nothing (N-01); no shelf is too full to take a better seller; and what is left unsold at the end is counted at its cost or at a part of it. A real shop clears for money, for room and because the goods grow old. Until at least one of those bites, "never mark down" is the right answer to this world and a wrong one about shops. The second audit (`07-second-audit.md`) found the same from another side: with every buyer of a cheaper shoe counted as new, never marking down wins in 4 shops of 7 where it had won in 7 of 7.

### Seed 7

The same runs on seed 7's 12 shops. Its control misses 33.7% of all first wishes, and two shops that take about 55,000 dollars close in every run, the control too.

| What was changed | Units | Earned at cost | At 26 weeks | Sold up | Shops that earned more |
| --- | ---: | ---: | ---: | ---: | --- |
| Every tag times 0.8 | +14.0% | −11.8 | −8.4 | −4.6 | 0 / 0 / 0 of 12 |
| Times 0.9 | +8.0% | −4.0 | −3.2 | −3.8 | 0 / 0 / 2 |
| Times 1.1 | −13.4% | −1.9 | −2.5 | −0.7 | 4 / 3 / 4 |
| Times 1.25 | −30.7% | −4.4 | −5.3 | −2.5 | 3 / 2 / 2 |
| No markdowns and no offers | −6.6% | +7.7 | +4.8 | +4.3 | 10 / 10 / 10 |
| No markdowns, offers kept | −4.5% | +5.8 | +4.3 | +3.0 | 10 / 10 / 10 |
| No offers, markdowns kept | −1.3% | +0.1 | +0.3 | +0.1 | 8 / 7 / 7 |

The directions are those of seed 42: a lower price pays in no shop, a higher one in a few, and never marking down in 10 of 12 (unmended code). A third shop, which takes 525,000 dollars, stays open in the control and closes under each of the four price levels, the lower ones too.

### How the shops stand

At cost the year's result on seed 42 is between −58% and +17% of sales, about +4% in the middle shop, and 5 shops of 12 lose money. On seed 7 it is between −141% and +24%, about −4% in the middle, and 6 of 12 lose. That has not been set against any measured spread of shop results.

**One shop decides every "closed" on this seed.** `store-1` takes 104,000 in the year, loses 60,000 of it and misses half of all first wishes. It stays open in the control and closes in 10 of the 13 changed runs of this report, on day 352 in nine of them, whether the change is a higher price, a lower price, no markdowns or an adviser. So a closed shop in these tables says that this shop was at the edge, and nothing about the change.

## 4. The missed-demand test of the brief

The question: what is it worth to know what shoppers asked for and did not get?

### 4a. On this lane's line: rules obeyed to the unit

Seed 42, 12 shops, 365 days. In every arm every shop keeps a request book. The control is the owner alone, who misses 24.4% of first wishes. Each rule decides every refill and is obeyed. "Depth" is the weeks of stock the rule aims for (`rule_weeks`).

The middle shop's change in the result at 26 weeks, and the shops of 12 that did better:

| Who decides the refills | 2 weeks | 3 weeks | 4 weeks | 6 weeks | 8 weeks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Benchmark: weeks of stock by the units sold in the last 28 days | +2.0%, 8 | +3.1%, 8 | **+3.7%, 8** | +3.5%, 7 | +2.1%, 8 |
| Assistant with the till and the stock record | +4.2%, 8 | **+4.5%, 8** | +3.6%, 7 | +0.1%, 6 | −1.0%, 5 |
| Assistant with those and the request book | +3.8%, 8 | **+4.7%, 7** | +3.8%, 8 | +0.3%, 8 | −0.8%, 5 |
| **Diagnostic only:** told every wish, which no shop could be | +3.3%, 8 | **+5.0%, 8** | +4.9%, 9 | +3.8%, 9 | +2.5%, 8 |

Each rule at the depth in bold, with every valuation:

| Who decides the refills | Units | First wishes missed | At cost | 26 weeks | 13 weeks | Sold up |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The owner alone (control) | | 24.4% | | | | |
| Benchmark, 4 weeks | +9.9% | 23.9% | +2.3%, 9 of 12 | +3.7%, 8 of 12 | +3.4%, 7 of 12 | +2.3%, 7 of 12 |
| Till and stock record, 3 weeks | +12.0% | 19.7% | +3.0%, 9 of 12 | +4.5%, 8 of 12 | +4.6%, 7 of 12 | +2.2%, 7 of 12 |
| And the request book, 3 weeks | +12.2% | 19.4% | +3.0%, 9 of 12 | +4.7%, 7 of 12 | +4.4%, 7 of 12 | +2.9%, 7 of 12 |
| Diagnostic, 3 weeks | +11.2% | 21.4% | +2.9%, 9 of 12 | +5.0%, 8 of 12 | +4.6%, 8 of 12 | +3.5%, 7 of 12 |

**The test: the same depths on seed 7,** whose shops had no part in choosing them. Its control misses 28.7% of first wishes.

| Who decides the refills | Units | First wishes missed | At cost | 26 weeks | 13 weeks | Sold up |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Benchmark, 4 weeks | +15.7% | 22.6% | −0.4%, 6 of 12 | +1.5%, 9 of 12 | +2.1%, 9 of 12 | −0.1%, 6 of 12 |
| Till and stock record, 3 weeks | +15.9% | 17.8% | −0.9%, 5 of 12 | +0.9%, 6 of 12 | +0.9%, 6 of 12 | +0.1%, 7 of 12 |
| And the request book, 3 weeks | +13.8% | 18.2% | −1.7%, 4 of 12 | +0.8%, 6 of 12 | +1.0%, 6 of 12 | +0.2%, 6 of 12 |
| Diagnostic, 3 weeks | +15.1% | 19.7% | −0.4%, 4 of 12 | +1.8%, 9 of 12 | +2.5%, 9 of 12 | +0.9%, 7 of 12 |

**On the seed that did not choose the depths the two assistants gain under 1% of takings, in 6 shops of 12, where the choosing seed showed 4.5%.** At cost all four rules lose. At six weeks on seed 7 the two assistants lose 2.3 and 2.4% at 26 weeks and one shop closes under each. The one-line benchmark and the diagnostic hold up better (9 shops of 12 at 26 weeks), and the request book again adds nothing over the till.

What it says, and how far that goes:

1. **The depth matters more than what the rule reads.** Between two and eight weeks one rule moves by 1.7 to 5.5 points of takings. Between the four rules at their best depths the spread is 1.3 points.
2. **The request book adds 0.2 of a point at 26 weeks and takes 0.2 away at 13 weeks.** That is no difference. The rule that reads the book takes the higher of two paces, so a book counts only for a size that sold nothing at all (`06-independent-audit.md`). This says the rule is weak. It does not say a book is worth nothing.
3. **Knowing every wish adds 0.5 of a point over the till,** and it misses more first wishes than the till does (21.4% against 19.7%). The diagnostic is no ceiling: a second wish that nobody speaks never reaches it, and its rule is as plain as the others.
4. **The depths were chosen on seed 42's 12 shops, and the bold column flattered every rule,** as the test on seed 7 shows: 4.5 and 4.7% became 0.9 and 0.8%. Seed 11 is in the queue.
5. **On seed 42 every rule beats the simulated owner by 3 to 5% of takings, in 7 to 9 shops of 12. On seed 7 it is 1 to 2%, in 6 to 9.** Either way it is a fact about the owner. On seed 42, shop by shop, the till rule at three weeks ranges from 48% more units to 19% fewer. In the shop that loses most, that rule misses 41.6% of first wishes where the owner misses 15.1%: the same three shops lose under all four rules, and two of them are among the four shops whose owner misses least.

### 4b. What a request book holds, on a quiet day and on a busy one

The same seed, the run where every shop keeps a book and the owner buys. Of what was said aloud and not served, on the days where a book kept at least one line:

| Kind of day | Said and not served | Written in the book | Written, the middle shop | Reached the owner by word |
| --- | ---: | ---: | ---: | ---: |
| Quiet (under 0.8 of the shop's usual trade) | 8,641 | 13.6% | 7.3% | 43.4% |
| Usual | 15,023 | 9.3% | 8.0% | 39.4% |
| Busy (over 1.25) | 16,805 | 6.5% | 5.0% | 25.5% |

A book holds more on a quiet day than on a busy one in 12 shops of 12. Over the year a shop's book holds 3 to 18 of 100 spoken misses. **The book is thinnest on the days with the most misses.** Who said nothing is in no column, and neither is anything the shop does not carry (N-05). The shares that are said, passed on and written are this project's assumptions: no study of them was found (`docs/world/HEARING.md`).

### 4c. An owner with a say

Run at six weeks only, which section 4a shows to be too deep for the two assistants. So these rows say what a say costs at the wrong depth and are kept for the record. Runs at the chosen depths are still to do.

| Who decides the refills, six weeks | Units | At cost | 26 weeks | 13 weeks | Sold up |
| --- | ---: | ---: | ---: | ---: | ---: |
| Till and stock record, obeyed | +16.5% | +4.0%, 8 of 12 | +0.1%, 6 of 12 | 0.0%, 6 of 12 | −1.7%, 3 of 12 |
| The same, and the owner has a say | +15.6% | +4.1%, 8 of 12 | +0.7%, 8 of 12 | −0.2%, 6 of 12 | −1.9%, 4 of 12 |
| With the request book, obeyed | +16.4% | +3.4%, 8 of 12 | +0.3%, 8 of 12 | +0.4%, 7 of 12 | −1.2%, 3 of 12 |
| The same, and the owner has a say | +15.6% | +3.3%, 8 of 12 | +1.5%, 8 of 12 | 0.0%, 6 of 12 | −1.9%, 3 of 12 |
| Diagnostic, obeyed | +17.7% | +4.3%, 10 of 12 | +3.8%, 9 of 12 | +2.3%, 7 of 12 | −0.1%, 6 of 12 |
| The same, and the owner has a say | +14.9% | +3.7%, 10 of 12 | +2.8%, 8 of 12 | +1.6%, 8 of 12 | −1.0%, 5 of 12 |

### 4d. On the joined base: its own adviser

The base has its own adviser (`world/adviser.py`): it asks for cover of the lead time and 14 days more, in the supplier's packs. Seed 42, 12 shops, 365 days, each adviser obeyed in full (`always_follows`). The control is the base's owner alone.

| Adviser, obeyed | Units | First wishes missed, points | Stock | Dead stock | Earned at cost | At 26 weeks | Sold up | Shops that earned more |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Reads the till (`sales`) | +4.0% | −3.7 | +10.6% | +19.3% | −0.8 | −2.0 | −3.1 | 5 / 2 / 2 of 12 |
| Reads the till and the shop's notes (`notes`) | +4.3% | −4.2 | +9.9% | +17.1% | −0.8 | −2.7 | −3.7 | 5 / 2 / 2 |
| **Diagnostic:** told every miss (`all-requests`) | +4.2% | −3.8 | +10.1% | +11.4% | −1.2 | −1.6 | −2.2 | 5 / 3 / 2 |

**On the base an obeyed adviser sells more, misses less and earns less, in 9 or 10 shops of 12, and so does the one that is told everything.** So what loses is the adviser's buying rule and not what it knows: it places three quarters more orders and holds a tenth more stock for 4% more units. Under each of the three one shop closes that stays open under its owner (the shop at the edge of section 3).

**Where the loss comes from** (the `sales` adviser, shop by shop, from the same rows). The margin on goods moves little: up in 7 shops and down in 5, and in the middle shop by a tenth of a point of sales. What the shop pays after that margin goes up in 12 shops of 12, by 0.2 to 4.3 points of sales in the 11 that stay open. That is shipments taken in, freight, and stock that is kept. Divided by the orders the adviser adds it comes to 16 to 130 dollars an order in the ten shops where it adds more than 50 orders, and to 55 in the middle shop. The adviser weighs a pack against the margin of the pairs it would save. It does not know what an order costs, nor on which days the owner orders anyway, and it sends its own. More of what it buys also ends at a markdown (23 of 100 units become 25 in the middle shop). So this is a plain adviser that is wrong for a reason a shop would know, and a world in which it can be wrong. It is not evidence that advice does not pay.

**The same three advisers before an owner who has a say.** The owner starts by taking 25 to 75 of 100 suggestions, an answer stands for 28 days, and trust goes up when a followed suggestion sold and down twice as fast when it did not (`world/adviser.py`, our choices and no measurement).

| Adviser, the owner has a say | Suggestions taken, of 100 (least, middle shop, most) | Units | First wishes missed, points | Dead stock | Earned at cost | At 26 weeks | Sold up | Shops that earned more |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Reads the till (`sales`) | 5, 14, 24 | +0.8% | −0.5 | +6.2% | −0.2 | −0.2 | −0.8 | 4 / 2 / 2 of 12 |
| Reads the till and the shop's notes (`notes`) | 6, 13, 25 | +0.9% | −0.6 | +6.8% | −0.2 | −0.2 | −0.9 | 5 / 4 / 2 |
| **Diagnostic:** told every miss (`all-requests`) | 7, 13, 28 | +1.3% | −1.0 | +3.6% | 0.0 | −0.5 | −0.8 | 6 / 4 / 1 |

Over the year these owners take about one suggestion in eight, and the loss shrinks with it, to a few tenths of a point. **An owner who stops listening to advice that loses is what this world should do with such an adviser.** Whether the trust falls for the right reason has not been looked at: the rule that moves it was mended on Dec 31 and its honest-adviser case has not been measured since.

### The two answers do not agree, and that is the finding

On this lane's line every rule beats the owner by 3 to 5% of takings on the seed the depths were chosen on, and by 1 to 2% on the seed they were tested on. On the joined base every adviser loses to the owner by 1 to 4 points of sales on seed 42 once the leftover is valued. The shops are drawn from the same seed. The owners, the rules, the price rule and the costs of stock all differ, so no one cause can be named from these runs. **What a missed-demand record is worth in this simulator depends more on who it is compared with and on how deep the rule buys than on the record.** Neither world's answer should be quoted as what such a record is worth.

## 5. What changed, what did not, and what is one-sided

**Changed, and shown by a run:**

- A price is a decision. In the audited world a quarter on every tag added a fifth of takings to the result in every shop. On the base no level earns more in more than 4 shops of 12.
- Stock is paid for and can close a shop. Three times the stock was free and harmless at cost. Now it closes 3 shops of 12 on this line, and 14 of 24 on the base by the checks lane's runs.
- The result of a plan no longer depends on pretending leftover stock is worth what it cost: every table shows four valuations.
- The same change wins in some shops and loses in others for price rises, stock depth and every buying rule.

**Not changed:**

- **Never marking down earns more**, in 11 or 12 shops of 12, in all three worlds.
- **Cutting staff hours changes no sale** on this line. On the base, wages buy nothing when `floor_staff` is on (the wiring lane's fault list). No run in this report shows a staffing decision that can be wrong.
- **What the owner hears is worth a tenth of a percent** on this line.

**One-sided: only one direction of the decision can come out right.** The brief asks that the same decision succeed in one situation and fail in another. These do not yet:

| Decision | What the runs show | What never happens |
| --- | --- | --- |
| Mark down | Loses in 11 or 12 of 12, and in 11 of 12 with the first evening mended | A markdown that pays. Two causes are in the owner's rule (section 3), one is mended on a branch |
| Lower a price | Loses in every shop, on both lines and every seed run | A shop that was priced too high |
| Raise a price | Wins in 4 to 8 shops of 12 on this line, in 2 to 4 on the base | Not one-sided |
| Follow the base's adviser | Loses in 9 or 10 of 12 | An owner who buys worse than the adviser |
| Follow a rule on this line | Wins in 7 to 9 of 12 on seed 42, in 6 to 9 on seed 7 | Not one-sided, but the size rests on an owner nobody measured |
| Schedule more or fewer hours | No effect | Either direction |

## 6. Why none of this is a result about Jambo

- **The owner is drawn, not observed.** Every figure in section 4 is a distance from an invented person. On one line that person loses to a one-line rule and on the other beats every adviser. Nobody has set either owner's buying against a real owner's orders (register RB-075).
- **The rules are plain rules.** No forecast, no model, no learning. What a better rule would do is not known from this.
- **Nobody asks for what the shop does not carry** (N-05). The most useful line in a real want book, "you should stock this", cannot be written here.
- **How much is said, passed on and written is assumed.**
- **One seed for most tables,** two for a few. The depths of section 4a were chosen on the seed they are shown on.
- **Nothing was compared with the reserved real datasets**, and nothing was tuned on them.

## Still to run

| What | State |
| --- | --- |
| This line, seed 7: section 4c at the chosen depths | Not started |
| The base, seed 7: price level, markdowns and the six adviser runs | Running |
| The base, seeds 42 and 7: a plain rule in place of the owner, the brief's benchmark | In the queue |
| The base with the first evening mended: the same on a second seed | Not started |
| This line, seed 11, and the audited world on seed 11 | In the queue |

## The commands

From `ml/` in a clean checkout of `shaurya/realism-rebuild` (a run's code revision is otherwise marked `-dirty`). One run at a time on a laptop: a run of 12 shops for a year takes 5 to 10 minutes and its folder is deleted once it is summarised.

```bash
scripts/realism_rebuild/baseline_batch.sh 42 b42      # section 1
scripts/realism_rebuild/rebuilt_batch.sh 42 r42       # section 2, and sections 4a to 4c at six weeks
scripts/realism_rebuild/cover_batch.sh 42 r42         # section 4a at 2, 3, 4 and 8 weeks
uv run python scripts/realism_rebuild/compare.py data/rebuild/summaries r42_c0 r42_nomarkdown
uv run python scripts/realism_rebuild/report_tables.py data/rebuild/summaries books as_w3,ar_w3,at_w3 r42 r7
```

From `ml/` in a clean checkout of the base (`ishnoor/realism-rebuild`), with this branch's script:

```bash
/path/to/base_runs.sh 42 price        # section 3, the price level
/path/to/base_runs.sh 42 markdowns    # section 3, markdowns and offers
/path/to/base_runs.sh 42 advisers 2   # section 4d
```
