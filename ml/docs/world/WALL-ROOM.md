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

## What it does not do

- **A shoe on sale takes as much room as any other.** In life it goes to a rack where many fit. That would speak for marking down, no number was found, and it is left out rather than guessed.
- **A table in the middle, a window and a tent outside** are not in it.
- **The wall does not grow** when a shop takes on more brands.
- **The adviser does not know how many places there are.**
