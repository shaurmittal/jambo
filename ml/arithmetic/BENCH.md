# The bench for the first experiment, with plain rules only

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
