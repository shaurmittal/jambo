# Shops that open with one pair of every size

Found and tried on 2 January 2027. **Nothing was changed.** Two questions for the founders come first (49 and 50 in
[NOTES-FOR-SHAURYA.md](NOTES-FOR-SHAURYA.md)). Everything here was computed once.

## What was found

56 older shops under 300 wishes a week, one from each of 60 towns (seeds 12001 to 12060, 4 left out because they closed
within the first year), `REBUILT` at `9713feb2`, four years. By how many pairs of a size they open with:

| Pairs of a size on day one | Shops | Sold in year one, of the plan | Closed in year two | Closed in four years |
| --- | ---: | ---: | ---: | ---: |
| 1.0 to 1.05 | 17 | 0.78 | 6 | 10 |
| to 1.5 | 14 | 1.06 | 4 | 7 |
| to 2.5 | 12 | 1.24 | 2 | 3 |
| more | 13 | 1.37 | 3 | 3 |

It comes from `sized_range` with `fits_sales` in `catalog.py`. A quiet shop may have as many styles as its stock is
enough for at **one pair of a size**, and shops at that limit open with one of everything. The one owner we have an
answer from buys **two pairs of each size** ([OWNER-ANSWERS.md](../realism/OWNER-ANSWERS.md), 28 December). That is a much larger shop.

## What was tried

The same 17 shops with about half the styles, so that they open with 1.5 to 1.8 pairs of a size. About the same number
of pairs, rent and staff. The line was written on issue #1 before the first run.

| | One of each | Half the styles |
| --- | ---: | ---: |
| Closed in years 1, 2, 3 and 4 | 0, 6, 4, 0 | 1, 2, 4, 0 |
| Closed in all, of 17 | 10 | **7** |
| Sales in year one, middle shop open all year | | **+15.5%** (+8.5 to +21.4) |

**The line:** a cause if at most 6 close and the middle shop sells 10% more, none if 9 or more close. Sales are over
it, the closings are between. So it is not shown to be a cause of closings.

## Why even that is too kind: a choice of shoes is free here

In six of the 17, over year one, half the styles changed the number of people who wanted something by -8, -6, -5, -2, +6
and +7 of 100. The visits did not move either. **So a shop with half as many shoes to choose from loses hardly anybody.** In life some people
come because there is much to choose from. Part of the 15% is therefore a gift of the world, and nobody knows how large a part.

**Why it is free:** the world does have a pull of the range (`range_pull`, [DEMAND-HABITS.md](DEMAND-HABITS.md)), but it
compares today's shoes with those of the **first day**. So shoes that are added later bring people, and how many a shop
*opens* with does not count. Issue RB-104 of the rebuild has the other half of this.

**How far it goes.** It spoils every comparison of the same shop opened with more or fewer shoes, like the one above. It
does not say that an adviser may drop shoes for nothing: whoever wanted a shoe that was dropped still asks for it and
leaves, or with `moves_on` partly looks for another one. That was not measured here.

## What was not done

No rule was built. What a smaller choice costs is a number that only an owner can give, and how thin a small shop's
shelf is as well.
