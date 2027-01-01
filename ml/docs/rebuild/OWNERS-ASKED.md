# What 60 made-up owners would have answered

1 January 2027. Ishnoor pointed out that real owners take the first blow themselves: they put off their own pay, then drop it, then put their own money in. Surveys ask real owners about that. Here the same questions are put to our owners. **Nothing was changed to come closer.**

60 shops, one year each, seeds 3401 to 3410, commit `d0ce9c0c` with the rebuilt settings. Computed once. Script: `scripts/two_years/owners_asked.py`. The simulator has moved on since (`c8930fef`), so this is a first look.

| In the last 12 months | Real owners | All of ours | Under $250,000 a year | From $250,000 |
| --- | ---: | ---: | ---: | ---: |
| Went without part of their own pay at least once | 42% | 75% (41 of 55) | **100%** (34 of 34) | 33% (7 of 21) |
| More than three times | 17% | 69% (38 of 55) | 100% (34 of 34) | 19% (4 of 21) |
| The same, of those with under a month of bills in the bank | 54% | 96% (27 of 28) | 100% (26 of 26) | 1 of 2 |
| Put their own money in | 40 to 54% | 22% (13 of 60) | 31% (11 of 35) | 8% (2 of 25) |
| Closed | see below | 13% (8 of 60) | 23% (8 of 35) | none of 25 |

Five of our 60 live on something else and take no pay, so they are not in the first three lines.

**Where the real figures come from.** 42%, 17% and 54%: Bluevine, August 2026, 760 owners. Own savings 40%: Goldman Sachs, November 2026, 1,414 owners. Personal money 54%: the Federal Reserve's survey (our evidence R4-044), of owners who had money trouble. I saw these in search results and did not open the full reports. All are about small businesses of every kind and size, and not about shoe shops.

## What it says

1. **Ours give up their pay too often, and not too rarely.** The idea that our owners bleed a weak shop dry does not hold for most of them.
2. **It is all in the small shops.** From $250,000 a year up our owners look much like the real ones. Below that every single one went short, and the middle one got a quarter of the pay they wanted and nothing at all in two months of three. Either a made-up shop of that size earns too little, or its owner wants too much. This does not say which.
3. **Ours put in less of their own money than real ones say they do.** Half of them have none to put in, by our own assumption (`NO_OWN_MONEY`), and the others use it only for a rent or a payday.
4. **Every closing is a shop under $250,000.** Of 12 new openings 4 closed, and of 48 shops that existed already 4.

## What not to read into it

- **The questions are not quite the same.** A real owner "put off" a pay and may have taken it later. Ours never catch up, so a pay that was put off and one that was dropped look alike here.
- **Our shops are smaller than most in such surveys,** and the sizes in the surveys were not given. So the last two columns matter more than the first.
- **No closing rate for real shoe shops stands here.** The government's tables for retail could not be opened from this computer. Across all trades about 80 of 100 new businesses live through their first year (`docs/reality-audit/agent-2`, R-007). Ours: 8 of 12. Twelve are too few to say more.

## What I propose

- **No new rule for owners who take less.** They take too little already.
- **Look at shops under $250,000 instead:** what is left there after goods, rent and wages, and whether the pay that their owners want (`PAY_DOLLARS`, $1,000 to $15,000 a month whatever the size) fits such a shop. Ishnoor and Shaurya want these shops to stay, so they have to be right.
- **A pay that is put off could be taken later.** It is a small rule, and it would make our answers mean the same as the real ones.
- **For the founders:** two owners of shops of that size who say what they really took out last year would settle more than all of this.
