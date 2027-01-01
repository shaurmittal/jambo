# An older shop plans by what it sells

**The setting is `plans_by_sales`, off by default, and in `REBUILT` since 2 January 2027** (read by the checks lane and the independent checker). It needs `fits_its_sales` and all that this needs. The patch is `trial/plans-runtime.diff`, cut for `4ee5374e`.

## What was wrong

A shop here sells about half of what it is asked for. Many visitors want a size or a shoe that is not there. `fits_its_sales` therefore made the stock, the rent, the staff and the loan of an older shop fit what it sells. Five other numbers still went by all that it is asked for, so about twice too much:

1. the goods of a usual week in the owner's plan
2. the margin that the owner's pay goes by
3. what the brands expect the shop to buy
4. what the shop took in the weeks before the run
5. through the first one, **the money in the bank on the first day**

One shop as an example (seed 5309, shop 0, `c8930fef`). It sells about 129,000 US dollars in its first year and begins with 112,000 in the bank. In February its owner takes 74,000 home as "what is over". After a year 137 dollars are left, and it closes on day 577. So its first year looked better than it was.

## What changes

All five go by the same half as the stock (`settled_stock.SOLD_OF_ASKED`). Nothing new is drawn. A new opening keeps its owner's hopes. The bills are as before, for they fitted already.

## Does it fit real shops better?

**Yes, and this is the reason to have it.** JPMorgan Chase looked at the bank records of small US retailers (R4-039). Ours are 36 older shops (seeds 5501 to 5512, `57720e25`, computed once), on their first day:

| Days of outgoings in the bank | A quarter has less than | The middle | A quarter has more than |
| --- | ---: | ---: | ---: |
| Real small retailers, average day | 10 | 19 | 45 |
| Ours, first day 8 June, without the setting | 90 | 132 | 190 |
| Ours, first day 8 June, **with it** | 21 | 40 | 65 |
| Ours, first day 8 January, without | 114 | 156 | 245 |
| Ours, first day 8 January, **with it** | 32 | 54 | 98 |

- Most runs begin in January, when the bank is fuller after the holidays. That is meant (`FULLER`).
- **Still about twice the real middle.** `CUSHION_WEEKS` is 1 to 16 weeks and could be lower. I did not change it: the real figures are of all retail and of many very small firms, and an average day is not a first day.
- What would settle it: the bank balance of two or three shoe shops at the end of each month of one year.

## What it does to closings and pay

See the last section. It was chosen for the table above and not for this.
