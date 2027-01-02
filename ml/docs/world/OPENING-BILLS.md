# What an older shop still owes on the first day

**The setting is `opening_bills`, off by default.** The code is `world/opening_bills.py`, connected by `trial/opening-bills-runtime.diff`.

## What was wrong

Every older shop began with full shelves and no open bill at any supplier. So it sold for weeks what it never paid for. The checks lane measured that such a shop then comes to owe about a third of its opening stock within 13 weeks. Until then it has money that no real shop has, and one that loses money from its first day looks healthy for most of a year. Ishnoor guessed it from the curve of closings: nobody dies in year one, and many do after it (2 January 2027).

## The rule

A shop that was there last month bought goods last month, and has the brand's days to pay for them. So on the first day it owes what it usually buys in those days:

- **How much:** what such a shop sells in a week, at cost, divided among its suppliers like its stock.
- **For how long back:** each supplier's own days to pay, which the world has already. Whoever wants the money with the goods is owed nothing.
- **In how many bills:** a box every 7 to 35 days, each supplier on days of its own, and each box brings what was sold since the one before. This range is **our assumption**, and it only decides how lumpy the bills are and not how much they come to.
- **A new opening owes nothing here.**

## What came out

One older shop under 300 wishes a week from each of 30 towns (seeds 12001 to 12030), four years, each against itself, `REBUILT` (without it `9713feb2`, with it `7e45c777` and the patch), computed once, 2 January 2027. Middle shop, in brackets 90 of 100.

| | With it against without |
| --- | ---: |
| Bills that suppliers sent in year one, of a year's sales | +2.1 (+1.4 to +2.5) |
| Money in the bank after the first quarter, of a year's sales | -0.9 (-2.3 to -0.1) |
| What the owner took home in year one, of a year's sales | -0.6 (-1.4 to 0) |
| Sales in year one | 0.0% (-0.7 to 0) |
| Sales in year two | -0.8% (-2.2 to -0.2) |
| Shops that closed in years 1, 2, 3 and 4 | 0, 5, 3, 3 both times |

**It is right, and it explains nothing about the closings.** An older shop now begins with about one week of its sales in open bills. It pays them from the bank and takes a little less home. The same 11 shops close, 5 of them sooner (by 7 to 360 days), 2 later (by 31 and 92) and 4 on the same day. Nobody closes in year one, with it or without it. So that older shops die only after the first year has another reason.

The two halves ran on different commits. What came between them is off in both.

## What is left out (INTERIM)

- **Nobody begins late with a bill.** Some real shops are late with one on any given day.
- **No box is on its way on the first day.**
- Shoes that lay for long and broken size runs on the first day are other rules.
