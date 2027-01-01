# The benches, with plain rules only

2 January 2027, independent checker. `bench.py` answers one question for any method: **how many of each shoe will people ask for in the next 4, 13 and 26 weeks?** No method in it was trained.

## What keeps it honest

- A method gets **exports**, which hold only what a shop could hand over, and only the rows that had reached the shop by that evening.
- Two exports made from one seed stop the bench (`exports_that_share_a_seed`, which nothing called before).
- It has to answer for every shoe on sale. The true wishes are read after all forecasts of a shop are in.
- Tests plant a later sale and check that no earlier forecast moves.
- `goes_on` holds the test that was written down **before** any model exists: a tenth less off than *every* plain rule in the middle shop, and better for sure in the first and the second year, each by itself.

## What the plain rules reach

59 shops (seeds 3301, 3407, 3511 on `b55f44eb`, one of the 60 closed too early), 112,309 times a shoe, computed once. "Miss" is pairs off for each pair wanted. Guessing nothing misses by 1.

| | 4 weeks | 13 weeks | 26 weeks |
| --- | ---: | ---: | ---: |
| Sales of the last four weeks | **0.67** | 0.69 | 0.73 |
| Sales of the last quarter | 0.67 | 0.68 | 0.70 |
| Half recent, half the same weeks last year | 0.69 | **0.66** | **0.67** |
| Sales over the days that a size was in stock | 0.77 | 0.79 | 0.84 |
| **Chance alone** | 0.21 | 0.13 | 0.09 |

"Chance alone" is what would still be missed by somebody who knew exactly how much each shoe is liked. Real wishes come in bursts, so nobody gets down to it.

**All of it holds on 58 other shops** (seeds 2203, 2309, 2411, an older version of the simulator): the same three best rules with 0.71, 0.70 and 0.72, the days in stock worse in 57 of 58 shops over four weeks and in all of them after that, and chance at 0.23, 0.14 and 0.10.

## What that says

1. **There is a lot to win:** 0.66 against 0.13 over 13 weeks. Whether a model can win it is open.
2. **The textbook mend for sold-out sizes makes it worse here,** by 22 of 100 pairs in the middle shop, in 56 of 58 shops (13 weeks). It is off by more pairs, though its total is closer. A model that is only told "the size was gone" may make the same mistake.
3. **Most of the miss is not demand that nobody saw.** Give the same rules every wish in place of every sale, which no shop has, and they miss by 0.70 over 13 weeks: no better. They do rank the shoes better (0.70 to 0.72 against 0.62). So what is missing is seasons, and how shoes come up and fade.
4. **New shoes are where the rules fail most.** In their first 13 weeks the rules expect about half of what is asked for.
5. **The plain ranges are too narrow.** A range that should hold 8 of 10 holds 8 of 10 over four weeks, 7 over 13 and 5 over 26, and fewer of the shoes that anybody wanted.

## Mind this when a model enters

- **The miss rewards low guesses,** because most shoes are not asked for. Read the total ("bias") and the ranking ("agreement") beside it. All three are in the table that it prints.
- **The second year here is weaker than the first,** which is a fault of this world that others are mending. Hence the rule on both years.
- These 60 shops were looked at again and again. **They are for building, and never for the last word.** That needs shops from large secret seeds, which nobody has made.

```bash
PYTHONPATH=src uv run python -m arithmetic.bench ready-3301 ready-3407 ready-3511
```

## The bars for the other experiments

`benches.py`, the same 59 shops and the same care. Ranges hold the middle shop in 90 of 100 draws of shops.

**Wrong records (experiment 2).** Twenty sizes to count, every 60 days.

| The list is made by | Of 100 wrong dollars it catches | Wrong ones among the 20 |
| --- | ---: | ---: |
| Chance | 1.7 | 1.9 |
| Longest not counted | 3.8 | 2.4 |
| Units times cost, the list so far | 10.3 | 6.1 |
| Movements since the last count times cost | 10.1 | 7.4 |
| **Movements, units and cost together** | **12.4** | **7.9** |
| The best possible list | 30.0 | |

