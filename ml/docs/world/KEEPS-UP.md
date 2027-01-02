# A shop that replaces what wears out

*World lane, 2 January 2027. `world/keeps_up.py`, setting `keeps_up`, off by default, and in `REBUILT` since the same day. Every number is our assumption.*

**What was wrong.** Every shop has a habit of taking in new shoes: none, one, two, four or six times a year, and
between 10 and 80 of 100 of its styles again in a year. Both were drawn without looking at the shop. So a shop in
which almost nothing lasts longer than a season could bring in nothing for years, and a shop that sells the same work
boot for ever could bring in most of its range again. One shop in five never took in a new shoe at all.

**What it does.** First: how much wears out in this shop in a year, if nothing new comes? Two things say so, and the
shop has both already:

- how many of its styles go with a season ([CORE-STYLES.md](CORE-STYLES.md)),
- and how many of those are classics that come back ([CARRY-OVER.md](CARRY-OVER.md)).

Of what sells all year we take 8 of 100 a year, for shoes that their brand stops. On average 28 of 100 of a range
wear out in a year.

Then the shop replaces a part of that:

| Shops | What they replace, of what wears out |
| --- | --- |
| 88 of 100 | 70 to 140 of 100, mostly about all of it |
| 6 of 100 | 10 to 60 of 100. They let their range run down |
| 6 of 100 | Nothing |

When new shoes come, how many collections there are, what is in them and what they cost stays as it was. Only a shop
that had no collection and takes in new shoes now gets some.

## What it changes

Without any owner, the chance that a visitor asks for something, over two years. 48 shops (12 of each of the seeds 42,
7, 11 and 23), `REBUILT` on `c8930fef`, computed once.

| | Without | With |
| --- | ---: | ---: |
| The range after two years against the first day, middle shop | 1.01 | 0.92 |
| The same, 8 shops in 10 lie between | 0.54 and 1.62 | **0.61 and 1.08** |
| Shops whose range lost more than 30 of 100 | 17 | 6 |
| Shops whose range grew by more than 20 of 100 | 13 | 2 |
| Shops that take in nothing new | 10 | 3 |
| Who asks, second year against the first, middle shop | -4.2% (-5.3 to -2.2) | -4.5% (-6.0 to -3.6) |
| The same, 8 shops in 10 lie between | -17.4% and +2.4% | -11.9% and +2.1% |

**It does not take away what is left of the slide in the second year.** What it does is make the shops more alike: the worst no longer wear out for no reason, and ranges no
longer grow by half. The middle shop took in a little more than it lost before (36 of 100 styles a year), and now
takes in about what it loses (27).

**We did not choose the numbers to make the second year level.** The middle
is "what wears out is replaced", and nothing was moved after we saw the table.

**Whole shops with their owners** were measured by the checks lane, which did not build it: 24 shops that nobody had seen (seeds 2121, 2222 and 2323), a year, each against itself, computed once. The middle shop earns +1.9 points of sales more (+0.2 to +3.8), 14 shops gain and 5 lose, 1 closes and 3 without it, 4 lose money and 8 without it. That is not why it is on. It is on because a range that doubles or dies out has no cause. My own run over two years was stopped after 8 shops and says nothing.

## Nobody lets it run down for ever: `buys_again` (2 January 2027)

**Off, and it waits for the checks lane.** The runtime is `trial/buys-again-runtime.diff`. In code: `keeps_up(..., ends=True)` and `buys_again` in `world/keeps_up.py`, `LessNew` in `world/collections.py`.

**What was wrong.** 12 of 100 shops let their range run down for the whole run, and half of those never took in a new shoe. In 60 older shops of 60 towns over four years ten were drawn so. By the rules alone 35 of 100 fewer of their visitors want anything in year four (logs). In the run the eight that stayed open sold 44 of 100 of year one (mean), and the other shops 87. They hardly ever closed: 2 in 26 shop-years, where the others had 21 in 107. No shoe shop sells last year's models for four years.

**What it does.** The same shops let their range go, and by as much. But it lasts 365 to 730 days, and the run begins on any day of that time. After it they take in what such a shop takes in otherwise. What did not come is not made up for, so the range stays smaller than it was.

**Ours:** the 365 to 730 days. No founder was asked.

**What renewing does to them.** The ten shops again, with only that draw changed (`9713feb2`, computed once). The 7 that stayed open both times sell -0.72 in year four as it is and -0.42 when they renew (logs against year one, mean). The line written before was -0.35, so it is **missed**: a large part of their fall and not all of it. With each shop's own street divided out it is -0.49 and -0.20, which was looked up afterwards. Three of ten closed, and two before.

**Judged by the independent checker on 18 fresh shops** (`docs/rebuild/readiness/BUYS-AGAIN.md` on `cloud/rebuild-check`): sales hold (0.98 in year four against year two, street divided out, 0.84 without). But 7 of 18 close, 4 without it, and the line was fewer than three more. **So it stays off.**

**Why those three close** (each run again with every dollar, computed once). In one both halves are out of money from July 2028 on. In one the trade halves in early 2029 while the owner buys the spring by the spring before. In the third the new shoes do not pay for themselves, and the room elsewhere for too many boxes costs 79,000 dollars more in four years, with a rent of 12,500 for the whole shop. That price is a fault of `stock_costs.py` and not of this rule.

**INTERIM:** no shop *begins* to let its range go during a run. So there are fewer of them in later years than in the first.

## What it does not do

- An owner does not see that the range runs down and react. The way of a shop is the same for the whole run, but with `buys_again` (below).
- It counts styles and not money. A shop that is short of cash hears of as many new styles as one that is not.
- What sold well has no say in what comes.

**Question 39 for the founders** moves the middle of this, and not the rule: how many of the models on the shelf were
not there a year ago, and is there a shoe shop that takes in no new model for a year?
