# A shoe that hardly sells is not refilled

**The setting is `slow_shoes`, off by default, and in `REBUILT` since 2 January 2027 (read by the checks lane).** It needs `core_styles` and `range_drops`. The code is `world/slow_shoes.py`, and the patch for the runtime is [trial/slow-shoes-runtime.diff](trial/slow-shoes-runtime.diff), cut for `f47cbbab` of `ishnoor/gaps-prices`. The numbers below are from `5b084950`.

## Why

Older shops hold about 23 weeks of stock after a year, where they began with 18 (independent checker, `PLANS.md` on `cloud/rebuild-check`). One question was how an old shoe leaves.

**It leaves only when a new one comes.** The owner then drops at most one old shoe for it, and the rest is sold off within 28 to 182 days. **Until that evening even the slowest shoe is refilled.** In 14 older shops, from the fourth month to the twelfth, nearly 9 pairs for every 100 sold were refills of all-year shoes that the shop held for more than 26 weeks of their own sales, or that had sold nothing in three months (seeds 5801 to 5812, `5b084950`, computed once).

## What it does

An owner looks at an all-year shoe in all its sizes: what is there and on its way, and what it sold in the last 91 days. When that lasts longer than their own line, they put nothing back. Once enough has sold they do again. So the shoe gets gaps, sells less, and is the first to go when a new one comes, by the rule that was there already.

| What | Number | Where it comes from |
| --- | --- | --- |
| The line | 20 to 40 weeks, by ratio, each owner their own | **Our assumption.** A founder's guide calls 26 and more weeks "bought too much", and means the whole shop |
| Owners who never look | 1 in 5 | **Our assumption** |
| What they look back on | 91 days | As for dropping a shoe (`RANGE-DROPS.md`) |

It is for each shoe and not for the whole shop, so a slow shoe cannot take the money of a good one. That is what went wrong with a budget ([BUYING-BUDGET.md](BUYING-BUDGET.md)).

## What came out

What it was held to was written on issue #1 before it ran: less stock, and **no fewer pairs sold and no more closings**. 20 older shops of up to about 400,000 dollars, two years, each against itself (seeds 6001 to 6024, `5b084950`, computed once). Owners who never look are in the first column, and nothing changes for them.

| With it, against the same shop without it, middle shop | All owners | Owners who look |
| --- | ---: | ---: |
| Stock after a year | 0.97 (0.93 to 1.00), 17 shops | 0.94, 14 shops |
| Goods bought in the first year | 0.97 (0.95 to 1.00) | 0.96 |
| Pairs sold in the first year | 0.99 (0.98 to 1.00) | 0.99 |
| Stock after two years | | 0.92, 12 shops |
| Pairs sold in the second year | | 0.99 |

**Closed: 3 in the first year and 4 in the second, with it and without it.**

- **It helps a little and is not the cause.** I had expected 4 to 5 weeks less stock from those 9 pairs, and it is about 2. Much of the money goes into other shoes instead.
- The checker's table says why. Most of what is added in a year lies in sizes that sell well, and this rule never touches those.
- It costs about 1 pair in 100. That is small, and these shops cannot tell it from nothing.

**So: it may go in, but it does not mend the overbuying.** Judge it again together with the first day's mix and the smallest order, because all three move the same stock.

## How it was checked

Off, the reference fingerprint `eb5db267` holds. Eight mistakes were planted, and the tests find all of them. Three were not found at first, and a test was added for them: seasonal shoes judged too, new shoes judged too soon, and what is on its way forgotten.

## What it leaves out

- **Seasonal shoes.** About 9 pairs for every 100 sold go to slow seasonal ones, but some of that is next season's buy, which has a rule of its own.
- An owner who refills only the middle sizes of a slow shoe.
- While a shoe is slow an adviser says nothing about it either. A simple buying rule in the owner's place does not have the habit at all.
- It starts on the 91st day of a run, because the records begin with the run.

## The founder's answer, and what is there already

I had asked whether an owner refills a shoe that sells less than a pair a month. Ishnoor, 2 January 2027: **let it run out.** Exceptions are single pairs without a box, a loyal niche, and a staple that never ages. Refilling from habit is a real mistake that some owners make.

**No second rule was built, because this one does it already.** The rebuilt world was looked at for a year, 9 shops (seeds 6901 to 6916, one place each, `9713feb2`, computed once. 6 larger shops were left out, and one place was not finished):

| All-year shoes on sale for 91 days or more | |
| --- | --- |
| Share that sold less than a pair a month | 4 to 83 of 100, by shop |
| Of these, already called slow and not refilled | most of them in every shop |
| **Share of all pairs ordered that went to them** | **0 to 1 of 100 in 8 of the 9 shops. 11 in the one that sells 1,162 pairs a year from 253 shoes** |

- The owners who refill from habit are the 1 in 5 who never look.
- **What is still against his answer:** a shoe that has run out in every size does not count as slow any more, so it can be bought again. That is inside the share above, so it is small.
- The exceptions are not modelled.
- The other side of the table is worth more thought: in most of the smaller shops a fifth to a half of the all-year shoes sell less than a pair a month. Nobody has said whether that is so in life.

**What would settle it:** the orders and sales of a pilot shop by shoe, for a year.
