# Before and after

Written Dec 31, 2026. What the audits found, run again; what the rebuilt rules change; and what they do not. For both founders.

**Read this first.** Every number here is from a simulated world. None says anything about a real shop. "Built" means the code is there and its own tests pass. Nothing here is validated. Most runs are one seed of 12 shops for one year, computed once: the second and third seed are named where they exist.

**Withdrawn after an audit, Dec 31.** An agent that built none of this was set to break it (`06-independent-audit.md`). Three statements of section 3 do not stand and are struck there: that the request book adds nothing, that knowing every wish is worth 2.6% of takings, and that an owner with a say gives up a fifth to a half. The tables themselves are as they were run, with two faults in how they were scored: **card fees (1 to 3% of takings) are in no result, and a shop that closed is scored as if its leftover stock were worth its cost.** Every table of sections 2 and 3 is to be run again once those are mended. Until then read them for direction only.

## How to read the tables

- **The same shops, the same shoppers, one thing changed.** Each row is a run that differs from its control in the one setting named.
- **Money columns** are the change in the middle shop's trading result, as a share of that shop's takings in the control. After the comma: in how many shops of 12 the result went up.
- **Four results, because leftover stock has no one price.** "At cost" values what is on the shelf at the end at what was paid for it. "26 weeks" and "13 weeks" value only what the shop's own demand would take in that time. "Sold up" values none of it. A plan that fills the shelf looks good at cost and bad sold up. (`simulate/scorecard.py`)
- The commands are at the end.

## 1. The audits' findings, run again

The audited settings (`EVERYTHING` at `b289c9c`), 12 shops, 365 days.

| What was changed | Seed | Units | At cost | 26 weeks | Sold up |
| --- | --- | ---: | ---: | ---: | ---: |
| No markdowns, no offers | 42 | −0.2% | +6.3%, 12 of 12 | +5.4%, 12 of 12 | +5.3%, 12 of 12 |
| | 7 | +1.8% | +11.3%, 12 of 12 | +10.8%, 12 of 12 | +7.3%, 12 of 12 |
| Staff hours never cut | 42 | 0.0% | 0.0% | 0.0% | 0.0% |
| | 7 | 0.0% | −0.3%, 1 of 12 | −0.3%, 1 of 12 | −0.2%, 1 of 12 |
| Three times the opening stock, for nothing | 42 | +6.5% | +0.3%, 7 of 12 | −10.0%, 2 of 12 | −12.1%, 2 of 12 |
| | 7 | +17.9% | −0.5%, 4 of 12 | −12.0%, 1 of 12 | −17.6%, 1 of 12 |
| No record errors | 42 | +0.2% | +0.8%, 10 of 12 | +0.1%, 9 of 12 | 0.0%, 7 of 12 |
| | 7 | +0.7% | +0.7%, 12 of 12 | +0.4%, 9 of 12 | +0.5%, 11 of 12 |
| A rule: six weeks of stock, in place of the owner | 42 | +9.9% | +3.0%, 7 of 12 | +1.5%, 7 of 12 | −0.8%, 6 of 12 |
| | 7 | +8.7% | −0.9%, 5 of 12 | +1.8%, 7 of 12 | −1.1%, 6 of 12 |

**The audits were right on this code.** Never marking down is better in every shop on both seeds. Cutting hours does nothing. Extra stock costs nothing unless somebody values the leftover, and no tool did until the scorecard. Wrong records cost next to nothing.

## 2. The same questions in the rebuilt world

`REBUILT` on `shaurya/realism-rebuild` at `15f8814`: the audited settings and five more (the price moves shoppers, the owner hears some of what was asked for, extra stock is paid for, an owner who does not always follow advice, returns on the scale of a shop). Seed 42, 12 shops, 365 days. **Seeds 7 and 11 are running and are not in this table.**

| What was changed | Units | At cost | 26 weeks | 13 weeks | Sold up | Closed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No markdowns, no offers | −13.4% | +5.0%, 11 of 12 | +2.4%, 11 of 12 | +2.8%, 11 of 12 | +3.7%, 11 of 12 | 0 |
| Prices times 0.8 | +39.6% | −3.0%, 2 of 12 | −3.1%, 3 of 12 | −3.0%, 3 of 12 | −3.6%, 2 of 12 | 0 |
| Prices times 1.25 | −32.4% | −3.6%, 5 of 12 | −4.3%, 3 of 12 | −4.2%, 3 of 12 | −3.0%, 4 of 12 | 0 |
| Opening stock times 1.5, paid for | +3.9% | +0.8%, 8 of 12 | −1.4%, 4 of 12 | −1.6%, 4 of 12 | −2.0%, 4 of 12 | 1 |
| Opening stock times 0.7 | −0.3% | +0.2%, 9 of 12 | +1.0%, 9 of 12 | +1.0%, 8 of 12 | +1.1%, 8 of 12 | 0 |
| Opening stock times 3, paid for | +5.8% | +2.3%, 8 of 12 | −7.8%, 4 of 12 | −8.3%, 3 of 12 | −9.3%, 2 of 12 | 3 |
| The owner hears nothing | −0.2% | −0.1%, 2 of 12 | −0.1%, 4 of 12 | −0.1%, 4 of 12 | −0.1%, 5 of 12 | 0 |
| Staff hours never cut | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0 |

