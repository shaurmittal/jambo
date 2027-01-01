# A wall with so many places

**The setting is `wall_room`, off by default. It needs `on_the_wall`.** The code is `world/wall_room.py`. A founder asked for it on 1 January 2027: a shop has so much wall, and an old boot on it keeps a new shoe from being seen.

**Did it ever get that full?** In nine shops of seeds 1515, 1616 and 1717 (a year, computed once) five had over 15% more shoes than on the first day for most of the year. The fullest had 65% more. Four never or hardly went over.

## What it does

1. A shop has places for the shoes it opened with, and for a few more.
2. When there are more, the owner chooses which hang. Most hang what came in lately, then what sells, and take odd sizes down first. Some leave what hangs there, and then the new shoe waits.
3. **What is in the back is there.** Who asks for it by name gets it. Who chooses from the wall never knows of it, and takes another shoe or leaves, as with a shoe that is gone ([ON-THE-WALL.md](ON-THE-WALL.md)).
4. Who wanted it and did not see it is in the hidden table `not_on_the_wall`. No record of the shop has them.

| What | Number | Where it comes from |
| --- | --- | --- |
| Places | The shoes of the first day, times 1.0 to 1.4 | Our assumption |
| Owners who choose | 7 in 10 | Our assumption |
| A shoe is new for | 42 days | Our assumption |
| Odd pairs | Under 35 of 100 of its sizes | He said 25 to 30 of 100 of the run |

## What it changes

24 shops (seeds 1515, 1616, 1717), a year, with every other setting of `REBUILT`, computed once: 20 sell as many pairs to within one of 100, one sells 20 of 100 fewer and one 7 more. First choices missed in the middle shop: 26 and 27 of 100. **Never marking down still pays with it,** in 11 shops of 24. An owner who chooses well hides the slow shoes in the back, and that is nearly free.

## What it does not do

- **A shoe on sale takes as much room as any other.** In life it goes to a rack where many fit. That would speak for marking down, no number was found, and it is left out rather than guessed.
- **A table in the middle, a window and a tent outside** are not in it.
- **The wall does not grow** when a shop takes on more brands.
- **The adviser does not know how many places there are.**

## Does the wall fill up over two years?

Looked at on 2 January 2027, because the World lane found four times as many hidden wishes in the second year as at the start. 16 shops (seeds 2121 and 2222), two years, with the rules of that night but without `keeps_up`, computed once. In the middle shop 1 to 4 of 100 wishes meet a shoe that is there and is not seen, in the first year and in the second. It is much in three shops:

- **One shop took in twice the shoes it had room for** (283, then 560, for 262 places), and its owner never takes an old one down. 20 to 35 of 100 wishes.
- **In two shops most of it is odd pairs,** which are also passed over by `broken_runs`. That is meant.

**So the wall is not at fault, and no number was changed.** A range that doubles was: `keeps_up` now ties what comes in to what wears out.
