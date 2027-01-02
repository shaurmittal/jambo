# The owner's pay goes by the shop's books

**The setting is `pay_by_books`, off by default, and in `REBUILT` since 2 January 2027 (read by the checks lane) and not connected yet.** It needs `owner_pay` with `fixed_costs`. The code is `world/pay_by_books.py`, with a few lines in `world/owner_pay.py`. The patch for the runtime is [trial/pay-by-books-runtime.diff](trial/pay-by-books-runtime.diff), cut for `5b084950`.

## Why

An owner's pay was drawn on the first day, as no more than a month leaves **by the owner's plan**. It then held for the whole run. But what a shop leaves has little to do with its plan: in 15 small older shops it was 0.17 to 0.89 of it. So a poor shop kept the pay of a good one until its bank was empty, and a shop that did better never paid more.

A smaller plan for small shops would be the wrong mend. The independent checker found 0.34 of the plan left in small shops, but those were put in groups by what they **really sold**, so the unlucky ones are in the small group by definition. By the size that was planned we saw no such rule.

## What it does

On the day of the pay the owner looks at the last 91 days: what the sales left after the goods, less rent, wages and other bills. Days that the shop has not had yet go by the plan. A month of that is the pay, in whole tens, and **never more than the owner lives on**, which is drawn exactly as before. The one owner in five who takes money as it comes looks at no books, as before.

**No number in it is new.** It follows what Ishnoor wrote on 1 January 2027: most owners cut or delay their own pay first when a shop does badly.

## What it changes

Fifteen older shops of up to about 400,000 dollars, two years, each against itself (seeds 5701 to 5729, `5b084950`, computed once). Owners who take money as it comes are left out, because nothing changes for them. A year counts for the shops that were open to its end.

| | Without | With |
| --- | ---: | ---: |
| First year: months without any pay | 75 of 156 | 74 of 156 |
| First year: owners with such a month | 12 of 13 | 12 of 13 |
| Second year: months without any pay | 40 of 95 | 30 of 95 |
| Second year: owners with such a month | 5 of 8 | 4 of 8 |
| Pay of all owners in the first year | $211,000 | $187,000 |
| And in the second | $119,000 | $129,000 |
| Closed in two years | 7 of 15 | 7 of 15 |

- **The first year's pay is 11% lower,** and the second's 8% higher. Most of the second year's gain is one shop (5720/0). With about half the pay in its first half-year it sold $247,000 in its second year, against $147,000.
- **It does not mend what we hoped.** Ishnoor's survey figure is that 42% of owners delayed their own pay (passed on by Ishnoor, and we have not seen the survey). Here it is still nearly everybody in the first year. Much of the money that is missing lies in shoes that did not sell (`OVERBUYING.md`), and a better rule for the pay cannot bring it back.
- It was not chosen for this table, and nothing in it was turned afterwards.

**I would still let it in,** because an owner who reads their own books is nearer to life than one who pays by a plan that did not come true. It is no reason to expect healthier shops.

## How it was checked

Off, the reference fingerprint `eb5db267` holds. Five mistakes were planted, one at a time: no cap, no plan for the days not had, a loss that pays, a change for owners who take money as it comes, and a runtime that goes on with the old pay. The tests found each of them.

## What it leaves out

- **Pay that is put off and taken later.** An owner who went without in March does not take two pays in May.
- Every owner looks at the same 91 days. Some look at the bank only, and some once a year with their accountant.
- The survey and our count are not the same question. A survey asks about some time in the past, and we count every month of one year.

**What would settle it:** the owner's draws from the bank statements of pilot shops, beside their sales by month.