### What changed

- **A price is a decision now.** Cheaper sells 40% more and earns less in most shops. Dearer sells a third less and earns less in most shops. In two to five shops of 12 each of them earns more. Before, nobody minded a tag at all.
- **Stock is no longer free.** Three times the stock, paid for, closes 3 shops of 12 and puts 6 below zero at the bank on some evening. Valued at what would sell, it loses 8 to 9% of takings. Half again as much stock loses in 8 shops of 12 once the leftover is valued. Opening with less is slightly better in 8 or 9 of 12: the shops as drawn open with a little too much.
- **The same change wins in one shop and loses in another** in every row but the last.

### What did not change

- **Never marking down still earns more, in 11 shops of 12.** By less than before: at 26 weeks +5.4% became +2.4%. It sells 13% fewer units and keeps 61.4% of its takings against 55.3%. **This is the largest open fault.** Two causes were found on Dec 31 and are not yet mended: more than half of what is sold at a cut is core stock, which loses nothing by waiting (52% and 70% in the two shops counted), and an old range drives no shopper away. Ageing leftovers alone did not turn it (two shops, 500 days, on `shaurya/rr-ageing`).
- **Cutting staff hours still does nothing here.** Staff are on other branches (`floor_staff` on `ishnoor/realism-rebuild`, a roster on `shaurya/rr-staff`), and nobody has run the two on the same shops.
- **What the owner hears is worth a tenth of a percent.** An owner who hears nothing sells 0.2% fewer units. Either hearing matters little to an owner who restocks by the till, or the rule is too weak. Nothing here can tell the two apart.

## 3. The missed-demand test of the brief

The question: what is it worth to know what shoppers asked for and did not get?

Seed 42, 12 shops, 365 days, `REBUILT`. In every arm every shop keeps a request book, so that the book is tested where there is one. The control is the owner alone. In the first four arms a rule decides every refill and is obeyed to the unit. In the last three the owner looks at the advice on some evenings and takes some of it.

| Who decides the refills | Units | First choices missed | At cost | 26 weeks | 13 weeks | Sold up |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| The owner alone (control) | | 24.8% | | | | |
| Benchmark: six weeks of stock by the last 28 days | +16.6% | 16.8% | +5.8%, 9 of 12 | +4.5%, 9 of 12 | +4.0%, 9 of 12 | +0.2%, 7 of 12 |
| Assistant with the till only | +17.4% | 11.8% | +5.3%, 10 of 12 | +2.4%, 10 of 12 | +2.2%, 8 of 12 | +0.2%, 6 of 12 |
| Assistant with the till and the request book | +17.4% | 11.8% | +4.8%, 10 of 12 | +2.3%, 9 of 12 | +2.1%, 7 of 12 | +0.2%, 6 of 12 |
| **Diagnostic only:** told every wish, which no shop could be | +18.6% | 12.9% | +5.0%, 11 of 12 | +5.0%, 10 of 12 | +4.7%, 10 of 12 | +2.0%, 9 of 12 |
| Till only, and an owner with a say | +17.1% | 11.8% | +4.1%, 10 of 12 | +2.0%, 9 of 12 | +0.9%, 7 of 12 | −0.1%, 6 of 12 |
| Till and book, and an owner with a say | +17.1% | 11.8% | +4.2%, 10 of 12 | +2.0%, 9 of 12 | +1.0%, 7 of 12 | −0.5%, 5 of 12 |
| Diagnostic, and an owner with a say | +17.2% | 12.6% | +4.5%, 9 of 12 | +3.8%, 10 of 12 | +2.0%, 10 of 12 | +0.5%, 7 of 12 |

The money columns are after returns, after what the goods cost, after every bill, and with the stock that is left valued as the column says. A shopper who took another shoe is a sale and not a miss.

**What the books held.** Of what was said aloud and not served, over the 12 shops:

| Kind of day | Said and not served | Written in the book | Reached the owner by word |
| --- | ---: | ---: | ---: |
| Quiet | 10,056 | 13.5% | 43.7% |
| Usual | 15,038 | 9.6% | 38.7% |
| Busy | 19,880 | 6.3% | 25.4% |

By shop the book holds 3 to 18 of 100. Who said nothing is in no column, and neither is anything the shop does not carry.

### What it says, and what it was wrongly said to say

