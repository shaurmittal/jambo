# Before and after

Written anew on Dec 31, 2026 (night) and brought up to Jan 1, 2027. It replaces the version of that afternoon, which an audit took apart (`06-independent-audit.md`). What the audits found, run again; what the rebuilt rules change; what they do not change. For both founders.

**Read this first.**

- Every number here is from a simulated world. None says anything about a real shop.
- "Built" means the code is there and its own tests pass. **Nothing here is validated.** No real shop's records were used to set or to check a number.
- Each table is 12 shops for one year, computed once. Where a second seed exists it is shown. Where a run is still to come the report says so and writes no number in its place.
- No model was trained. Every "assistant" below is a plain rule of a few lines.

## The three worlds

Three sets of code are compared. They are not three steps of one line, so a number from one must not be set beside a number from another.

| World | What it is | Code | Runs |
| --- | --- | --- | --- |
| **Audited** | The settings the three reality audits ran (`EVERYTHING` at `b289c9c`), scored with the rebuild's scorecard | `shaurya/realism-rebuild` at `5cf2e6e` | `b42`, `b7`, `b11` |
| **This lane's line** | The audited settings and five more (`REBUILT`): the price moves shoppers, the owner hears some of what was asked for, extra stock is paid for, an owner who does not always follow advice, returns on the scale of a shop | `shaurya/realism-rebuild` at `5cf2e6e` | `r42`, `r7`, `r11` |
| **Joined base** | Every lane's work joined by the checks lane, with 16 settings on. This is where the work goes on. This lane's line is not joined into it whole: the base has its own price rule and its own adviser | `ishnoor/realism-rebuild` at `7912a77` | `*-42`, `*-7` |

## How to read the tables

- **The same shops, the same shoppers, one thing changed.** Each row is a run that differs from its control in the one setting named.
- **Money columns** are the change in the middle shop's result for the year, as a share of that shop's takings in the control. After the comma: in how many shops of 12 the result went up.
- **Four results, because leftover stock has no one price.** "At cost" values what is on the shelf at the end at what was paid for it. "26 weeks" and "13 weeks" value at cost what the shop's own demand would take in that time, and the rest at what a clearance buyer pays: a quarter of cost unless the shop has its own figure. "Sold up" values all of it at that quarter. A plan that fills the shelf looks good at cost and bad sold up. These are for comparing two runs of one shop. They do not say what a shop earned (`simulate/scorecard.py`).
- **Results are after returns, card fees, what the goods cost and every bill.** A shopper who took another shoe is a sale and not a miss. A shop that closed is sold up.
- The commands are at the end.

## 1. The audited world: the audits' findings, run again

12 shops, 365 days, seeds 42, 7 and 11.

| What was changed | Seed | Units | At cost | 26 weeks | Sold up | Closed |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| No markdowns, no offers | 42 | −0.2% | +6.1%, 12 of 12 | +5.3%, 12 of 12 | +5.2%, 12 of 12 | 0 |
| | 7 | +1.8% | +11.2%, 12 of 12 | +10.9%, 12 of 12 | +7.6%, 12 of 12 | 0 |
| | 11 | +0.4% | +5.7%, 12 of 12 | +4.5%, 12 of 12 | +4.7%, 12 of 12 | 1 |
| Every price times 1.25 | 42 | 0.0% | +21.1%, 12 of 12 | +20.3%, 12 of 12 | +20.3%, 12 of 12 | 0 |
| | 7 | +3.5% | +23.3%, 12 of 12 | +22.4%, 12 of 12 | +19.9%, 12 of 12 | 0 |
| | 11 | +0.1% | +24.2%, 12 of 12 | +24.2%, 12 of 12 | +23.1%, 12 of 12 | 1 |
| Every price times 0.8 | 42 | 0.0% | −17.1%, 0 of 12 | −16.9%, 0 of 12 | −15.9%, 0 of 12 | 1 |
| | 7 | −5.3% | −16.3%, 0 of 12 | −14.3%, 0 of 12 | −12.4%, 0 of 12 | 3 |
| | 11 | −3.5% | −20.2%, 0 of 12 | −19.7%, 0 of 12 | −19.0%, 0 of 12 | 4 |
| Three times the opening stock, for nothing | 42 | +6.5% | −0.2%, 6 of 12 | −10.0%, 2 of 12 | −12.2%, 2 of 12 | 0 |
| | 7 | +17.9% | −0.2%, 6 of 12 | −9.8%, 2 of 12 | −12.5%, 1 of 12 | 0 |
| | 11 | +6.4% | +0.3%, 7 of 12 | −16.4%, 1 of 12 | −20.5%, 1 of 12 | 1 |
| Staff hours never cut | 42 | 0.0% | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0 |
| | 7 | 0.0% | −0.7%, 0 of 12 | −0.7%, 0 of 12 | −0.5%, 0 of 12 | 1 |
| | 11 | 0.0% | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 1 |
| No record errors | 42 | +0.2% | +0.8%, 10 of 12 | +0.1%, 9 of 12 | 0.0%, 7 of 12 | 0 |
| | 7 | +0.7% | +0.8%, 12 of 12 | +0.5%, 9 of 12 | +0.4%, 11 of 12 | 1 |
| | 11 | +0.2% | +0.9%, 10 of 12 | +0.5%, 10 of 12 | +0.4%, 11 of 12 | 1 |
| A rule: six weeks of stock, in place of the owner | 42 | +9.9% | +2.7%, 7 of 12 | +0.7%, 6 of 12 | −0.9%, 6 of 12 | 0 |
| | 7 | +8.7% | −0.3%, 6 of 12 | +1.1%, 8 of 12 | −2.5%, 5 of 12 | 1 |
| | 11 | +7.4% | +2.4%, 9 of 12 | +1.4%, 6 of 12 | −1.8%, 5 of 12 | 2 |

On seeds 7 and 11 one shop of 12 closes in the control. The owner in that world misses 26.0% of first wishes on seed 42, 31.6% on seed 7 and 24.9% on seed 11 (the middle shop).

**The audits were right on this code.**

- **A higher price is free money.** A quarter on every tag loses no sale and adds a fifth to a quarter of takings to the result in 36 shops of 36. Nobody minds a tag.
- **Never marking down earns more in every shop** on all three seeds.
- **Extra stock costs nothing** unless somebody values the leftover. Valued at what would sell, three times the stock loses a tenth to a sixth of takings. No tool valued it before the scorecard.
- **Cutting staff hours changes no sale.** The hours come off the wage bill and nothing else follows.
- **Wrong records cost under one percent.**
- **A one-line rule does about as well as the owner**, so the owner's skill is not set against anything (register RB-075).

## 2. This lane's line: the same questions

`REBUILT` at `5cf2e6e`, 12 shops, 365 days, seeds 42, 7 and 11. The control's owner misses 24.4% of first wishes on seed 42, 28.6% on seed 7 and 22.6% on seed 11. No shop closes in the first two controls and one closes on seed 11, so that seed's last column starts at 1.

| What was changed | Seed | Units | At cost | 26 weeks | 13 weeks | Sold up | Closed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No markdowns, no offers | 42 | −7.3% | +8.3%, 12 of 12 | +6.8%, 12 of 12 | +6.8%, 12 of 12 | +6.7%, 12 of 12 | 0 |
| | 7 | −10.4% | +10.3%, 12 of 12 | +10.3%, 12 of 12 | +10.0%, 12 of 12 | +8.9%, 12 of 12 | 0 |
| | 11 | −4.5% | +3.8%, 12 of 12 | +3.5%, 11 of 12 | +3.6%, 11 of 12 | +4.2%, 11 of 12 | 1 |
| Every price times 0.8 | 42 | +21.7% | −9.7%, 0 of 12 | −9.3%, 0 of 12 | −9.4%, 0 of 12 | −10.2%, 0 of 12 | 0 |
| | 7 | +11.7% | −13.8%, 0 of 12 | −13.0%, 0 of 12 | −11.4%, 0 of 12 | −11.0%, 0 of 12 | 3 |
| | 11 | +22.1% | −8.4%, 0 of 12 | −7.9%, 0 of 12 | −8.4%, 0 of 12 | −9.4%, 0 of 12 | 1 |
| Every price times 1.25 | 42 | −29.2% | −3.0%, 4 of 12 | −3.6%, 4 of 12 | −3.3%, 4 of 12 | −3.6%, 4 of 12 | 0 |
| | 7 | −21.0% | +1.5%, 7 of 12 | +1.1%, 7 of 12 | +1.1%, 7 of 12 | +1.6%, 8 of 12 | 1 |
| | 11 | −29.9% | −3.8%, 2 of 12 | −3.9%, 2 of 12 | −4.0%, 3 of 12 | −3.6%, 3 of 12 | 1 |
| Opening stock times 1.5, paid for | 42 | +2.2% | −0.4%, 5 of 12 | −1.7%, 4 of 12 | −1.9%, 4 of 12 | −2.4%, 4 of 12 | 1 |
| | 7 | +4.6% | −1.9%, 4 of 12 | −3.3%, 1 of 12 | −3.9%, 1 of 12 | −5.1%, 1 of 12 | 3 |
| | 11 | +2.5% | 0.0%, 6 of 12 | −4.5%, 3 of 12 | −5.2%, 4 of 12 | −6.4%, 2 of 12 | 3 |
| Opening stock times 0.7 | 42 | −0.7% | 0.0%, 6 of 12 | +0.2%, 6 of 12 | +0.3%, 8 of 12 | +0.4%, 9 of 12 | 0 |
| | 7 | −2.0% | 0.0%, 5 of 12 | +0.3%, 7 of 12 | +0.6%, 8 of 12 | +1.2%, 8 of 12 | 0 |
| | 11 | −1.8% | −0.4%, 5 of 12 | +1.3%, 7 of 12 | +1.4%, 7 of 12 | +1.5%, 9 of 12 | 1 |
| Opening stock times 3, paid for | 42 | +4.5% | −4.1%, 5 of 12 | −12.0%, 2 of 12 | −12.7%, 2 of 12 | −13.3%, 2 of 12 | 3 |
| | 7 | −46.7% | −27.8%, 3 of 12 | −21.5%, 1 of 12 | −20.3%, 1 of 12 | −17.8%, 0 of 12 | 7 |
| | 11 | −81.9% | −57.0%, 1 of 12 | −47.3%, 1 of 12 | −45.4%, 1 of 12 | −39.8%, 1 of 12 | 8 |
| The owner hears nothing | 42 | −0.5% | −0.1%, 2 of 12 | −0.1%, 3 of 12 | −0.1%, 4 of 12 | −0.1%, 4 of 12 | 0 |
| | 7 | −0.5% | −0.3%, 3 of 12 | −0.3%, 1 of 12 | −0.2%, 2 of 12 | 0.0%, 4 of 12 | 0 |
| | 11 | +0.3% | +0.1%, 7 of 12 | 0.0%, 4 of 12 | 0.0%, 6 of 12 | 0.0%, 7 of 12 | 1 |
| Staff hours never cut | 42 | 0.0% | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0 |
| | 7 | 0.0% | −0.4%, 0 of 12 | −0.5%, 0 of 12 | −0.4%, 0 of 12 | −0.3%, 0 of 12 | 1 |
| | 11 | 0.0% | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 0.0%, 0 of 12 | 1 |
| Every shop keeps a request book, the owner buys as before | 42 | 0.0% | 0.0%, 4 of 12 | 0.0%, 5 of 12 | 0.0%, 7 of 12 | 0.0%, 7 of 12 | 0 |
| | 7 | 0.0% | 0.0%, 3 of 12 | 0.0%, 3 of 12 | 0.0%, 2 of 12 | 0.0%, 1 of 12 | 0 |
| | 11 | +0.1% | 0.0%, 6 of 12 | 0.0%, 4 of 12 | 0.0%, 5 of 12 | 0.0%, 4 of 12 | 1 |

