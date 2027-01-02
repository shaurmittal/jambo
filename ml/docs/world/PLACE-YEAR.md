# The twelve months of a shop

`world/place_year.py`, setting `place_year`, off by default. Built on 2 January 2027 from Ishnoor's answer of that day (`docs/realism-rebuild/17-founder-answers-2-january.md`).

## What was wrong

**Two shops in three had a wave over the year whose best day was any day at all** (`traffic.py`, `annual`), with up to 65 of 100 more or fewer visits. 144 shops, visits that could be expected in a year, before any luck of the day:

- The middle shop was right: December 1.56 times a mean month, January 0.80.
- The single shop was not: December was the best month of 48 of 100, and January or February the worst of 44 of 100.
- **And its owner never heard of it.** `season_view` knows five seasons of the calendar and nothing of that wave. So owners ordered against a swing that they could not see.

## What it does

- The wave is gone.
- The months of a shop go by its place. Ishnoor gave twelve numbers for the Bay Area and twelve for Toronto and Waterloo, as middles of ranges. A shop in between has something in between, by how hard its winters are (`climate.py`).
- February goes by the country.
- The holidays of `calendar.py` stay and shape the days. What is missing to the month comes on top, and goes evenly from the middle of one month to the next.
- A shop has as many visits a year as before.
- An owner who sees seasons knows what is usual in their town, and sees what is their own shop's alone as well as they see the rest. 3 owners in 10 still see nothing.

## Where each number comes from

| What | From |
| --- | --- |
| Twelve numbers, two places | The founder, as a direction to start from |
| The places between | Our assumption |
| 0.5 to 1.5 as strong, 6 of 100 a month apart | Our assumption |
| Which months running and occasions move | The founder's directions. The sizes are ours |
| 1 shoe shop in 5 for running, 2 clothing shops in 5 for occasions | Our assumption |
| A campus with two terms or three | The founder's directions. The sizes, and 8 of 100 shops, are ours |

## What it does not do

- A running shop sells for its months and not other shoes. Its range is as any shoe shop's.
- No town has a name. A race, a festival or a parade is a fair in `known_dates.py`.
- San Francisco and Walnut Creek differ only by how hard their winters are. A cold August is not there.
- A single shop can still have its best month in another month than December. `swing` in `calendar.py` gives good and bad weeks of any size up to 0.8 on a log scale, and that is not touched here.

## With `winters`, on 24 fresh shops

Seeds 4040, 4141 and 4242, a year, each shop against itself, computed once. Both settings on (`0cecfe7f`) against both off (`ad6a672b`, which is the same world without them). 23 shops that stayed open, middle shop, 90 of 100 draws in brackets:

| With them | | Up / down |
| --- | ---: | ---: |
| Visits | +0.3% (-0.4 to +1.7) | 14 / 9 |
| Pairs sold | +1.4% (-0.7 to +2.7) | 14 / 9 |
| Stock after a year | +1.0% (-5.4 to +2.6) | 13 / 10 |
| First choice not there | +0.1 points (-1.4 to +1.1) | 12 / 11 |
| Earned | +0.5 points (-0.1 to +1.3) | 14 / 9 |
| Closed | 1 and 1 of 24 | |

**The line was written before:** pairs and closings within 5%, for no trade is added. It holds. One year holds one winter, so this says nothing about what a winter without snow does to a shop. Whether the lazy buyers still win is being run. Both stay off until somebody who did not build them has judged them.

## Mended on 2 January 2027, after the independent checker

**February was 8 of 100 too low.** Ishnoor's twelve numbers are whole months, and we took them for a mean day of each. So a short month lost its days twice. Now each is divided by its days first. Of 231 and 249 shops of fresh seeds (9201 to 9240) the middle one is within 5 of 100 of his numbers in every month, but for December in the hardest places, which is 6 too low because some of these shops sell for running or stand at a campus.