1. **Withdrawn: "the request book added nothing to the till."** That is true of the rule that read the book here, and not of a book. The rule takes the higher of two paces, so a book counts only for a size that sold nothing at all. The auditor gave the same rule a book with every spoken miss in it, and it still added nothing. Then it read the same thin book another way, each line divided by the share of misses the shop writes down, and got most of what the diagnostic gets in the one shop of four where anything was to be got. **What a request book is worth here is not known yet.**
2. **Withdrawn: "knowing every wish is worth about 2.6% of takings more than the till."** The plain six-weeks rule, which reads no request, earns +4.5% at 26 weeks where the diagnostic earns +5.0%. So most of the 2.6 points is the till-only assistant doing its own job badly: it divides the units sold by the days in stock, and a size that was hardly there and sold once looks like a fast one. The 2.6 was also a difference of two middle shops and not the middle of the differences. And the diagnostic is no ceiling: a second wish that nobody speaks never reaches it.
3. **What stands: the plainest rule does as well as either assistant,** and all of them beat the simulated owner by 4 to 6% of takings at cost.
4. **Withdrawn: "an owner with a say gives up a fifth to a half."** By the table it is a tenth to three quarters, and the owner in these runs is hardly one with a say: new dice are thrown every evening, the rule asks again for what was not taken, and after a week 98 of 100 advised units are ordered.

### Why none of this is a result about Jambo

- **The owner it is compared with loses to a one-line rule in 9 shops of 12.** Nobody has set that owner's skill against a real owner's orders (register RB-075). Every "+5%" above is a distance from an invented person. If real owners buy better than this one, the figures shrink. If worse, they grow.
- **Nobody asks for what the shop does not carry** (N-05). The most useful line in a real want book, "you should stock this", cannot be written here.
- **The shares that are said, passed on and written are our assumptions.** No study of them was found (`docs/world/HEARING.md`).
- **One seed.**

## 4. On the branch that everything moves to

The price rule there was patched (`shaurya/port-price`) and run with its own tool on the same 12 shops (seed 42, 365 days, its settings `goods` and `tag_price` on). "Earned" is that tool's figure: it counts goods and takings, not rent and wages.

| Prices times | Units | Earned | Shops where it went up | Closed |
| --- | ---: | ---: | ---: | ---: |
| 0.9 | +22.3% | +1.4% | 6 of 12 | 0 |
| 1.1 | −16.7% | −17.1% | 3 of 12 | 0 |
| 1.25 | −36.4% | −37.3% | 1 of 12 | 0 |
| 2 | −78.7% | −189.7% | 0 of 12 | 2 |
| 20 | −100% | −250.4% | 1 of 12 | 5 |

Before the patch that branch's own notes had prices times 1.1 earning more in 7 shops of 12. The one shop that earns "more" at twenty times its prices sells nothing and buys nothing, and the figure leaves its rent out.

Five more faults of that branch were mended on hand-over branches and **have not been through a paired run yet**: heard requests divided by the days in stock, the adviser's trust, 60 failing tests. Its earlier results for the adviser and the notebook were made with the first of those and should not be used.

## 5. What is still as the audits found it

From the register (`shaurya/port-register`, `04-readiness-by-task.md`): of the 51 most important issues, none is "implemented and tested" by the strict meaning, 31 are experimental and 19 have nothing built. The ones that bend a decision most:

- Markdowns lose (above).
- The simulated owner's skill is unknown (RB-075).
- Sizes: half sizes and separate runs are written on `shaurya/world` and not wired.
- A bank balance below zero costs nothing (N-01).
- No competitor, no supplier offer, no sale that brings anybody in.
- Gross margin is high for the trade: the middle shop keeps 55 to 57% where shoe and clothing shops measured 47.5 to 51% (N-02).

## The commands

From `ml/`, in a clean checkout of `shaurya/realism-rebuild` (so that a run's code revision is not marked `-dirty`):

```bash
# One paired batch: the control and the runs that change one thing each.
scripts/realism_rebuild/paired.sh EVERYTHING 42 b42 c0 -- nomarkdown markdowns=False campaigns=False -- stock3 stock_multiplier=3
# All the runs of sections 2 and 3 for one seed.
scripts/realism_rebuild/rebuilt_batch.sh 42 r42
# The table.
uv run python scripts/realism_rebuild/compare.py data/rebuild/summaries r42 c0 nomarkdown p080 p125 stock15 stock07 stock3 deaf nocuts
uv run python scripts/realism_rebuild/compare.py data/rebuild/summaries r42 books weeks as ar at as_a ar_a at_a
```

A run folder is deleted once it is summarised. The summaries are small Parquet files in `data/rebuild/summaries/`, which is not in git.

Section 4, in a checkout of `shaurya/port-price`:

```bash
uv run python -m jambo_ml.simulate.audit.paired run pp-base goods=true tag_price=true
uv run python -m jambo_ml.simulate.audit.paired run pp-110 goods=true tag_price=true price_level=1.1
uv run python -m jambo_ml.simulate.audit.paired compare pp-base pp-110
```