- **A price is a decision, and its answer differs by shop and by seed.** Cheaper sells a tenth to a fifth more and earns less in 36 shops of 36. A quarter dearer sells a fifth to three tenths fewer: it earns more in 4 shops of 12 on one seed, in 7 or 8 on another and in 2 or 3 on the third.
- **Stock is paid for and can close a shop.** Three times the stock closes 3 shops of 12 on one seed, 7 on another and 8 on the third (one of those 8 closes in the control too). It loses an eighth to a fifth of takings on two seeds once the leftover is valued, and two fifths to a half on seed 11, where the eight close between Feb 17 and Apr 15 (on seed 7 the seven close between Feb 24 and Jun 8). Half again as much loses in 8 to 11 shops of 12 and closes 1 to 3.
- **Never marking down still earns more, in 35 or 36 shops of 36.** This line did not mend it.
- **Staff hours and what the owner hears still change next to nothing.** Never cutting hours costs the wage and brings no sale. An owner who hears nothing loses a tenth to three tenths of a point on two seeds and nothing on the third.

## 3. The joined base

`ishnoor/realism-rebuild` at `7912a77`, the base's own tool (`python -m jambo_ml.simulate.audit.paired`), seed 42, shops 0 to 11, 365 days, the 16 joined settings on. In the control 24.1% of all first wishes are missed and no shop closes. Money here is in points of the shop's sales, and the three counts are the shops that earned more at cost, at 26 weeks and sold up. Seed 7 follows at the end of this section. The checks lane ran seeds 101 and 202 by itself and reads them the same way: no markdowns up in 21 shops of 24, a tenth off every tag up in 3 of 24, three times the stock up in none and 14 closed.

### The price level

| Every tag times | Units | Margin | Earned at cost | At 26 weeks | Sold up | Shops that earned more |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0.8 | +25.4% | −21.8% | −10.5 | −9.7 | −10.0 | 0 / 0 / 0 of 12 |
| 0.9 | +11.1% | −11.5% | −4.7 | −4.0 | −4.3 | 0 / 0 / 0 |
| 1.1 | −16.4% | −7.0% | −2.5 | −2.4 | −1.1 | 2 / 2 / 4 |
| 1.25 | −36.4% | −20.2% | −7.6 | −7.9 | −6.1 | 0 / 1 / 3 |

