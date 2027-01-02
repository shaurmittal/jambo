# The shops buy more than they sell

**In work (checks lane, 2 January 2027). Where it ended is at the bottom.** The find is the third cloud Claude's (issue #1): small older shops on `4ee5374e` bought 1.28 times the goods they sold in a year, and their stock went from 646 to 941 thousand dollars.

## What a mend is held to, written before building

- ~~After a year the stock of an older shop is within about 10% of where it began, in the middle shop.~~ Withdrawn the same morning, after the table below and not after trying a mend: the first day is too thin itself. Instead: weeks of stock on the first and on the last day both within 13 to 20 in the middle shop, as the founder says.
- Its turns are near the Census figure for shoe shops, 2.7 to 2.9 a year (R4-035).
- It is not judged by how the buyer who knows only six weeks does against the owner.

## Where to look, from reading the code only

1. `_pace_by_size` (`world/buying.py`) reads what a size sells from items that are known to sell, in the days they had stock. What never sold is left out, so the pace may be too high for a whole season's list.
2. `decide` (`world/merchant.py`) refills an empty size to at least one pair (`keep_stocked`), also when it sold none. The third cloud Claude counts 21 such pairs for every 100 sold.
3. `_part_of_the_shoppers` (`assembly_back_office.py`) lets the owner allow for only 0.3 to 1.0 of the fuller list, and one owner in five for none.
4. Nobody in the world looks at the whole shop's stock before a large buy. A real owner sees a full back room.

Next step: for each buy for a season, lay what was planned beside what the season sold, by cause.

## What the stock is made of

15 shops that stayed open (seeds 3131 and 3232, 8 each, one more closed), a year from January, computed once, in pairs. `5b084950` with `two_sellers`.

| | First day | A year later | Sold | Bought |
| --- | ---: | ---: | ---: | ---: |
| All-year shoes the shop opened with | 29,830 | 29,222 | 83,086 | 97,540 |
| Seasonal shoes it opened with | 16,216 | 20,828 | 43,620 | 68,239 |
| All-year shoes new in the year | 0 | 8,277 | 18,957 | 31,121 |
| Seasonal shoes new in the year | 0 | 5,823 | 16,101 | 32,936 |

- **New shoes are 14,100 of the 18,100 pairs that are added.** The old range does not shrink to make room.
- **The first day is 11 weeks of what the year sells in the middle shop, and the last day 21.** `settled_stock` means 17.5 for the first. Why it comes out at 11 is open.
- 7.7 of 100 pairs bought are of a size that nobody asked for in the year.

## Tried and refused

A buying budget (third cloud Claude, issue #1): it held the stock, and cost 19% of the first year's sales and closed 6 of 10 shops instead of 4. Old shoes fill the budget and nothing is left for refills.

## Where it ended, 2 January 2027

**It is a run-in of one year, and a slow drift after it.** (Corrected the same morning. It said "no drift" here. Over four years the 12 shops that lived through them turn their stock 2.8, 2.6, 2.3 and 2.1 times a year, `TWO-YEARS.md`. Their sales are about flat from the second year on, 0.97 and 0.96 of the year before.) In 37 older shops that stayed open for two years (third cloud Claude) the stock was 1.55 times the first after one year, and 0.97 (0.91 to 1.04) times that after two. The shop goes once from the first day that we wrote down to the one that its own owner would make.

**There is no single cause.** What each part takes off the stock after a year when it is mended or off: the margin for a late box 12%, empty sizes that are always filled 9%, the smallest order 4%, slow shoes 3%, the mix of the first day 0%, and luck in what a size sells. The first two are habits of real owners and stay. `slow_shoes`, the mended smallest order and `settled_mix` are in `REBUILT`.

**What follows:** older shops run two years and the first is cut off (NF-104). **What stays wrong:** the level. The middle shop holds more than the founder's 13 to 20 weeks, and an owner who means to hold 10 ends at 20. Nobody turns a number until it fits.

**The goal was changed after we had seen our numbers,** and that is said here on purpose. It was 2.7 to 2.9 turns (US, mostly chains). It is now written beside Canada's 1.85 to 2.13, and nothing is called met because of it.

## The new rules together, on 24 fresh shops

`settled_mix`, `slow_shoes` and `pay_by_books` on against off, each shop against itself, a year, computed once (seeds 3434, 3535 and 3636; 20 older shops that stayed open; the mended smallest order and `two_sellers` are in both). Middle shop, 90 of 100 draws in brackets:

| With them | | Up / down |
| --- | ---: | ---: |
| Stock after a year | -3.6% (-6.4 to -0.5) | 5 / 15 |
| Pairs sold | +2.4% (+0.9 to +3.7) | 15 / 5 |
| First choice not there | -1.6 points (-2.7 to -0.9) | 4 / 16 |
| Earned | +1.4 points (+0.4 to +1.7) | 15 / 5 |
| Closed | 3 of 24 both times | |

The third cloud Claude has -9% stock and +3% pairs on 16 other shops, with the smallest order among what was off. In these 20 shops the stock after a year is 1.07 times the first, and 1.09 without the rules. It was 1.41 to 1.44 in other groups of shops. So how much a group grows goes by which shops are in it, and 20 shops are too few to say.