**The new rule's win does not hold up.** On 58 other shops (seeds 2203, 2309, 2411, an older version of the simulator) units times cost catches 14.6 and the new rule 13.6, with 27.7 possible. In the middle shop the new rule is ahead both times (15.3 against 9.8, and 11.8 against 10.6, with ranges that overlap the second time). So neither is the better one for sure.

**The bar for a model:** 3 of 100 more than the better of these two *on the same shops*. A fixed number would be wrong, because the two sets of shops differ by 4 themselves. I set this before anybody has tried.

**Money (experiment 4).** How far off, as a share of what is taken in over those days.

| | 30 days | 60 days |
| --- | ---: | ---: |
| Takings, as the same days before | 0.22 | 0.26 |
| Takings, as last year | 0.29 | 0.30 |
| **Takings, half before, half last year and the trend** | **0.22** | **0.25** |
| The bank, added up from bills and takings | 0.28 | 0.27 |
| **The bank, as it is today** | **0.26** | **0.21** |

With 15 months behind it the bold rule for takings is at 0.19 and 0.21. For the bank a model has to beat "as it is today", which sounds silly and wins.

**Late boxes and short boxes (experiment 5).**

| | How often | Score over all shops | Score inside the middle shop |
| --- | ---: | ---: | --- |
| Late, by the brand's own share | 15 of 100 | 0.66 | 0.61 (0.57 to 0.62) |
| A line missing, by the brand's share and the number of lines | 14 of 100 | 0.79 | 0.76 (0.72 to 0.77) |

The second is a formula on one line. A model has to beat it, and not the 0.72 that the audit gave for the brand alone.

```bash
PYTHONPATH=src uv run python -m arithmetic.benches ready-3301 ready-3407 ready-3511
```

**On the 58 other shops** the same rules win for money (0.26 and 0.24 for takings, 0.27 and 0.23 for the bank) and for a missing line (0.77, inside shops 0.74). The brand's share of late boxes is weaker there: 0.55 inside shops (0.51 to 0.59), hardly more than a coin.

So a later comparison has to run all rules again on the shops it uses, and not copy these numbers.

## How many shops a test needs

`enough.py` takes the gains that the plain rules really have over each other and asks how far the middle shop's gain moves with so many shops (90 of 100 draws, 13 weeks ahead).

| Shops that no method has seen | 15 | 30 | 60 | 120 | 240 |
| --- | ---: | ---: | ---: | ---: | ---: |
| The gain is known to about, points of 100 | 2 to 7 | 2 to 6 | 1 to 4 | 1 to 3 | 1 to 3 |

**So 60 shops are enough to see a gain of 10,** which is what experiment 1 asks for, and 30 hardly. More than 120 say little more. This is about the test alone. How many shops a model needs to *learn* from cannot be known before one is trained.

## How much room a model has

`ceiling.py` puts two forecasters beside the rule whom nobody can be. One has the true rate of the last four weeks. The other has the true rate of every day to come, and only luck and the owner's markdowns are left to it. 60 shops of `c8930fef` (seeds 4001, 4003, 4007), middle shop, pairs off for each pair wanted:

| Shoes | Days ahead | The rule | Knows today | Knows all | Room above the rule |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 28 | 0.77 | 0.80 | 0.51 | 34 of 100 |
| All | 91 | 0.71 | 0.79 | 0.34 | 52 of 100 |
| All | 182 | 0.71 | 0.82 | 0.29 | 59 of 100 |
| On sale under 13 weeks | 91 | 0.84 | 0.74 | 0.33 | 60 of 100 |
| 13 weeks to a year | 91 | 0.75 | 0.83 | 0.32 | 58 of 100 |
| Over a year | 91 | 0.65 | 0.76 | 0.38 | 42 of 100 |

**There is room, and most of it is in young shoes.** A gain of 10 of 100, which experiment 1 asks for, is about a fifth of it at 13 weeks. Knowing today perfectly does not help, because shoes, seasons and ages move: what is to be learned is how a shoe goes on, and not how it stands. **It does not say that a model can get there.** Nobody can see in the records a part of what the second one knows, and no model was trained.

Does the rate fit? Looked at in 20 shops: where I checked and the shop stayed open, the people who came were 0.97 to 1.01 of those it expects, and wishes 0.93 in the middle shop. It expects too few for the slowest shoes, which is the markdown that it leaves out, and too many for the best ones.