No price level is a money pump. The drawn tags are close to the best level for most shops, a little higher pays in 2 to 4 of 12, and **a lower level pays in none of these 12 shops** (on seed 7 a tenth off pays in 1 or 2 of 12 once the leftover is valued at 13 weeks or sold up, and the base's own notes give 3 of 24 on seeds 101 and 202). That is one-sided: a shop that is priced too high for its street cannot be found in these 12. The cause is in the rule: of the buyers a lower tag wins only 45 to 75 of 100 are new to the shop, and a dearer tag loses the whole reaction, so every shop's demand has a kink at its own tags (N-80). For one shoe that is one shoe taking sales from the next. For every tag at once nothing in the shop got cheaper beside anything else, and the rule damps the gain all the same.

### The kink, and two tries at taking it away

The second audit ranks this kink first of its findings: a rule under which no shop can be priced too high is a fault whether or not it is a pump. Two mends were built on a branch (`shaurya/mend-price-kink`, on top of the first-evening mend) and measured on the same 12 shops, each against its own control, computed once.

| Every tag times | The base as it is | First try: the share of new buyers both ways | Second try: the kink at each shoe's usual price |
| --- | --- | --- | --- |
| 0.8 | −10.5 / −9.7, 0 / 0 of 12 | −9.8 / −8.3, 0 / 0 | −8.8 / −7.3, 0 / 0 |
| 0.9 | −4.7 / −4.0, 0 / 0 | −3.7 / −3.5, 0 / 0 | −3.0 / −2.9, 0 / 0 |
| 0.95 | not run | not run | −0.5 / −0.9, 1 / 1 |
| 1.05 | not run | not run | +0.8 / +0.8, 9 / 8 |
| 1.1 | −2.5 / −2.4, 2 / 2 | **+2.1 / +1.6, 12 / 11** | +0.3 / −0.6, 6 / 5 |
| 1.25 | −7.6 / −7.9, 0 / 1 | +0.9 / +0.8, 8 / 7 | −3.4 / −4.6, 2 / 2 |

Each cell is the middle shop's change at cost and at 26 weeks, in points of sales, and the shops of 12 that earn more by each.

- **The first try failed its own check.** It read the share of new buyers the same way up and down, so a whole shop reacts by half to three quarters of what one shoe does, both ways. The kink went and the one-sidedness moved: a tenth on every tag earned more in every shop. That is the fault the first audits found, smaller. It is not handed over.
- **The second try moves the kink to each shoe's "usual price", and that is not what this report first said it was.** The rule's own words call it "what such a shoe costs elsewhere". It is the shop's own middle markup times the shoe's cost. So the kink moved from each shop's own tags to each shop's own middle tag, and half of a shop's shoes lie on each side of it by construction. Below it the share of new buyers counts, up as well as down. Above it the whole reaction counts. For a cut on a shoe below the line it is the rule as it was, to the last digit.
- **What the second try gives in whole runs:** no pump either way on seed 42: a fifth off loses in every shop, and a quarter on in 10 of 12 at cost and at 26 weeks (sold up it gains in 5). A twentieth on earns more in 8 or 9 shops of 12 and a tenth in 5 or 6. On seed 7 it is 6 or 7 and 5 or 6. **A lower price pays in 1 shop of 12 on seed 42,** the one at the edge, and in 2 to 4 on seed 7 (a twentieth off: −1.3 / −0.6 / −1.0 points, 3 or 4 shops; a tenth off: −2.2 / −1.9 / −2.4, 2 or 3).
- **Why a lower price so seldom pays: three readings, each run, and none settles it.**
  - *Markdowns stacked on the level* (the reviewer's). With markdowns and offers off, a twentieth off still pays in 1 shop of 12 (−0.9 / −0.7 / −1.2 points) and a twentieth on in 5 to 7 (+0.3 / −0.3 / 0.0). Not the cause.
  - *Stock-outs* (this lane's). Under a rule that keeps six weeks of stock these shops miss 17.7% of first wishes in place of 23.4%. There a twentieth off pays in 1 to 4 shops of 12 (−1.1 / −0.5 / −0.8) and a twentieth on in 4 to 6 (0.0 / −0.8 / −0.2). Both move a little the way the reading says, and neither turns.
  - *A plain sum.* A cut pays only if the pairs it adds outrun the margin it gives up, and that takes a reaction above one over the shop's gross margin. These shops keep 30 to 63% of a sale on seed 42, so the bar is 1.6 to 3.3. A twentieth off brought 0.5 to 2.6 times its own size in pairs, in the middle 1.5: under the bar in 11 shops of 12. That says why most cuts lose. **It does not say which shops gain.** Over three pairs of runs a cut paid in 5 shop-runs and the sum said no to all five; it said yes to 3, and all 3 lost. So it does no better than answering "never" (`price_reaction.py`; pointed out by the checker of these documents). For a rise it names 11 shops of 12 on seed 42, against 9 for a constant answer, and 6 of 12 on seed 7.
  - What the code says: a shop's elasticity is drawn between 1.4 and 3.5 with no tie to that shop's margin (N-73), so nothing puts a shop at its best price or away from it. On the base as it is, a cut on every tag gets 0.45 to 0.75 of that elasticity, and the checker counted that product under the shop's own bar in 24 shops of 24. On the base, then, the draws alone make a small cut lose. With the mend about half the shoes get the whole reaction, and the runs above are with the mend.
  - By the rule alone and with every wish served the count came out the other way round (N-93), so no count by the rule alone is quoted.
- **The control hardly moves** (+0.1 to +0.2 points against the mended first evening), and never marking down still earns more in 11 shops of 12 (+2.1 / +0.8).

**The second try on seed 7,** each run against the mend's own control there (32.8% of first wishes missed, 2 shops closed), in points of sales at cost / at 26 weeks / sold up, and the shops of 12 that earn more:

| Every tag times | Units | Earned | Shops that earn more |
| --- | ---: | --- | --- |
| 0.8 | +17.8% | −9.4 / −6.6 / −6.9 | 2 / 2 / 2 |
| 0.9 | +11.9% | −2.2 / −1.9 / −2.4 | 2 / 3 / 2 |
| 0.95 | +5.5% | −1.3 / −0.6 / −1.0 | 3 / 4 / 3 |
| 1.05 | −5.2% | +0.4 / +0.2 / +0.2 | 7 / 6 / 7 |
| 1.1 | −13.7% | −0.3 / −0.9 / −0.5 | 6 / 5 / 5 |
| 1.25 | −28.5% | −0.8 / −2.0 / −0.9 | 6 / 4 / 4 |
| No markdowns | −5.2% | +5.0 / +3.5 / +2.8 | 12 / 10 / 10 |

The picture is seed 42's: no level is a pump, a small rise is about even, a cut pays in 2 to 4 shops, and never marking down still wins.

**A review by an agent that built none of it took the second try apart** (`09-review-of-the-price-mend.md`). Its two main findings were checked by this lane and hold:

- **The audit's first fault is not closed.** A shop drawn at seven times its cost reacts exactly as one drawn at 1.4 times, because the line is its own middle. A shop that is too dear as a whole still cannot be found out.
- **The mend opens a new plan: put every tag at the shop's middle markup times cost.** By the rule alone that raises the gross margin in 12 shops of 12 on both seeds, by 1 to 14 points of sales, where before the mend it helped in 6 and in 3 (N-97). In whole runs of seed 42's 12 shops for a year (`flat_markup.py`, a diagnostic that sets no option), each against its own control:

  | Code | Units | Sales | Earned at cost | 26 weeks | Sold up | Shops that earn more |
  | --- | --- | --- | --- | --- | --- | --- |
  | With the second mend (`2cd887d`) | +0.8% | +3.6% | +3.4 points of sales | +3.5 | +3.3 | 12 of 12 on every valuation |
  | Before it (`e8b171b`) | −4.0% | −0.9% | +1.2 | +0.9 | +1.0 | 8 of 12 on every valuation |
  | With the mend, only half way to the middle markup | −0.5% | +2.1% | +2.6 | +2.8 | +2.7 | 11 of 12 on every valuation |
  | With the mend, seed 7 | +0.7% | +4.3% | +2.7 | +2.5 | +2.0 | 11 / 11 / 12 of 12 |
  | Before it (`e8b171b`), seed 7 | −3.3% | −1.8% | −0.6 | −0.7 | −0.9 | 4 of 12 on every valuation |
  | The base as it is (`7912a77`), seed 42 | −4.8% | −1.2% | +1.1 | +0.6 | +1.2 | 8 / 7 / 8 of 12 |
  | The base as it is, seed 7 | −3.2% | −2.2% | −0.4 | −0.5 | −0.5 | 4 of 12 on every valuation |
  | The base as it is, seed 11 | −5.8% | −3.0% | −0.3 | −1.1 | +0.2 | 6 / 4 / 7 of 12 |

  **So the plan is two-sided on the base and one-sided with the mend.** On the base it earns more in 7 or 8 shops of 12 on seed 42, in 4 of 12 on seed 7 and in 4 to 7 of 12 on seed 11, and less in the rest. With the mend it earns more in 11 or 12 of 12 on both. An earlier version of this page, written from seed 42 alone, said the base already had a mild form of the plan. Seed 7 says it has not.
- It also found that a shoe which crosses the line upward keeps a part of the old share, that three planted mistakes survive the mend's tests, and that a rise by a brand's price list and the same rise by the owner are treated by two rules (N-98).

**So the branch is not to be joined as it is,** and this lane said so on issue #1. The mend that would close the fault is a usual price that comes from outside the shop. That is a new rule. And whether a typical shop sits under or over its best price is not something a rule can settle: it rests on how elastic a whole shop is, which nobody measured for shops like these. Two secondary sources put clothing as a whole near −0.7 and single items near −1.9 (evidence R6-068, R6-069).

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
| Before the mend: markdowns, then none (the row above) | −18.8 | −5.9% | +24.5% | +3.6 | +1.7 | +1.9 | 11 / 11 / 11 |
| After the mend: markdowns, then none | −15.7 | −5.3% | +20.1% | +2.3 | +1.2 | +1.2 | 11 / 11 / 11 |
| After the mend: markdowns and offers, then none | −19.1 | −5.8% | +21.4% | +2.5 | +1.4 | +1.2 | 11 / 11 / 11 |

**The mend is worth about one point of sales to the middle shop, and never marking down still earns more in 11 shops of 12,** by 1.2 to 2.3 points where it was 1.7 to 3.6. With markdowns switched off the mended code gives the same rows as the base, field for field in every shop, so the mend moves nothing else.

**On seed 7 the mend does less.** The base as it is, then with the mend: 1.4 points fewer units sold at a cut, the same units in the middle shop, and +0.5 / +0.4 / +0.4 points earned. Six shops of 12 earn more, two less, and four are unchanged to the cent. Never marking down was not run on the mended code on seed 7.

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

**So the open question is what a cleared pair is worth, more than when an owner cuts.** Here it is worth little: a bank below zero costs nothing and a balance earns nothing, so freed money is worth something only to a shop that has run dry (N-01); no shelf is too full to take a better seller; and what is left unsold at the end is counted at its cost or at a part of it. A real shop clears for money, for room and because the goods grow old. Until at least one of those bites, "never mark down" is the right answer to this world and a wrong one about shops. The second audit (`07-second-audit.md`) found the same from another side: with every buyer of a cheaper shoe counted as new, never marking down wins in 4 shops of 7 where it had won in 7 of 7.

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

The directions are those of seed 42: a lower price pays in no shop at cost or at 26 weeks (a tenth off pays in 1 at 13 weeks and in 2 sold up), a higher one in a few, and never marking down in 10 of 12 (unmended code). Two shops close in the control. A third, which takes 597,000 Canadian dollars, stays open in the control and closes under each of the four price levels, the lower ones too, and a fourth closes under the two largest changes.

### Seed 11

A third seed, run on Jan 1 because three readings made from seed 42 alone had failed on seed 7. The same base (`7912a77`), 12 shops, 365 days, each run against this seed's control and computed once. The control misses 28.7% of all first wishes. Two shops close in it, after 106 and 319 days, with 55,000 and 84,000 Canadian dollars taken by then. Only the second is a small shop: the first takes 396,000 in a year in which it stays open. Seven shops of 12 lose money with the stock at cost and nine once the leftover is valued at 26 weeks.

| What was changed | Units | First wishes missed, points | Earned at cost / at 26 weeks / sold up | Shops that earned more | Shops closed |
| --- | ---: | ---: | --- | --- | ---: |
| Every tag times 0.8 | +22.2% | +4.6 | −9.0 / −6.7 / −8.0 | 1 / 1 / 1 of 12 | 2 |
| Times 0.9 | +12.1% | +1.1 | −3.2 / −2.8 / −3.4 | 3 / 2 / 2 | 2 |
| Times 1.1 | −16.0% | −1.6 | −0.7 / −1.3 / −0.2 | 5 / 5 / 6 | 2 |
| Times 1.25 | −35.7% | −3.7 | −6.6 / −8.0 / −4.8 | 3 / 3 / 5 | 3 |
| No markdowns and no offers | −8.8% | +1.4 | +2.8 / +0.5 / +0.5 | 9 / 7 / 8 | 2 |
| No markdowns, offers kept | −6.6% | +1.5 | +2.4 / +0.5 / +0.8 | 9 / 7 / 8 | 2 |
| Every tag at the shop's middle markup | −5.8% | −0.2 | −0.3 / −1.1 / +0.2 | 6 / 4 / 7 | 2 |
| A rule that keeps six weeks of stock, in place of the owner | +4.1% | −9.8 | +7.0 / +3.4 / −3.6 | 8 / 7 / 5 | 2 |
| A rule that buys what sold last month | −23.8% | +11.9 | −1.8 / +3.8 / +7.9 | 5 / 8 / 8 | 2 |
| No supplier credit | −0.4% | +0.5 | 0.0 / 0.0 / +0.4 | 5 / 5 / 6 | 2 |
| The owner takes no pay, the same first day's money (see the next section) | 0.0% | 0.0 | 0.0 / 0.0 / 0.0 | 1 / 1 / 2 | 2 |

What the third seed changes, and what it leaves:

- **A lower price still pays almost nowhere.** A fifth off earns more in 1 shop of 12 and a tenth off in 2 or 3. Over three seeds a tenth off pays in 0 to 3 shops of 12. A tenth on pays in 5 or 6 of 12 here, where it was 2 to 4 on the other two seeds, and the middle shop still loses 0.2 to 1.3 points by it.
- **Never marking down wins in fewer shops here, and by less in the middle one.** It earns more in 9 shops of 12 at cost and in 7 or 8 once the leftover is valued, and the middle shop's gain is half a point then (2.8 points at cost). On seeds 42 and 7 it was 10 to 12 shops and 1.7 to 4.8 points. All shops together gain as much as before: 6.5 points at 26 weeks here, 4.8 on seed 42 and 7.1 on seed 7. So over three seeds the count is 7 to 12 of 12. The direction holds and the size does not: "10 to 12 of 12" in earlier versions of this report was two seeds' answer.
- **The flat-markup plan is two-sided a third time** on the base: 4 to 7 shops of 12, and the middle shop within about a point of nothing.
- **The six-week rule gains at cost and at 26 weeks,** as on the other two seeds. Sold up, the middle shop is 3.6 points behind here, where on the other two it was even. All shops together are ahead by 17.6, and by 4.0 without the one large shop named below, so "behind" is the middle shop and not the seed.
- **The rule that buys less beats the owner on two seeds of three once the leftover is valued, by a count of shops.** At cost it loses here (−1.8, 5 of 12). Here it misses 44.3% of first wishes where the owner misses 28.7%, sells a quarter fewer pairs, places 77% fewer orders, and earns 3.8 points more at 26 weeks and 7.9 more sold up, in 8 shops of 12. One shop that takes 1.16 million Canadian dollars ends 67% of its sales below zero at 26 weeks under its owner, and either rule wins back 54 to 72 points of that. Without that one shop all others together lose half a point by the rule at 26 weeks, where with it they gain 11.3. Section 4d has the rows.
- **The shops that close are mostly small, and not all of them.** The same two close in 9 and 11 of this seed's first 12 runs. A third closes under a quarter on every tag and under the six-week rule, and another under the last-month rule. By the year's sales those two rank 6th and 8th smallest of 12. They start the year with 17,000 and 12,000 dollars in the bank, 9% and 3% of what they take in a year.

### One thing switched off at a time, and three pairs

The brief asks that price, staffing, record errors, counting, order frequency, the owner's pay and supplier payments be tested one at a time and together. Seeds 42 and 7, 12 shops, 365 days on the base as it is (`7912a77`), each run against its seed's control and computed once (the pay and supplier-credit rows have a third seed, 11). Earned is in points of the control's sales at cost / at 26 weeks / sold up, for the middle shop, and then the shops of 12 that earn more.

| What was changed | Seed | Units | First wishes missed, points | Earned | Shops that earn more | Orders |
| --- | --- | ---: | ---: | --- | --- | ---: |
| Stock is never counted (and no wrong boxes, which the base ties to counting) | 42 | +0.1% | +0.1 | 0.0 / 0.0 / −0.2 | 6 / 6 / 4 | −0.3% |
|  | 7 | +0.1% | +0.2 | −0.4 / −0.1 / −0.3 | 4 / 5 / 3 | −0.3% |
| No record errors: receipts, rings, boxes | 42 | +0.5% | −0.7 | +0.1 / +0.1 / −0.1 | 6 / 7 / 4 | 0.0% |
|  | 7 | +0.3% | −0.2 | −0.1 / +0.1 / 0.0 | 6 / 7 / 6 | −0.4% |
| Neither counts nor errors | 42 | +0.7% | −0.7 | 0.0 / +0.1 / −0.1 | 7 / 6 / 5 | +0.1% |
|  | 7 | 0.0% | −0.1 | 0.0 / +0.1 / −0.2 | 6 / 7 / 4 | +0.5% |
| Orders on any day, not on the owner's order days | 42 | +0.2% | −1.8 | −0.1 / −0.7 / −0.9 | 5 / 3 / 4 | +60.6% |
|  | 7 | +2.2% | −2.3 | 0.0 / 0.0 / −0.1 | 4 / 5 / 3 | +49.4% |
| The supplier is never out | 42 | +2.1% | −2.2 | −0.1 / −0.7 / −0.6 | 5 / 5 / 4 | −3.3% |
|  | 7 | +1.7% | −1.5 | −0.9 / −0.5 / −0.7 | 4 / 5 / 3 | −3.2% |
| No supplier credit | 42 | 0.0% | 0.0 | 0.0 / 0.0 / 0.0 | 2 / 2 / 2 | 0.0% |
|  | 7 | −5.2% | +3.4 | 0.0 / +0.3 / +1.0 | 3 / 6 / 7 | −5.4% |
|  | 11 | −0.4% | +0.5 | 0.0 / 0.0 / +0.4 | 5 / 5 / 6 | −0.4% |
| The pay rule switched off (`owner_pay=false`): no pay, **and another first day's money** (see below) | 42 | 0.0% | 0.0 | 0.0 / 0.0 / 0.0 | 4 / 3 / 3 | 0.0% |
|  | 7 | +16.8% | −13.3 | +0.2 / −5.2 / −8.9 | 6 / 2 / 1 | +46.0% |
|  | 11 | +0.9% | −0.8 | 0.0 / 0.0 / 0.0 | 5 / 2 / 2 | +1.6% |
| The owner takes no pay, the same first day's money (`pay_only.py`, a diagnostic) | 42 | 0.0% | 0.0 | 0.0 / 0.0 / 0.0 | 1 / 1 / 1 | 0.0% |
|  | 7 | +1.6% | −1.9 | −0.1 / −1.1 / −2.6 | 1 / 1 / 0 | +7.9% |
|  | 11 | 0.0% | 0.0 | 0.0 / 0.0 / 0.0 | 1 / 1 / 2 | 0.0% |
| The pay kept, the older first day's money (`pay_only.py fuller`) | 42 | 0.0% | 0.0 | 0.0 / 0.0 / 0.0 | 2 / 1 / 1 | 0.0% |
|  | 7 | +1.2% | −2.2 | 0.0 / 0.0 / −0.3 | 5 / 2 / 1 | +3.8% |
|  | 11 | +0.1% | 0.0 | 0.0 / 0.0 / 0.0 | 5 / 2 / 2 | +0.5% |
| The pay rule off and no supplier credit | 42 | 0.0% | 0.0 | 0.0 / 0.0 / 0.0 | 5 / 4 / 4 | 0.0% |
|  | 7 | +13.9% | −13.3 | +0.1 / −5.2 / −8.9 | 6 / 2 / 1 | +40.0% |
| Staff hours are never cut | 42 | 0.0% | 0.0 | 0.0 / 0.0 / 0.0 | 0 / 0 / 0 | 0.0% |
|  | 7 | −0.4% | 0.0 | −0.8 / −0.6 / −0.5 | 1 / 1 / 2 | −0.7% |
| No floor-staff rule: everybody is served at once | 42 | +1.9% | +0.2 | +1.3 / +1.2 / +1.1 | 10 / 10 / 8 | +0.4% |
|  | 7 | +0.7% | +0.2 | +0.3 / +0.3 / +0.3 | 7 / 8 / 8 | +0.5% |
| *Alone:* every tag times 1.1 | 42 | −16.4% | −0.9 | −2.5 / −2.4 / −1.1 | 2 / 2 / 4 | −4.0% |
|  | 7 | −13.4% | −2.2 | −1.9 / −2.5 / −0.7 | 4 / 3 / 4 | −5.0% |
| *Alone:* no markdowns | 42 | −5.9% | +0.8 | +3.6 / +1.7 / +2.0 | 11 / 11 / 12 | −1.1% |
|  | 7 | −4.5% | 0.0 | +5.8 / +4.3 / +3.0 | 10 / 10 / 10 | +6.1% |
| *Alone:* a rule that keeps six weeks of stock | 42 | +6.3% | −9.2 | +4.7 / +4.9 / +0.1 | 9 / 7 / 6 | +138.1% |
|  | 7 | +9.3% | −11.9 | +7.5 / +5.2 / 0.0 | 9 / 8 / 6 | +108.8% |
| Tags times 1.1 and no markdowns | 42 | −26.3% | −0.1 | +0.2 / −0.8 / +0.2 | 8 / 4 / 8 | −5.4% |
|  | 7 | −21.4% | −1.6 | +4.9 / +2.0 / +1.9 | 10 / 8 / 8 | −3.7% |
| The six-week rule and no markdowns | 42 | +1.3% | −9.1 | +5.5 / +5.7 / +3.5 | 12 / 8 / 8 | +124.4% |
|  | 7 | +7.0% | −11.2 | +8.6 / +7.7 / +2.2 | 11 / 10 / 7 | +110.1% |
| The six-week rule and tags times 1.1 | 42 | −14.3% | −11.6 | +2.5 / −1.7 / −3.0 | 8 / 5 / 5 | +106.6% |
|  | 7 | −5.9% | −14.3 | +6.0 / +1.2 / 0.0 | 9 / 8 / 6 | +80.5% |

What this says, on two seeds (three for the pay and supplier credit):

- **Counting and record errors are worth nothing that a scorecard can see.** Never counting moves the middle shop by 0.4 of a point at most, and taking every record error away wins back 0.2 to 0.7 of a point of first wishes and no money. Section 7 found one miss in six behind a record that shows stock, so the misses are there, and they do not cost. Any advice about counting has nothing to be measured against in this world (register RB-031, RB-033: the audits found the same).
- **A supplier that is never out saves 1.5 to 2.2 points of first wishes and no money.** Ordering on any day means half as many orders again and 2 points fewer misses, for no gain.
- **The owner's pay and the first day's money, one at a time.** Switching `owner_pay` off does two things at once: nobody is paid, and the first day's money is worked out by the older rules in the place of the owner's cushion (a wiring decision of Dec 29, in `docs/DECISIONS.md`, which this section overlooked). That is more money on the first day in 7, 12 and 9 shops of 12 on seeds 42, 7 and 11: 1.2, 3.8 and 2.4 times as much in the middle shop, and 12 to 21 times as much in the five small shops that close in most runs. A diagnostic changes each alone (`scripts/realism_rebuild/pay_only.py`; with nothing changed it gives seed 11's control rows byte for byte). Each run against its seed's control, computed once:

  | Seed | What was changed | Pairs sold, middle shop | All shops together | Earned, middle shop (cost / 26 weeks / sold up) | Shops that earn more, less at 26 weeks | Shops whose pairs change | Closed | The owners took |
  | --- | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
  | 42 | Nothing (the control) | | | | | | 0 | 1.02 million |
  |  | The pay stopped | 0.0% | +0.9% | 0.0 / 0.0 / 0.0 | 1, 2 | 3 | 1 | 0 |
  |  | The older first day's money, pay kept | 0.0% | +0.2% | 0.0 / 0.0 / 0.0 | 1, 1 | 2 | 0 | 1.25 million |
  |  | Both (`owner_pay=false`) | 0.0% | +1.1% | 0.0 / 0.0 / 0.0 | 3, 2 | 5 | 0 | 0 |
  | 7 | Nothing | | | | | | 2 | 615,000 |
  |  | The pay stopped | +1.6% | +1.8% | −0.1 / −1.1 / −2.6 | 1, 6 | 7 | 2 | 0 |
  |  | The older first day's money, pay kept | +1.2% | +8.1% | 0.0 / 0.0 / −0.3 | 2, 5 | 7 | 0 | 1.19 million |
  |  | Both | +16.8% | +9.3% | +0.2 / −5.2 / −8.9 | 2, 8 | 10 | 0 | 0 |
  | 11 | Nothing | | | | | | 2 | 502,000 |
  |  | The pay stopped | 0.0% | +1.1% | 0.0 / 0.0 / 0.0 | 1, 4 | 5 | 2 | 0 |
  |  | The older first day's money, pay kept | +0.1% | +4.6% | 0.0 / 0.0 / 0.0 | 2, 4 | 6 | 0 | 1.33 million |
  |  | Both | +0.9% | +6.4% | 0.0 / 0.0 / 0.0 | 2, 5 | 7 | 0 | 0 |

  - **The two changes move partly different shops.** On seed 7 three shops move only with the pay stopped, three only with the fuller bank, and four with either. On seed 11 it is one, two and four; on seed 42 two, one and one. (An earlier version said "different shops", which fits no seed.)
  - **So the middle-shop figure of the switched-off run, +16.8% pairs on seed 7, is not the effect of either change.** 10 of 12 shops move, where 7 move under each alone. And the two work together: if every shop kept the larger of its two single moves, the middle would be +12.9%. The middle figures of the single changes (+1.6% and +1.2%) say little either, since 5 shops of 12 do not move and the others move by −0.2% to +104%. By all shops together the fuller banks carry most of it, +8.1% of +9.3%.
  - **A fuller bank on the first day keeps all four shops open that close in their controls** (seeds 7 and 11). **Stopping the pay was a test in only two of them:** the other two owners took nothing in the control. Neither of the two was saved, and both lasted longer, by 16 and 35 days.
  - **Over two years it is the other way round, so the point above is a one-year finding.** The third cloud Claude's 16 shops (the first four of seeds 42, 7, 101 and 606, `REBUILT`, on `b55f44eb`), run again in four versions, computed once (`pay_two_years.py`, rows in `rows/two-years-b55f44eb-pay.jsonl`):

  | 16 shops, 728 days | Closed | Closing shops of the control that stay open |
  | --- | ---: | ---: |
  | As it is | 7 | |
  | Both (`owner_pay=false`) | 2 | 5 |
  | Only the pay stopped | 3 | 4 |
  | Only the first day's money changed | 5 | 2 |

    Their 7 and 2 came out again. Two of the seven owners took nothing in the control, so stopping the pay is a test in five shops: four stay open and the fifth closes five months later. Changing only the first day's money keeps one of those four open, and one shop whose owner took nothing. **Open is not healthy:** as it is, all seven lose money before any pay. Kept open without pay, two of the four earn a little with the stock at cost and two lose, all four lose at 26 weeks, and one has 21 dollars in the bank on the last day. 7 of 16 and one computation: a difference of one or two closings says nothing.
  - **"Only the pay" is not quite only the pay.** An owner with no pay cannot cut it when money is short, and goes on to the next step of a rescue (`assembly_back_office.py`, the steps passed over). That is probably why seed 42's edge shop, whose owner took nothing anyway, sells more at a discount in this run and closes. Read in the code, not tested.
  - **Whether staying open pays those four shops turns on what the stock is worth.** They sell 1.4 to 6.9 times the pairs. Against the control they end 9 to 206 points better with the stock at cost, 5 to 169 worse at 26 weeks and 12 to 278 worse sold up. A closed shop's stock always counts as sold up, so the last is the like-for-like one. The sizes are blown up, for they are in points of the sales of a year cut short.
  - **With a fuller bank and the pay kept, a part goes home and a part stays in the bank.** The owners take 227,000, 571,000 and 827,000 more on seeds 42, 7 and 11, and the banks hold 2.44 million, 1.28 million and 532,000 more at the year's end, most of it in one shop a seed on 42 and 7.
  - **Most shops that either change moves earn less at 26 weeks** (22 of 30 over the three seeds). At cost it depends on the change: with the fuller bank 12 earn more and 3 less, with the pay stopped 3 more and 12 less.
  - **Two earlier versions of this point were wrong.** The first said that on seed 7 the pay left in means 17% more pairs sold and no closures; that run changed both things. The second, written an hour later, said the 17% belonged to the fuller banks. That was a subtraction of middle-shop figures, which this report had itself warned against a few lines below.
- **Supplier credit:** without it seed 42 changes in 2 shops of 12. Seed 7's shops sell 5% fewer pairs and a third shop closes. On seed 11 the pairs bought fall in 9 shops, by 8.8% in the middle one of the nine, and the middle result moves only sold up (+0.4).
- **How often money runs out differs by seed:** the year's lowest balance is within 500 dollars of zero in 2 shops of 12 on seed 42, in 9 on seed 7 and in 7 on seed 11. A first version of this section, written from seed 42 alone, said "money to spare has no use here" (N-01).
- **Staff hours:** on seed 42 they are cut in 3 shops of 12; in two the cut saves 1.4 and 0.1 points, and the third is the shop at the edge, which closes without it. On seed 7 nine shops are touched, and never cutting costs the middle shop 0.5 to 0.8 of a point. The floor-staff rule costs the middle shop 1.3 points on seed 42 and 0.3 on seed 7, and 7 to 10 shops of 12 earn more without it, which fits the wiring lane's finding that sending staff home pays.
- **The pairs fall short of the sum of their parts.** Shop by shop, what a pair earns less what its two changes earn alone is −0.2 to −3.0 points in the middle shop, on both seeds, for all three pairs and at every valuation, and it is more than a point either way in half to nine tenths of the shops (from −12 to +13). The middle-shop figures in the table hide this. On seed 42 no markdowns with the six-week rule shows 3.5 points sold up beside 2.0 and 0.1, which looks like more than the sum; shop by shop it is 0.9 less. A first version of this section read it from the table and got it the wrong way round. So a result for one setting does not carry over to a world where another setting differs, and that goes for every single-setting table in this report.
- On seed 42 the one shop at the edge closes in 8 of these 16 runs (N-82; an earlier version said 7). On seed 7 two shops close in the control and in most of these runs; none closes with the pay rule switched off, which gives those two about 15 times the money on the first day. Both still close when only the pay is stopped, and neither closes when only the first day's money is changed. A third closes without supplier credit or with dearer tags.

### How the shops stand

At cost the year's result on seed 42 is between −58% and +17% of sales, about +4% in the middle shop, and 5 shops of 12 lose money. On seed 7 it is between −141% and +24%, about −4% in the middle, and 6 of 12 lose. On seed 11 it is between −255% and +39%, about −6% in the middle, and 7 of 12 lose. All 12 shops together earn 6.9% of their sales on seed 42 and 0.9% on seed 7. Those two sums add US and Canadian dollars as if they were one money, which the paired tool itself never does. By currency it is 7.5% (7 US shops) and 6.5% (5 Canadian) on seed 42, 1.4% (4) and 0.8% (8) on seed 7, and 7.9% (7) and −4.5% (5) on seed 11. The owner's own pay is not in these results: the scorecard counts it as money that only moves.

**Beside what is measured, this is in range on one seed and low on the other.** Books carry stock at cost, so the result at cost is the one to compare. Canadian shoe shops report an operating profit of 10.7% of revenue (2024, R4-010). A survey of US independent shoe shops gave an average net profit of 3.5%, and none for shops in enclosed malls (1999 data, R4-021), and a long-time retailer gives 3 to 7% before interest, tax and depreciation (R4-020). Of the smallest clothing businesses that file as one owner, 38% report a profit (R4-051). So five or six losing shops in twelve is not out of range for the smallest shops, and a pooled 0.9% before the owner is paid is low. None of these sources says how the spread between shops looks, and no range in the simulator was set from them.

With the leftover valued at what 26 weeks would sell, the picture is harsher than any book: 8 shops of 12 are below zero on seed 42 and 10 of 12 on seed 7, and the shops together earn −4.4% and −13.3% of sales (by currency −2.5% US and −6.0% Canadian on seed 42, −1.8% and −16.3% on seed 7, so seed 7's figure is its eight Canadian shops). That is the valuation most of this report's results use. It says the shops hold much that will not sell, which is N-01 again.

**One shop decides every "closed" on this seed.** `store-1` takes 104,000 in the year, loses 60,000 of it and misses half of all first wishes. It stays open in the control and closes in 10 of the 15 changed runs on the base's code, on day 352 in nine of them, whether the change is a higher price, a lower price, no markdowns or an adviser. So a closed shop in these tables says that this shop was at the edge, and nothing about the change.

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

**Seed 7 by depth, at 26 weeks** (the middle shop against the owner, and the shops of 12 that earn more):

| Who decides the refills | 2 weeks | 3 weeks | 4 weeks | 6 weeks | 8 weeks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Benchmark | **+2.2%, 8** | +1.9%, 9 | +1.5%, 9 | +0.9%, 6 | +0.8%, 7 |
| Till and stock record | **+1.7%, 8** | +0.9%, 6 | +0.8%, 6 | −2.4%, 4 | −1.3%, 5 |
| And the request book | **+1.9%, 8** | +0.8%, 6 | +0.1%, 6 | −2.3%, 4 | −1.5%, 5 |
| **Diagnostic only:** told every wish | **+2.8%, 9** | +1.8%, 9 | +1.9%, 7 | +1.0%, 6 | +0.4%, 6 |

**On seed 7 the best depth is two weeks for every rule, where on seed 42 it was three or four.** So the best depth is itself a property of the shops drawn, and a depth chosen on one seed is not a depth. At two weeks the rules do about the same on both seeds: 2.0 to 4.2% on seed 42 and 1.7 to 2.8% on seed 7, in 8 or 9 shops of 12, and at cost on seed 7 they are even with the owner (−0.8 to +0.1%). At eight weeks every rule on both seeds is behind once the leftover is sold up, in 8 or 9 shops of 12. The diagnostic is about a point ahead of the till at two to four weeks on seed 7, and 3.4 and 1.7 points ahead at six and eight. By depth the request book is between 0.7 of a point behind the till and 0.2 ahead on seed 7, and between 0.4 behind and 0.2 ahead on seed 42.

**Seed 11 by depth, at 26 weeks,** a third set of shops that had no part in choosing a depth. Its control misses 22.2% of first wishes and one shop closes in it.

| Who decides the refills | 2 weeks | 3 weeks | 4 weeks | 6 weeks | 8 weeks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Benchmark | +1.9%, 9 | +3.8%, 10 | **+4.7%, 10** | +2.3%, 8 | +1.0%, 6 |
| Till and stock record | **+3.6%, 10** | +2.2%, 8 | +2.1%, 8 | −1.2%, 5 | −2.6%, 5 |
| And the request book | **+3.6%, 10** | +2.3%, 9 | +2.9%, 9 | −1.3%, 4 | −2.7%, 5 |
| **Diagnostic only:** told every wish | +2.2%, 10 | +4.5%, 10 | **+5.2%, 10** | +2.4%, 9 | +4.0%, 7 |

**On seed 11 the depths chosen on seed 42 hold up better than on seed 7:** the benchmark at four weeks gains 4.7% and the two assistants at three weeks 2.2 and 2.3%, in 8 to 10 shops of 12, and at cost every rule at those depths is 1.1 to 1.3% ahead in 8 of 12. Its own best depths are four weeks for the benchmark and the diagnostic and two for the assistants. So over three seeds the best depth is two, three or four weeks and never six or eight; at six and eight weeks the two assistants lose on seeds 7 and 11; and the request book is within 0.8 of a point of the till at every depth on seed 11 too.

What it says, and how far that goes:

1. **The depth matters more than what the rule reads.** Between two and eight weeks one rule moves by 1.7 to 5.5 points of takings. Between the four rules at their best depths the spread is 1.3 points.
2. **The request book adds 0.2 of a point at 26 weeks and takes 0.2 away at 13 weeks.** That is no difference. The rule that reads the book takes the higher of two paces, so a book counts only for a size that sold nothing at all (`06-independent-audit.md`). This says the rule is weak. It does not say a book is worth nothing.
3. **Knowing every wish adds 0.5 of a point over the till,** and it misses more first wishes than the till does (21.4% against 19.7%). The diagnostic is no ceiling: a second wish that nobody speaks never reaches it, and its rule is as plain as the others.
4. **The depths were chosen on seed 42's 12 shops, and the bold column flattered every rule,** as the test on seed 7 shows: 4.5 and 4.7% became 0.9 and 0.8%, and seed 7's own best depth is two weeks. On seed 11 they became 2.2 and 2.3%.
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

First run at six weeks, which section 4a shows to be too deep for the two assistants. Those rows say what a say costs at the wrong depth and are kept for the record. The runs at the chosen depths are below them.

| Who decides the refills, six weeks | Units | At cost | 26 weeks | 13 weeks | Sold up |
| --- | ---: | ---: | ---: | ---: | ---: |
| Till and stock record, obeyed | +16.5% | +4.0%, 8 of 12 | +0.1%, 6 of 12 | 0.0%, 6 of 12 | −1.7%, 3 of 12 |
| The same, and the owner has a say | +15.6% | +4.1%, 8 of 12 | +0.7%, 8 of 12 | −0.2%, 6 of 12 | −1.9%, 4 of 12 |
| With the request book, obeyed | +16.4% | +3.4%, 8 of 12 | +0.3%, 8 of 12 | +0.4%, 7 of 12 | −1.2%, 3 of 12 |
| The same, and the owner has a say | +15.6% | +3.3%, 8 of 12 | +1.5%, 8 of 12 | 0.0%, 6 of 12 | −1.9%, 3 of 12 |
| Diagnostic, obeyed | +17.7% | +4.3%, 10 of 12 | +3.8%, 9 of 12 | +2.3%, 7 of 12 | −0.1%, 6 of 12 |
| The same, and the owner has a say | +14.9% | +3.7%, 10 of 12 | +2.8%, 8 of 12 | +1.6%, 8 of 12 | −1.0%, 5 of 12 |

**At the depths section 4a chose** (seed 42 at three weeks, seed 7 at two; at 26 weeks, the middle shop against the owner alone, and the shops of 12 that earn more):

| Who decides the refills | Seed 42, obeyed | Seed 42, the owner has a say | Seed 7, obeyed | Seed 7, the owner has a say |
| --- | ---: | ---: | ---: | ---: |
| Till and stock record | +4.5%, 8 | +3.6%, 8 | +1.7%, 8 | +0.2%, 6 |
| With the request book | +4.7%, 7 | +3.2%, 8 | +1.9%, 8 | +1.2%, 7 |
| Diagnostic | +5.0%, 8 | +3.9%, 9 | +2.8%, 9 | +0.8%, 6 |

**An owner with a say gives up 0.7 to 2 points of what the obeyed rule gains,** on both seeds and for every rule. On seed 42 the owner with a say sells more pairs and misses fewer first wishes than the obeyed rule (15.6% against 19.7% for the till rule) and still earns less, because where the advice is not taken the owner buys deeper. With a say, the book is a point ahead of the till on seed 7 and 0.4 behind on seed 42, so here too it settles nothing about the book.

### 4d. On the joined base: its own adviser

The base has its own adviser (`world/adviser.py`): it asks for cover of the lead time and 14 days more, in the supplier's packs. Seed 42, 12 shops, 365 days, each adviser obeyed in full (`always_follows`). The control is the base's owner alone.

| Adviser, obeyed | Units | First wishes missed, points | Stock | Dead stock | Earned at cost | At 26 weeks | Sold up | Shops that earned more |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Reads the till (`sales`) | +4.0% | −3.7 | +10.6% | +19.3% | −0.8 | −2.0 | −3.1 | 5 / 2 / 2 of 12 |
| Reads the till and the shop's notes (`notes`) | +4.3% | −4.2 | +9.9% | +17.1% | −0.8 | −2.7 | −3.7 | 5 / 2 / 2 |
| **Diagnostic:** told every miss (`all-requests`) | +4.2% | −3.8 | +10.1% | +11.4% | −1.2 | −1.6 | −2.2 | 5 / 3 / 2 |

**On the base an obeyed adviser sells more, misses less and earns less, in 7 shops of 12 at cost and in 9 or 10 once the leftover is valued, and so does the one that is told everything.** So what loses is the adviser's buying rule and not what it knows: it places three quarters more orders and holds a tenth more stock for 4% more units. Under each of the three one shop closes that stays open under its owner (the shop at the edge of section 3).

**Where the loss comes from** (the `sales` adviser, shop by shop, from the same rows). The margin on goods moves little: up in 7 shops and down in 5, and in the middle shop by a tenth of a point of sales. What the shop pays after that margin goes up in 12 shops of 12, by 0.2 to 4.3 points of sales in the 11 that stay open. That is shipments taken in, freight, and stock that is kept. Divided by the orders the adviser adds it comes to 16 to 130 dollars an order in the ten shops where it adds more than 50 orders, and to 55 in the middle shop. The adviser weighs a pack against the margin of the pairs it would save. It does not know what an order costs, nor on which days the owner orders anyway, and it sends its own. More of what it buys also ends at a markdown (23 of 100 units become 25 in the middle shop). So this is a plain adviser that is wrong for a reason a shop would know, and a world in which it can be wrong. It is not evidence that advice does not pay.

**The same three advisers before an owner who has a say.** The owner starts by taking 25 to 75 of 100 suggestions, an answer stands for 28 days, and trust goes up when a followed suggestion sold and down twice as fast when it did not (`world/adviser.py`, our choices and no measurement).

| Adviser, the owner has a say | Suggestions taken, of 100 (least, middle shop, most) | Units | First wishes missed, points | Dead stock | Earned at cost | At 26 weeks | Sold up | Shops that earned more |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Reads the till (`sales`) | 5, 14, 24 | +0.8% | −0.5 | +6.2% | −0.2 | −0.2 | −0.8 | 4 / 2 / 2 of 12 |
| Reads the till and the shop's notes (`notes`) | 6, 13, 25 | +0.9% | −0.6 | +6.8% | −0.2 | −0.2 | −0.9 | 5 / 4 / 2 |
| **Diagnostic:** told every miss (`all-requests`) | 7, 13, 28 | +1.3% | −1.0 | +3.6% | 0.0 | −0.5 | −0.8 | 6 / 4 / 1 |

Over the year these owners take about one suggestion in eight, and the loss shrinks with it, to a few tenths of a point. **An owner who stops listening to advice that loses is what this world should do with such an adviser.** Whether the trust falls for the right reason has not been looked at: the rule that moves it was mended on Dec 31 and its honest-adviser case has not been measured since.

**Seed 7, the same six runs.** Its control misses 33.7% of all first wishes and two small shops close in every run.

| Adviser | Obeyed: units | Earned at cost / 26 weeks / sold up | Shops that earned more | With a say: taken of 100 (least, middle, most) | Earned | Shops |
| --- | ---: | --- | --- | --- | --- | --- |
| Reads the till | +3.5% | 0.0 / −0.3 / −0.8 | 6 / 5 / 4 of 12 | 7, 14, 42 | +0.1 / 0.0 / −0.3 | 6 / 6 / 4 |
| And the shop's notes | +3.5% | 0.0 / +0.5 / −0.2 | 6 / 7 / 4 | 8, 15, 48 | +0.3 / 0.0 / −0.4 | 8 / 6 / 4 |
| **Diagnostic:** told every miss | +3.2% | +0.4 / +0.1 / −0.7 | 7 / 6 / 4 | 11, 16, 44 | +0.1 / 0.0 / −0.2 | 6 / 6 / 5 |

**On seed 7 following the base's adviser is a coin toss, where on seed 42 it lost in 9 or 10 shops of 12.** It places half as many orders again (+51 to +57%) for 3% more units, as before. So "every adviser loses to the owner" was one seed's answer.

**The brief's plain benchmark on the base:** a rule in place of the owner (`buying_rule`), obeyed to the unit.

| Seed, and the rule in place of the owner | Units | First wishes missed, points | Stock | Orders | Earned at cost | At 26 weeks | At 13 weeks | Sold up | Shops that earned more |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 42: six weeks of stock by the last 28 days (`weeks_of_stock`) | +6.3% | −9.2 | +38.2% | +138% | +4.7 | +4.9 | +3.5 | +0.1 | 9 / 7 / 7 / 6 of 12 |
| 42: what sold last month (`last_month`) | −15.2% | +16.0 | −18.3% | −71% | +0.3 | −7.7 | −8.6 | −7.9 | 6 / 5 / 5 / 5 |
| 7: six weeks of stock | +9.3% | −11.9 | +23.2% | +109% | +7.5 | +5.2 | +4.7 | 0.0 | 9 / 8 / 7 / 6 |
| 7: what sold last month | −18.4% | +7.1 | −12.9% | −66% | +1.4 | +2.4 | +2.7 | +4.2 | 7 / 7 / 8 / 10 |
| 11: six weeks of stock | +4.1% | −9.8 | +16.4% | +57% | +7.0 | +3.4 | +0.5 | −3.6 | 8 / 7 / 6 / 5 |
| 11: what sold last month | −23.8% | +11.9 | −28.0% | −77% | −1.8 | +3.8 | +4.7 | +7.9 | 5 / 8 / 8 / 8 |

**A one-line rule beats the base's owner too,** by about as much as on this lane's line at the same six weeks (+3.5% at 26 weeks in 7 shops of 12, and behind once the leftover is sold up). It holds four tenths more stock, so where the leftover is valued decides: the gain is 4.9 points at 26 weeks and nothing sold up. And it more than doubles the orders and still gains, where the adviser adds three quarters and loses. So what an order costs is not the whole of N-81: the one-line rule also sells half as much again of what the adviser adds.

**On seed 7 both rules beat the owner: the one that buys more and the one that buys less.** They do it in different shops. Buying less earns more in seven shops, all of which take under 330,000 a year and six of which lose money under their owner; it loses in the four largest. Buying to six weeks earns more in eight, and loses 28 points in one. One shop (`store-1000000`) gains 44 points of sales from the six-week rule and closes under the other. So the simulated owner is not simply cautious. In the small shops of this seed a rule that spends less does better, and those shops lose money under their owner: on the base's control the result at 26 weeks is below zero in 8 shops of 12 on seed 42 and in 10 of 12 on seed 7, from −141% of sales to +22%. A benchmark against an owner whose shop cannot live says little about buying.

**Seed 11, run after this was written, points the same way and not by the same shops:** on seed 7 the rule that buys less loses in the four largest shops, on seed 11 it gains in the two largest. Its control loses money at 26 weeks in 9 shops of 12. The rule that buys what sold last month misses 44% of first wishes there and earns more than the owner in 8 shops of 12 once the leftover is valued; the six-week rule earns more in 8 and 7 at cost and at 26 weeks and in 5 sold up. Six shops earn more at 26 weeks under both rules, the one that buys more and the one that buys less, and one of them by 54 and 72 points of its sales. So on two seeds of three a rule that misses 49 and 44% of first wishes earns more than the simulated owner once the leftover is valued, in 7 to 10 shops of 12. That is a statement about this owner and these shops, and it is the strongest reason yet not to quote any figure measured against them (register RB-075).

### The two lines agree on the benchmark, and that is the finding

On Dec 31 this section said that the two lines give opposite answers. With a second seed and the plain benchmark on both, they do not, but they agree less neatly than this section first said. **On the base a rule that keeps six weeks of stock by the last month's sales earns more than the simulated owner, at cost and at 26 weeks, in 7 to 9 shops of 12 on each of three seeds, and no more once the leftover is sold up (even on two seeds, 3.6 points behind on the third).** On this lane's line the same six-week benchmark gains 3.5% at 26 weeks on seed 42 (7 of 12) and 2.3% on seed 11 (8 of 12), and on seed 7 it is even with the owner: −0.4% at cost and +0.9% at 26 weeks, 6 shops of 12 each. (An earlier version gave 1.5% for seed 7. That is the four-week rule.) At two weeks the rule is even at cost and gains 2.0 and 2.2% at 26 weeks on seeds 42 and 7, in 8 of 12. The base's own adviser is what loses on seed 42 and is even on seed 7: a weaker rule than the one-liner, as N-81 says.

Three things stand, and none is about a request record. The simulated owner buys less than a plain rule would, and misses a quarter to a third of first wishes (register RB-075: nobody has set this owner beside a real one). How deep a rule buys moves the result more than what it reads. And the result changes sign with how the leftover is valued. **What a missed-demand record is worth cannot be read from these runs:** the rule that reads the book adds nothing over the till on either seed (0.7 of a point behind to 0.2 ahead, by depth), and section 4a says why that is the rule's doing.

## 5. What changed, what did not, and what is one-sided

**Changed, and shown by a run:**

- A price is a decision. In the audited world a quarter on every tag added a fifth of takings to the result in every shop. On the base no level earns more in more than 6 shops of 12 on three seeds (a tenth on, sold up, on seed 11), and with the second price mend, which is not to be joined, a small rise pays in 5 to 9 and a cut in 1 to 4.
- Stock is paid for and can close a shop. Three times the stock was free and harmless at cost. Now it closes 3 shops of 12 on this line, and 14 of 24 on the base by the checks lane's runs.
- The result of a plan no longer depends on pretending leftover stock is worth what it cost: every table shows four valuations.
- The same change wins in some shops and loses in others for price rises, stock depth and every buying rule.

**Not changed:**

- **Never marking down earns more**, in 7 to 12 shops of 12, in all three worlds and on every seed run. On the base it is 10 to 12 on seeds 42 and 7, and 9 at cost and 7 or 8 once the leftover is valued on seed 11.
- **Cutting staff hours changes no sale** on this line. On the base, sending everybody home earns more in 23 to 26 of the 29 shops that pay wages, under either staff rule (the wiring lane's run of 32 shops on four seeds, issue #1, Jan 1). The second audit found the other side in the largest shops only: of four shops with six or more sellers, three lose when everybody goes home (by 28.2, 5.0 and 4.4%). The wiring lane's rows were not read by this lane.
- **What the owner hears is worth a tenth to three tenths of a percent** on this line on two seeds, and nothing on the third.

**One-sided: only one direction of the decision can come out right.** The brief asks that the same decision succeed in one situation and fail in another. These do not yet:

| Decision | What the runs show | What never happens |
| --- | --- | --- |
| Mark down | Loses in 7 to 12 of 12 over three seeds, and in 11 of 12 with the first evening mended | Seldom: a shop in which markdowns pay. One shop on the base's seed 42 and two on seed 7 earn 2 to 6 points more with markdowns (the checker's count). On seed 11 three shops do at cost and five at 26 weeks, by 0.5 to 4 points. By item they pay on the shoes with over 32 weeks of stock and on no others (section 3). One cause is mended on a branch; what stays is what a cleared pair is worth (N-85) |
| Lower a price | Loses in every shop on this line (36 of 36 at a fifth off). On the base a tenth off loses in 12 of 12 on seed 42 and pays in 1 or 2 of 12 on seed 7 at 13 weeks or sold up; the base's notes give 3 of 24 on two more seeds. With the second price mend (not to be joined): wins in 1 of 12 at a twentieth off on seed 42 and in 3 or 4 on seed 7 | A shop that was priced too high |
| Raise a price | A quarter on wins in 2 to 8 shops of 12 on this line over three seeds. On the base, over three seeds, a tenth on wins in 2 to 6 and a quarter on in 0 to 5. With the second price mend: 8 or 9 at a twentieth, 5 or 6 at a tenth, 2 at a quarter | Not one-sided |
| Follow the base's adviser | Loses in 9 or 10 of 12 on seed 42, even on seed 7 | Not one-sided over two seeds. A plain rule beats the same owner |
| Follow a rule on this line | Wins in 7 to 9 of 12 on seed 42, in 6 to 9 on seed 7 | Not one-sided, but the size rests on an owner nobody measured |
| Schedule more or fewer hours | No effect on this line. On the base, everybody home earns more in 23 to 26 of 29 shops | Seldom: a shop that needs its staff. Three of the four largest in the second audit do |

## 6. Why none of this is a result about Jambo

- **The owner is drawn, not observed.** Every figure in section 4 is a distance from an invented person. On both lines that person loses to a one-line rule, on two seeds, and on the base on a third, where a rule that misses 44% of first wishes also beats them once the leftover is valued. Nobody has set either owner's buying against a real owner's orders (register RB-075).
- **The rules are plain rules.** No forecast, no model, no learning. What a better rule would do is not known from this.
- **Nobody asks for what the shop does not carry** (N-05). The most useful line in a real want book, "you should stock this", cannot be written here.
- **How much is said, passed on and written is assumed.**
- **Two seeds for most tables, three for the audited world and for this line's stress tests, two for the price mend and one for the first-evening mend.** Each is 12 shops, computed once, with no interval. The depths of section 4a were chosen on seed 42 and do not hold on seed 7.
- **Nothing was compared with the reserved real datasets**, and nothing was tuned on them.

## 7. Single histories: what the tables are made of

The brief asks for single histories beside the aggregates. These are from one dataset: four shops of seed 42 for a year, on the base with the first evening mended (`base_sample.py`). Each history is picked by a rule that is named with it, and none by eye. `shop_histories.py` prints them. They read the hidden tables, so they are a look at the world and nothing a model may see. **Four shops and one seed: these are examples, and no rate should be taken from them.**

### A size that was asked for 62 times and sold 6: the owner knew, and the supplier did not deliver

Picked as: the size most often missed, among those with a line in the request book. A women's item in white, size L, cost 56.97, tagged at 109.95, new in the range on Mar 3.

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Jan 2027 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Asked for it first |  |  | 6 | 5 | 11 | 15 | 21 | 2 |  | 1 | 1 |  |  | 62 |
| Got it |  |  | 3 |  |  | 2 |  |  |  |  |  |  |  | 5 |
| Bought another shoe |  |  | 2 | 2 | 3 | 4 | 7 |  |  | 1 |  |  |  | 19 |
| Left with nothing |  |  | 1 | 3 | 8 | 9 | 14 | 2 |  |  | 1 |  |  | 38 |
| Written in the book |  |  | 1 | 1 | 1 |  |  |  |  |  |  |  |  | 3 |
| Sold (all buyers) |  |  | 4 |  |  | 2 |  |  |  |  |  |  |  | 6 |
| Sold at a markdown |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |
| Ordered | 4 |  | 8 |  | 1 | 3 |  |  |  | 21 |  |  |  | 37 |
| Received |  |  | 7 |  | 0 | 1 | 0 |  |  |  |  |  |  | 8 |
| On the record, month's end |  |  | 3 | 0 | 0 | -1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |
| Really there, month's end |  |  | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |

- **Before the season the owner ordered 4.** They came on Mar 7 and Mar 9. The second delivery, one pair, was typed in as four, so the record said 7 with 4 on the shelf. All 4 were sold by Mar 21, and the record went on saying 3 until a recount on Apr 9.
- **The owner ordered again three times.** Eight on Mar 23: nothing was heard until May 12, seven weeks later, when all 8 were cancelled. One on May 29, which came. Three on Jun 17, cancelled on Jul 8. This brand fails to deliver 30 of 100 pairs this shop orders from it in the year (365 of 1,233). In the four shops 8 to 16 of 100 ordered pairs never come.
- **From May to July 47 shoppers asked for it first.** Two got it, 14 bought something else and 31 left with nothing. The request book holds 3 lines for the year's 57 misses.
- **In October the owner ordered 21 for next spring.** The hidden plan already has all 21 cancelled.

What it shows: a miss is not always something the owner did not know. Here the owner knew by March, ordered, and waited. A request record would have changed this year only if it had changed the 4 pairs ordered in January, or the brand they were ordered from. A supplier that is sold out of a size says so in 1 to 5 days (`supplier_stock`). One that cancels for any other reason says nothing until the day the delivery was due (N-94).

### A size the record shows in stock all spring, and no pair was ever there

Picked as: the size most often asked for that never sold a pair. A women's item in navy, size S, tagged at 166.95.

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Jan 2027 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Asked for it first |  | 1 | 1 | 2 | 5 | 10 | 9 | 9 |  |  | 1 | 3 |  | 41 |
| Got it |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |
| Bought another shoe |  | 1 | 1 | 2 | 3 | 5 | 5 | 4 |  |  |  |  |  | 21 |
| Left with nothing |  |  |  |  | 2 | 5 | 4 | 5 |  |  | 1 | 3 |  | 20 |
| Written in the book |  |  |  |  |  | 1 | 2 | 1 |  |  |  |  |  | 4 |
| Sold (all buyers) |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |
| Sold at a markdown |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |
| Ordered |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |
| Received |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |
| On the record, month's end | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |  |
| Really there, month's end | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |

- **The opening record said 3 and the shelf had none.** It stayed that way for seven months, until a recount on Aug 7.
- **41 shoppers asked for it first.** 21 bought something else and 20 left with nothing.
- **No pair was ever ordered.** The record said 3 were there.
- **The request book has 4 lines for it,** from June to August, for a size the record showed in stock.

What it shows: this is the brief's own example, the size the till says is there. A rule that reads the till and the stock record sees a size that does not sell and is in stock, the opposite of the truth. The only trace of the truth in what a shop could see is 4 lines in a book against a record of 3. No adviser on either line sets those two beside each other, and "count this size today" is not an action an adviser can propose (N-95).

### A size that was marked down in March and then bought 108 times at the lower tag

Picked as: the size most bought again while its tag stood lowered for over two weeks. A women's shoe in sand, size 8, cost 18.95, tagged at 66.50.

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Jan 2027 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Asked for it first |  |  | 1 | 1 | 11 | 10 | 17 | 37 | 18 | 2 |  | 2 |  | 99 |
| Got it |  |  | 1 | 1 | 11 | 9 | 16 | 35 | 18 | 2 |  | 2 |  | 95 |
| Bought another shoe |  |  |  |  |  | 1 | 1 | 1 |  |  |  |  |  | 3 |
| Left with nothing |  |  |  |  |  |  |  | 1 |  |  |  |  |  | 1 |
| Written in the book |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |
| Sold (all buyers) |  |  | 2 | 1 | 11 | 11 | 16 | 36 | 18 | 2 |  | 2 |  | 99 |
| Sold at a markdown |  |  | 2 | 1 | 11 | 10 | 16 | 36 | 17 | 2 |  | 2 |  | 97 |
| Ordered |  |  |  |  |  | 20 | 35 | 38 | 14 | 1 |  |  |  | 108 |
| Received |  |  |  |  |  | 10 | 27 | 27 | 25 | 7 |  |  |  | 96 |
| On the record, month's end | 14 | 14 | 12 | 11 | 0 | 0 | 11 | 0 | 7 | 13 | 13 | 11 | 11 |  |
| Really there, month's end | 15 | 15 | 13 | 12 | 0 | 1 | 11 | 0 | 8 | 13 | 13 | 11 | 11 |  |

- **Out of season 11 to 15 pairs stood there and 3 sold in four months.** On Mar 2 the owner cut the tag by 47%, to 35.25.
- **In season the owner bought 108 more pairs,** in twelve orders from Jun 3 to Oct 7, and sold them at the lower tag. Of 99 pairs sold in the year, 97 went at a markdown.
- **The tag went back to the full price at least three times, for 2 to 11 days,** and came down again.
- A pair earns 16.30 over its cost at the lower tag and 47.55 at the full one.

What it shows: the markdown cleared a dozen slow pairs and then stayed on about a hundred fresh ones in the shoe's best months. This is N-86 in one size: an owner who keeps the lower tag when a refill comes (three in ten are drawn so) beside a rule that buys by pace. No retailer would defend it, and it is a part of why never marking down wins in this shop. What these shoppers would have done at the full price cannot be read from one run.

### A size that was cut three times before its best month

Picked as: the size with the most pairs on the record on the day of its first markdown. A men's item in red, size M, cost 26.00, tagged at 55.33.

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Jan 2027 | All |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Asked for it first | 2 | 7 | 6 | 1 | 8 | 6 | 14 | 35 | 4 | 3 | 4 | 1 |  | 91 |
| Got it |  | 4 |  |  | 8 | 6 | 14 | 27 | 1 |  |  |  |  | 60 |
| Bought another shoe | 1 | 1 | 2 | 1 |  |  |  | 3 | 2 | 2 | 2 |  |  | 14 |
| Left with nothing | 1 | 2 | 4 |  |  |  |  | 5 | 1 | 1 | 2 | 1 |  | 17 |
| Written in the book |  |  |  |  |  |  |  |  |  |  |  |  |  | 0 |
| Sold (all buyers) | 1 | 5 |  |  | 9 | 7 | 16 | 35 | 1 |  |  |  |  | 74 |
| Sold at a markdown |  |  |  |  | 6 | 7 | 16 | 35 | 1 |  |  |  |  | 65 |
| Ordered | 5 |  | 62 |  |  |  |  |  |  |  |  | 22 |  | 89 |
| Received |  | 5 |  | 62 |  |  |  |  |  |  |  |  |  | 67 |
| On the record, month's end | 0 | 0 | 0 | 62 | 54 | 49 | 35 | 0 | 0 | 0 | 0 | 0 | 0 |  |
| Really there, month's end | 0 | 0 | 0 | 62 | 53 | 46 | 31 | 0 | 0 | 0 | 0 | 0 | 0 |  |

- **62 pairs were ordered on Mar 10 and came in April,** a month in which one shopper asked for it.
- **The owner cut it on May 26 (20%), Jun 28 (34%) and Aug 1 (48%, to 28.77).**
- **August was its best month: 35 asked and 35 pairs sold, all at 48% off,** 2.77 over cost. The shelf was empty at the end of August, and from September 12 asked and one got it.
- Of 74 pairs sold, 65 went at a markdown.

What it shows: the rule saw 62 pairs and a slow May, and cut ahead of the item's own peak. The deepest cut fell in the month with the most buyers. Whatever the rule knows of a season, it did not hold the price for it (N-84).

### The shop at the edge, month by month

Picked as: the shop with the lowest takings of the four. Dollars.

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Jan 2027 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Takings | 12,473 | 11,571 | 9,878 | 6,530 | 12,920 | 8,771 | 12,097 | 10,069 | 4,049 | 4,150 | 2,604 | 3,071 | 472 |
| Ordered, at cost | 15,058 | 16,850 | 7,076 | 1,099 | 7,397 | 2,407 | 7,272 | 5,657 | 0 | 0 | 0 | 0 | 0 |
| In the bank, month's end | 20,619 | 23,896 | 23,042 | 3,535 | 6,830 | 4,148 | 8,216 | 10,066 | 490 | 34 | 19 | 435 | 182 |
| Lowest in the month | 13,427 | 19,870 | 21,689 | 3,215 | 3,002 | 2,971 | 3,178 | 7,060 | 490 | 11 | −55 | −49 | 10 |
| Owed to suppliers | 2,080 | 8,850 | 23,288 | 3,823 | 6,526 | 4,893 | 3,928 | 13,184 | 7,188 | 4,001 | 6,038 | 9,636 | 9,151 |
| First wishes missed, of 100 | 25 | 46 | 46 | 59 | 54 | 56 | 46 | 62 | 66 | 63 | 64 | 69 | 67 |

- **In April the shop paid its suppliers 28,060 and the bank fell from 23,042 to 3,535.**
- **From September it ordered nothing for four months.** The bank stood under 500, and it owed its suppliers 4,000 to 9,600.
- **Takings fell from about 11,000 a month to about 3,000,** and missed first wishes rose from 25 to 69 of 100.
- **It is open on the last day.** In most of this report's changed runs it closes around day 352.

What it shows: a shop that cannot buy for four months, owes twenty times what it has and opens every morning. Nothing charges for the empty bank (N-01), and the owner neither puts money in nor gives up. This one shop decides the "closed" column of seed 42 (N-82).

### What the misses are made of

The same dataset, every first wish that was not served (`misses_by_record.py`):

| What the record and the shelf said the evening before | Missed | Of 100 misses | Left with nothing |
| --- | ---: | ---: | ---: |
| The record said none, and the shelf was empty | 8,596 | 82.2 | 5,509 |
| The record said there, and the shelf was empty | 1,474 | 14.1 | 835 |
| The record said there, and a pair was there | 326 | 3.1 | 167 |
| The record said none, and a pair was there | 49 | 0.5 | 24 |
| No record the evening before | 11 | 0.1 | 6 |

**One miss in six is for a size the record shows in stock (17.2%), and in one of seven the shelf is in fact empty (14.1%; in the rest a pair was there and was not found).** A rule that reads the stock record cannot see those as a shelf that ran out. In this sample a record stands above zero over an empty shelf in 685 of 3,577 sizes at some time, for 15 days in the middle case and for over 48 days in a quarter of them.

**What the owner had already done about each miss** (the brief: "track what the owner already knew"):

| On the evening before the miss | Missed | Of 100 misses | By shop, of 100 |
| --- | ---: | ---: | --- |
| The record said none, no order was open, and nothing was known to stop one | 4,369 | 41.8 | 30, 80, 37, 51 |
| The record said none, and an order was open, due in over 14 days | 1,908 | 18.2 | 34, 3, 21, 6 |
| The record said a pair was there | 1,800 | 17.2 | 12, 9, 16, 24 |
| The record said none, and an order was due within 14 days | 1,468 | 14.0 | 17, 4, 15, 13 |
| The record said none, and the supplier had said it has none | 555 | 5.3 | 5, 3, 6, 4 |
| The record said none, an order was open, and it would be cancelled | 345 | 3.3 | 2, 1, 4, 2 |

The shops are `store-0`, `store-1`, `store-2` and `store-2000003`. The second is the shop at the edge, which has no money to order with.

- **For 36 of 100 misses an order for that very size was already on its way.** The owner had seen the gap and acted. "Reorder this" has nothing to add there, though "this will come too late, find it elsewhere" might.
- **For 42 of 100 nothing had been done and nothing was known to stand in the way.** These are the misses a reorder suggestion can reach, 30 to 51 of 100 in the three shops that have money. Some of them are out of season, and some wait for the owner's order day.
- **For 17 of 100 the record showed a pair,** which is a reason to count and not to buy (N-95).
- **For 5 of 100 the supplier had already said no.**

So less than half of what a request book could hold is news the owner can act on by ordering. The missed-demand test of section 4 counts all of it alike (N-96). Four shops and one seed: the split is an example, and the shares should not be quoted.

On four days of the year, 26 to 43 of 100 records are wrong among the sizes with a pair on the record or the shelf, and by shop it is 2 to 54. One study of a large US chain found 65 of 100 (R1-001, read as an abstract only, and a chain is not a shop like these). No range was set from it.

### Shortcuts looked for in what a shop can see

The brief asks for tests of row order, time stamps, identifiers and shortcuts that only a generator has. Six probes of the same dataset (`leak_probes.py`). A probe that finds nothing shows only that this one shortcut is not there.

| Probe | What came out |
| --- | --- |
| The observed rows of a shop share one counter. A gap in it would count hidden events | No gap in any of the four shops, over 155,000 to 534,000 rows. The numbers used twice belong to four tables that count from 1 |
| A row that is known before it happened | None, in all 16 observed tables. 359 of 33,483 sales are known later, by up to 44 hours |
| A day's stock record that is written again later | None |
| A style's number against how much it is asked for a day | −0.15 to −0.36 over all styles. Among the styles there from the first day it is +0.01, −0.07 and +0.07 in three shops and −0.21 in the fourth (69 styles). So the number carries the order of launch, which the catalog shows anyway. The base's export already forbids it as a feature |
| A supplier's number against the share of pairs it never sends | +0.18 over 51 suppliers, which cannot be told from none |
| The order of a style's rows in the catalog | The order of their names, and nothing else |

Not probed here: linked copies of one shop across training and test, and anything in an export, which is the checks lane's ground (`simulate/realism/`).

## Still to run

| What | State |
| --- | --- |
| Nothing is queued | |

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

The plain benchmark of section 4d and the price levels of the mend are single calls of the base's paired tool. `J` stands for the 16 joined settings, each `=true` (`base_runs.sh` lists them):

```bash
uv run python -m jambo_ml.simulate.audit.paired run ws-42 $J buying_rule=weeks_of_stock --seed 42 --stores 12 --days 365 --jobs 2
uv run python -m jambo_ml.simulate.audit.paired run up105-42 $J price_level=1.05 --seed 42 --stores 12 --days 365 --jobs 2   # in a checkout of shaurya/mend-price-kink
uv run python /path/to/jambo-sim-rebuild/ml/scripts/realism_rebuild/flat_markup.py uflat-42 42 1 --jobs 3   # the flat-markup plan, same checkout
uv run python scripts/realism_rebuild/price_reaction.py /path/to/checkout/ml/data/audit/paired uj-42 up095-42 0.95   # reads rows
uv run python -m jambo_ml.simulate.audit.paired compare j-42 ws-42
uv run python /path/to/jambo-sim-rebuild/ml/scripts/realism_rebuild/pay_only.py paykept-11 11 nopay --jobs 4   # the owner's pay alone, in a checkout of the base; `same` in place of `nopay` must give j-11, and `fuller` keeps the pay and changes the first day's money
```

Seed 11's runs of section 3 are the same calls with `--seed 11`: `price_level=0.8`, `0.9`, `1.1` and `1.25`, `markdowns=false` with and without `campaigns=false`, `buying_rule=weeks_of_stock` and `last_month`, `owner_pay=false`, `supplier_credit=false`, and `flat_markup.py bflat-11 11 1`.

Section 7, from `ml/` in a checkout of `shaurya/mend-first-evening` (the dataset is about 50 MB):

```bash
uv run python /path/to/base_sample.py 42 4 365 /tmp/four-shops
uv run python /path/to/shop_histories.py /tmp/four-shops/sample-42
uv run python /path/to/misses_by_record.py /tmp/four-shops/sample-42
```
