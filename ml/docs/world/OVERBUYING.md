# The shops buy more than they sell

**In work (checks lane, 2 January 2027). Nothing is built and the cause is not found.** The find is the third cloud Claude's (issue #1): small older shops on `4ee5374e` bought 1.28 times the goods they sold in a year, and their stock went from 646 to 941 thousand dollars.

## What a mend is held to, written before building

- After a year the stock of an older shop is within about 10% of where it began, in the middle shop.
- Its turns are near the Census figure for shoe shops, 2.7 to 2.9 a year (R4-035).
- It is not judged by how the buyer who knows only six weeks does against the owner.

## Where to look, from reading the code only

1. `_pace_by_size` (`world/buying.py`) reads what a size sells from items that are known to sell, in the days they had stock. What never sold is left out, so the pace may be too high for a whole season's list.
2. `decide` (`world/merchant.py`) refills an empty size to at least one pair (`keep_stocked`), also when it sold none. The third cloud Claude counts 21 such pairs for every 100 sold.
3. `_part_of_the_shoppers` (`assembly_back_office.py`) lets the owner allow for only 0.3 to 1.0 of the fuller list, and one owner in five for none.
4. Nobody in the world looks at the whole shop's stock before a large buy. A real owner sees a full back room.

Next step: for each buy for a season, lay what was planned beside what the season sold, by cause.
