# A full shop that leaves its gaps, tried and turned down

**Do not join this.** It does nothing. The code of the trial, with its tests, is [trial/leaves-gaps-trial.diff](trial/leaves-gaps-trial.diff), on `afa77fd4` of `ishnoor/gaps-prices`.

**The idea.** What an owner means to hold decides the first day, and nothing looks at it afterwards. In 50 older shops of up to about 400,000 dollars, owners who mean to hold 10 weeks of sales had 20 after a year, and those who mean to hold 18 had 30 (`5b084950`, computed once). Every empty size was filled again, also one that had not sold lately. In the trial an owner left such a size empty while the shop held more weeks than on its first day. What sells was refilled as before. There was no new number in it.

**What came out.** Written down before it ran: some 5% less stock, and turned down if it costs more than 2% of the pairs. Six older shops, a year, each against itself (seeds 6301 on, computed once):

| With it, against the same shop without it, middle shop | |
| --- | ---: |
| Stock after a year | 1.00 (0.98 to 1.01) |
| Pairs sold | 0.99 (0.97 to 1.00) |

It was stopped after six of the shops. That is few, but none of them moved as expected.

**What is the cause then.** Most of the growth comes once: 1.55 times the first day after a year, and 0.97 times that after another (37 shops). After that it creeps, by some 6 to 9% a year in the third and the fourth year (12 to 14 shops, `TWO-YEARS.md` on `cloud/two-years`). The first day that we write down is not the one that the shop's own rules would make. The proposal for that is on issue #1: let an older shop live for a year before its records begin.
