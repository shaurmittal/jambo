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
- **The two sides do not count the same thing** (the independent checker's point). The study has an average day from February to October, and the table has a first day. Counted as the study counts, before this setting, our shops under 250,000 dollars of sales held 34 days in the middle of their first year and 17 in the second, and larger ones 86 and 71 (`../rebuild/readiness/JOINED.md` on `cloud/rebuild-check`). So the surplus was in the larger shops, and small ones may now be a little thin. Their new count with the setting is on its way.
- **Still about twice the real middle.** `CUSHION_WEEKS` is 1 to 16 weeks and could be lower. I did not change it: the real figures are of all retail and of many very small firms, and an average day is not a first day.
- What would settle it: the bank balance of two or three shoe shops at the end of each month of one year.

## What it does to closings and pay

It was chosen for the table above and not for this. Eight older shops of up to about 400,000 dollars, two years, each against itself (seeds 5401 to 5416, `57720e25`, computed once):

| | Without | With |
| --- | ---: | ---: |
| Close in the first year | 0 | 1 |
| Close in the second year | 2 | 1 |
| Taken home by the owner in the first year, middle | $82,000 | $44,000 |
| And in the second | $10,000 | $5,000 |
| Second year's sales against the first, middle of the six that stay open | -8% | -16% |

**No fewer shops close.** What is gone is a first year that looked better than it was. The steeper second year has a cause of its own, which the money of the first day had hidden: **older shops buy about 30% more than they sell**, year after year, and with less in the bank they run dry sooner. That is `OVERBUYING.md`, and the Mac has it.

It is in `REBUILT` since `5b084950`.
