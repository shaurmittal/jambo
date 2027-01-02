# An order that is below a brand's smallest sum

`world/near_enough.py`, off. Ishnoor's answer of 2 January 2027 (`17-founder-answers-2-january.md`, number 5). It needs `smallest_order`. Connected by `trial/near-enough-runtime.diff`, which goes on top of `opening-bills` and `late-again`.

## Why

An owner filled up every order as far as their own limit allowed, also one of 60 dollars at a brand that wants 500. Ishnoor says that owners fill up when an order is 75 to 95 of 100 there, and otherwise wait or ask the rep.

## What it does

| What is there of the smallest sum | What the owner does |
| --- | --- |
| All of it | Sends it |
| 55 to 90 of 100 or more (each owner draws a line) | Fills it up with what runs out first of that brand, as before |
| Less | Lets all of it wait. What else runs out of that brand comes on top |
| It has waited 14 to 45 days | Asks the rep. They say yes 60 times of 100 to a shop that pays on time, and 15 times to one with a late bill. After a no the owner asks again as many days later |

One owner in five fills up whatever it is.

## What is Ishnoor's and what is mine

- **His:** the three ways and their order, 75 to 95 of 100, sure sellers and no untested shoes, and that reps often say yes to whoever is reliable.
- **Mine, OUR ASSUMPTION:** each owner's own line from 55 to 90 (he named a middle, and some differ), the one in five, the days, and how often a rep says yes.

## What is not done

- **No owner drops a brand that forces too much on them,** though he says that some do in the end. Ranges shrink by themselves in this world today, and the checks lane is mending that (`fills_gaps`). A rule that takes whole brands away would make it worse before that is settled. I would build it after.
- **A season's order** is filled up as before. He says that a small order can go along with the next one for a season, and that is not in it either.
- **No socks or laces** to fill up with. This world has shoes and clothes only.

Tests: `tests/world/test_near_enough.py` and `tests/integration/test_sim_world_near_enough.py`. Seven mistakes were planted in each of the two parts, and all were caught.
