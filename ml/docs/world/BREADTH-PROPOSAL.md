# Proposal: how many products a store carries

**Answered by Ishnoor on 28 December 2026 and built: see [BREADTH.md](BREADTH.md).** This page is kept as the
question that was asked. What was built differs: the styles are drawn, and the depth follows.

## The problem, seen in our own stores

A store here draws how busy it is, then how many styles it has: about 1.2 times the root of its weekly
requests. Its stock is several weeks of sales, spread over those few styles. This is what comes out, over
800 generated stores of four seeds with every habit on (opening range, without collections, computed once):

| Requests a week | Stores | Styles, middle store | Sizes in all, middle store | Units behind each size at the opening, middle store |
| --- | ---: | ---: | ---: | ---: |
| Under 20 | 92 | 4 | 32 | 6 |
| 20 to 60 | 212 | 7 | 72 | 9 |
| 60 to 150 | 170 | 12 | 117 | 16 |
| 150 to 400 | 172 | 20 | 180 | 22 |
| Over 400 | 154 | 31 | 318 | 44 |

"Sizes in all" counts every size of every colour of every style. **Read the last column aloud:** a shop
with about 100 requests a week has 12 styles, and 16 pairs of size 9 of each of them. A small shop does it the
other way round: a wall of different shoes, and a few pairs of each size in the back.

It matters because of what a model learns. Here one size sells often enough to show a pace. In a store
where most sizes sell a few times a year it does not, and that is where Jambo has to help.

## The proposal

**The owner first decides how many of one size to hold, and the number of styles follows from that.**

1. Each store draws a depth: how many units of one size of one shoe it holds.
2. The stock in units stays what it is today: the weeks the owner wants to cover, times what they expect
   to sell. So the money in stock stays about the same.
3. Styles = stock ÷ (colours × sizes × depth).

A store that buys shallow then has a wide range, and one that buys deep a narrow one. That is a real choice
of a real owner, and one that an owner can answer a question about.

**Only as an example,** a depth from 1 to 6, half as much as likely as twice as much. The middle store would
carry 4.4 times as many sizes as now, and a size would be asked for about 11 times a year and not 46.

## What we need from you

1. **Who sets the two ends of the depth?** It must be you or a shop owner: *"How many pairs of one size
   of one shoe do you have in the shop, for a normal shoe and for your best one?"* It is question 2 of
   `docs/realism/OWNER-QUESTIONS.md`, asked for the shop as it stands and not only for a new style. **It must
   not be this session.** We have read the comparison with real stores (`docs/realism/GAP.md`), and a
   number from us could be a fit to that data without anybody meaning it.
2. **Do you want it before training data is made?** We think so. No other setting changes how often a
   product sells by this much, and it moves every other number.

## What it would cost

- **Larger runs.** In the example 800 stores have 9 times as many sizes. The files with one row per size
  and day grow about as much, and so does the time. A run of 1,000 stores may have to be made in parts.
- **More shoppers may leave with nothing.** With one or two pairs of a size, one sale empties the shelf.
  A refill in packs of 6 or 12 no longer fits, so packs have to follow the depth.
- **Every measured number moves,** and the checks lane has to judge everything again.
- **The limits have to move.** Today no store has more than 120 styles.
- **It is off by default,** like everything else. No run made so far changes.

## What we considered and do not propose

- **Only raise the 1.2.** It is simpler, but nobody can say what the right number is, and no owner can be
  asked for it.
- **Add many styles that never sell.** It would look right in one table and be wrong in the shop.
- **Fewer shoppers.** It would make every product slow, but by making every shop a quiet one.
