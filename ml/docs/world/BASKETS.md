# Shoppers who buy two things

With `baskets` some shoppers want two things in one visit. Off by default. The code is `world/baskets.py`. It follows
the [proposal](BASKETS-PROPOSAL.md) of the world lane, with two changes that are marked below.

**Every number is our assumption.** None was measured in a store, and none comes from a dataset.

## Why

Without it every sale is one unit to one person. Three things that happen in a shop cannot happen in ours:

- **An empty shelf costs two sales.** Who does not find the shoes does not buy the belt either.
- **Things sell together.**
- **Sales come in clumps.** Twenty units on a day are always twenty shoppers.

## What happens

1. The first wish is what it is today, with the same dice.
2. Some shoppers have a second wish: another item in the same size, wanted as often as its popularity says. It is nothing
   that they would take instead of the first, so nobody goes home with one pair twice by accident. In a clothing store
   it is now and then the same item again.
3. **Usually it goes with the first,** and they ask only when they got that or something instead of it. Some second
   wishes stand by themselves, and that shopper asks anyway.
4. Each of the two has its own second choices, and each can be brought back alone.
5. Three things or more are left out.

## What a store draws

| What | Shoe stores | Clothing stores | Why |
| --- | --- | --- | --- |
| Buyers with a second wish | 0 to 30%, 10% the likeliest | 5 to 75%, 40% the likeliest | Few people buy two pairs of shoes, and many buy two shirts |
| Of these, the same item again | None | 0 to 30%, evenly | Plain shirts |
| Of these, wishes that stand by themselves | 0 to 50%, evenly | 0 to 50%, evenly | From "it goes with the dress" to "I also need" |

**Ishnoor's answer (29 December), a guide and no fixed value:** of 100 buyers, 10 to 18 take two things in most shoe shops and 35 to 55 in most clothes shops. The range for shoes fits.
The one for clothes was 5 to 50% with 20% the likeliest, so most of our clothes shops lay below what Ishnoor calls usual. It is 5 to 75% with 40% the likeliest now, and there are still shops on both sides of Ishnoor's.

In the 13 clothes shops among 32 (8 of each of seeds 42, 7, 11 and 23, 480 days, computed once) 9 to 34 of 100 receipts had two things, 21 in the middle shop. Now it is 17 to 52, and 33 in the middle one. That is less than
the wish, because the second thing may be gone or never asked for. Units sold go from 89,998 to 89,482, and first choices missed from 25.7 to 25.8%.

## Two changes against the proposal

- **A store does not want more units.** The proposal let the second wish come on top. Now a store where a quarter of the
  buyers want two things has a fifth fewer buyers. Its range, opening stock, rent and credit all follow from how many
  units it wants a week, and they stay right as they are. So the setting says how sales clump, and not how big a store is.
- **There is no receipt number.** Both lines already have the same `at`, to the microsecond, and no two shoppers come
  at the same microsecond. So two rows of `sales` with the same store and the same `at` are one receipt. A new column
  would have changed every run made so far.

## What is hidden

- **A second wish that was asked** is an ordinary row of `outcomes`, with `/2` behind the id of the first. It is true
  demand, and it is missed when the shelf was empty.
- **One that was never asked** is in a hidden table of its own, `unspoken_wishes`. It is not in the demand that a
  forecast is scored on. Whoever counts what an empty shelf costs has to add it.
  **So the demand that a forecast is scored on now depends a little on the shelf.** Two buying rules hear different
  second wishes from the same people, and `decision_table.py` refuses such runs.
- **Shoppers who stay away** (`lost_shoppers`) go by people. Who goes home with one of two things is not
  disappointed, and who leaves with nothing is, once.

## What it does to a run

128 stores (32 each of seeds 42, 7, 11 and 23), 480 days, with the settings of `WITH_SHOPS` on 29 December 2026 and
`careful_refills`, without `core_styles`. All stores together. Computed once, and by one program only. The range for clothes
was the older one.

| | Without | With |
| --- | ---: | ---: |
| People who asked for something | 2,137,877 | 1,820,577 |
| Units they wanted, spoken of or not | 2,137,877 | 2,139,670 |
| Receipts with two things | 0% | 15.8% |
| Second wishes never spoken of | | 24,487 |
| People who got nothing for their first wish | 11.4% | 11.4% |
| Units sold | 1,895,104 | 1,878,518 |
| Stores closed for good | 5 | 6 |

So 0.9% fewer units are sold, and for 100 people who left without the first thing 12 second wishes were never spoken
of. In 83 of the 128 stores the units of a day swing more than without it.

## What it does not do

- **A few fewer things are asked for** than without it, as many as are never spoken of.
- **What goes with what is chance.** No belt belongs to a shoe. Only popular things meet more often. So a model cannot
  learn from this which items sell together.
- **Who goes home to wait for a markdown** (`patient_shoppers`) goes by the first wish and takes both along. When they
  come back they ask for that one marked down shoe and nothing else, so the second wish is gone. It is in no table.
- **The second thing is in the same size.** A person buys for themselves, and never for a child.
- **How many buy two things is the same all year,** also before a holiday and during an offer.
- **`audit/luck.py` and `audit/ceiling.py` take every request for a person of its own.** With baskets sales swing more
  than they say, so both refuse such a run until they have been taught.
