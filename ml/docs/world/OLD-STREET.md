# The street of a shop that has been there for years

`world/old_street.py`, off and not connected. **The checks lane took this subject on 2 January 2027, 15:26 IST, when
this file was finished already.** It may use it, change it or leave it. Nobody has to.

## What was wrong

`lasting_loss` takes people away from 30 of 100 shops, and always between day 60 and day 730 of a run. So an older
shop begins with a past in which nothing happened. Then everything happens in two years, and then nothing ever again.

## What it does

- The same things happen at the same pace in every stretch of 671 days, the one before the first day too.
- What began before the first day is part of what the shop calls usual. Who begins with the road dug up gets people
  back later.
- For everybody who is gone for good, somebody comes for good, on average. **That is our assumption**, and so is every
  other number. None was measured.

## By the rule alone, 3,000 streets of seed 5, no shop run, computed once

| People who come, against year 1 | Year 2 | Year 3 | Year 4 | Year 6 |
| --- | ---: | ---: | ---: | ---: |
| `lasting_loss`, mean | 0.957 | 0.952 | 0.959 | 0.959 |
| `old_street`, mean | 1.001 | 1.003 | 0.999 | 0.995 |

**What gets larger:** the spread. By year four 27 of 100 streets have lost over a tenth (15 before) and 24 have won
over a tenth (4 before). If that is too lively, `HAPPENS` and `SHARE_LOST` are the numbers to lower.

## What is not done

- No shop has been run with it, so nobody knows what it does to sales or closings.
- It takes the place of `lasting_loss` for a shop that exists already. Never use both: `people_by` has the losses too.
- The hidden table `lasting_losses` has one row a shop at most. Here a shop can have several changes, and gains.
- The shops near by (`neighbours.py`) have a clean past too. Theirs costs about 1 of 100.

Tests: `tests/world/test_old_street.py`. Ten mistakes were planted, and all ten were caught.
