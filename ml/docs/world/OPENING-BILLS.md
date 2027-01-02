# What an older shop still owes on the first day

**The setting is `opening_bills`, off by default.** The code is `world/opening_bills.py`, connected by `trial/opening-bills-runtime.diff`. What it does over four years is being run.

## What was wrong

Every older shop began with full shelves and no open bill at any supplier. So it sold for weeks what it never paid for. The checks lane measured that such a shop then comes to owe about a third of its opening stock within 13 weeks. Until then it has money that no real shop has, and one that loses money from its first day looks healthy for most of a year. Ishnoor guessed it from the curve of closings: nobody dies in year one, and many do after it (2 January 2027).

## The rule

A shop that was there last month bought goods last month, and has the brand's days to pay for them. So on the first day it owes what it usually buys in those days:

- **How much:** what such a shop sells in a week, at cost, divided among its suppliers like its stock.
- **For how long back:** each supplier's own days to pay, which the world has already. Whoever wants the money with the goods is owed nothing.
- **In how many bills:** a box every 7 to 35 days, each supplier on days of its own, and each box brings what was sold since the one before. This range is **our assumption**, and it only decides how lumpy the bills are and not how much they come to.
- **A new opening owes nothing here.**

## What is left out (INTERIM)

- **Nobody begins late with a bill.** Some real shops are late with one on any given day.
- **No box is on its way on the first day.**
- Shoes that lay for long and broken size runs on the first day are other rules.
