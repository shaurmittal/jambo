# What 60 made-up owners would have answered

1 January 2027. Ishnoor pointed out that real owners take the first blow themselves: they put off their own pay, then drop it, then put their own money in. Surveys ask real owners about that. Here the same questions are put to our owners. **Nothing was changed to come closer.**

60 shops, one year each, seeds 3401 to 3410, commit `d0ce9c0c` with the rebuilt settings. Computed once. Script: `scripts/two_years/owners_asked.py`. The simulator has moved on since (`c8930fef`), so this is a first look.

| In the last 12 months | Real owners | All of ours | Under $250,000 a year | From $250,000 |
| --- | ---: | ---: | ---: | ---: |
| Went without part of their own pay at least once | 42% | 75% (41 of 55) | **100%** (34 of 34) | 33% (7 of 21) |
| More than three times | 17% | 69% (38 of 55) | 100% (34 of 34) | 19% (4 of 21) |
| The same, of those with under a month of bills in the bank | 54% | 96% (27 of 28) | 100% (26 of 26) | 1 of 2 |
| Put their own money in | 40 to 54% | 22% (13 of 60) | 31% (11 of 35) | 8% (2 of 25) |
| Closed (real ones: further down) | | 13% (8 of 60) | 23% (8 of 35) | none of 25 |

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
- **The closings are all for money.** Nobody here sells the shop or retires. See below.

## The closings beside real ones

The Census counts shoe and clothing firms with staff, and our evidence has the figures (R4-037, R4-038 and R4-068 in `docs/realism-rebuild/evidence/`). The first version of this page said there were none. That was wrong: I had not looked there.

| Closed in one year | Real firms | These shops | Could be by chance |
| --- | ---: | ---: | ---: |
| First year of a new shop | 19 to 21% | 4 of 12 (33%) | 12 to 61% |
| Older shops | 6 to 10%, by age | 4 of 48 (8%) | 3 to 18% |
| Older and small: 1 to 4 staff, ours under $250,000 | 14% | 4 of 25 (16%) | 6 to 33% |
| Older and larger: 5 to 19 staff, ours from $250,000 | 4 to 7% | none of 23 | 0 to 12% |

**The first year fits, as far as 60 shops can show, and small shops close more often than large ones, as they really do.** Two things do not fit:

1. **The reason.** Of real retailers who closed, 28% name money. 34% sold the shop and 22% retired (several answers allowed). So closings for money alone are more like 2 to 4% a year in older shops, and ours are all for money. An owner who sells or retires is not built.
2. **The second year.** The independent checker's 60 shops (`readiness/ENGINES.md` on `cloud/rebuild-check`, a newer version) closed 5 times in the first year and 13 times in the second. That is 13 of 55, or 24%, where real older firms have 6 to 10% and real firms in their second year 16%. Real shops get safer with age and ours get less safe. **This is the fault to look for,** and [TWO-YEARS.md](TWO-YEARS.md) is about it.

The sizes are matched by sales here and by staff there, which is not the same. The real figures leave out shops without staff.

## What I propose

- **No new rule for owners who take less.** They take too little already.
- **Look at the second year first.** Then at shops under $250,000: what is left there after goods, rent and wages, and whether the pay that their owners want (`PAY_DOLLARS`, $1,000 to $15,000 a month whatever the size) fits such a shop. Ishnoor and Shaurya want these shops to stay, so they have to be right.
- **A pay that is put off could be taken later.** It is a small rule, and it would make our answers mean the same as the real ones.
- **For the founders:** two owners of shops of that size who say what they really took out last year would settle more than all of this.
