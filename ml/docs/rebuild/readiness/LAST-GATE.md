# The last gate: what has to hold before a training label is allowed

2 January 2027, independent checker. **Written before any place of it was run, and changed once, the same evening, still before any was run** (see "What was changed"). It turns Ishnoor's goals of 2 January into lines that a script judges. Passing it allows nobody to train or to make a dataset. Only Ishnoor and Shaurya decide that.

## When it is run

Once, when every mend that is meant to go in is joined and switched on in one commit, and all lanes say on issue #1 that they are done. Earlier tries belong on other towns, and every lane has its own.

**Seeds 13001 to 13200 are kept for it.** Please run nothing on them before. If the gate fails and something is mended, those towns are used up, and the next try needs new ones.

## Which shops

In each town the first older shop and the first new opening, of any size (`last_gate_places.py`). One of each, because shops of one town share its luck. Four years of 364 days.

## The lines

Ranges hold 90 of 100.

| | Goal | Holds | Fails |
| --- | --- | --- | --- |
| New openings, year one | 15 to 20 of 100 close | The number lies in the goal, and its range goes no lower than half the low end and no higher than one and a half times the high end | The whole range lies outside the goal |
| New openings, years two to four | 10 to 12 a year | the same | the same |
| Older shops, all reasons | 4 to 8 a year | the same | the same |
| Older shops, out of money | 3 to 6 a year | the same | the same |
| Older shops open all four years: sales from year two to year four, each one's street divided out | about the same | The mean is within 2 of 100 a year, and its range within 4 | The whole range is more than 2 of 100 off, **or more than two thirds of the shops go the same way** |
| Visitors by the street alone, years two to four, **all** older shops, also those that closed | about the same | the same as for sales | the same as for sales |

- **The second way to fail is Ishnoor's ratchet:** 15 shops of 15 that all fall a little have to fail, however small it is.
- **Each shop's street is divided out of its sales.** The run script works out who would come by the rules alone, with no owner and no shelf in it. That is luck of the place, and it moves sales by about 11 of 100 a year.
- **The street has a line of its own,** or a world whose streets all empty would pass.
- **It passes** if nothing fails and the four lines about older shops hold (two about closings, one about sales, one about streets). New openings may stay open, and then that has to be said.
- **If it can neither pass nor fail,** the second hundred towns are run and all 200 are read together, once. No third hundred.

## How sure it is

Worked out on made-up numbers of closings and sales, with no shop run. Shops were given the spread that I measured in the 47 older shops of `FOUR-YEARS.md`: 13 of 100 a year in sales with the street divided out, 11 in streets. Of 100 tests:

| If the truth were | 100 towns: passes, open, fails | 200 towns: passes, open, fails |
| --- | --- | --- |
| Just as the goals say | 50, 44, 7 | 86, 11, 3 |
| Half as many closings again | 4, 14, 82 | 1, 3, 96 |
| Twice as many closings | 0, 0, 100 | 0, 0, 100 |
| The right closings, but sales fall 4 of 100 a year in the mean | 4, 52, 44 | 2, 36, 62 |

- **A world that is right will mostly need the 200 towns.** A world that is clearly wrong is caught with 100.
- **Weak spot:** a fall of 4 of 100 a year that hits only some shops passes 2 to 4 times in 100 and often stays open.
- The goal of 10 to 12 is so narrow that even 200 towns cannot prove it. They can only show that it is missed.

## What was changed

On the evening of 2 January, with no place of it run. At first only `drift` was divided out. The World lane, the Mac and I then saw that the whole street decides a good part of what single shops sell, in sets of up to 30 places. So the whole street is divided out, and it got a line of its own. Nothing else changed. **From now on nothing changes without all lanes knowing it.**

## Beside the lines

The script also prints, with no line: the step from year one to year two, the last whole year of shops that closed (so that those who lived do not look better than all), stock, and where wishes go. Misses have two tags as Ishnoor asked, and two more so that neither of them is blurred:

| Tag | What it is |
| --- | --- |
| `missing_size` | The shoe is there and this size is not |
| `retired_sku` | The owner had dropped the shoe, and no pair is left |
| `sold_out_shoe` | No pair is left, and the owner had not dropped it |
| `size_was_there` | The pair was there and they still did not take it: not seen, or nobody was free |

Shelves are read in the evening, so a last pair sold that day counts as gone.

## How to run it

In `ml/`, on the commit that is judged:

    PYTHONPATH=src python docs/rebuild/readiness/scripts/last_gate_places.py 13001 13100
    PYTHONPATH=src python docs/rebuild/readiness/scripts/last_gate_run.py SEED INDEX OUT.json setting=value ...
    python docs/rebuild/readiness/scripts/last_gate_read.py ALL.jsonl
    python docs/rebuild/readiness/scripts/last_gate_read.py --strength

My shops of this length took 11 minutes each in the mean, four at a time. So 200 places are about 9 hours on one such machine, and about 3 on three. A place that breaks off is run once more, and if it breaks again it is named. **Nobody reads a result before the last one is in.**

## What was checked, and what it cannot say

- The reading script gives the expected answers on 200 made-up shops. The run script went through one small shop over four years, on a seed that is used already. The large ones are untested.
- **The world gives older shops no age.** So "ten years and more" and "two to five years" cannot be told apart, and every older shop is judged by the goal for ten years.
- New openings are followed for four years and not five.
- Sales are in dollars, and brands raise their prices a little every year. Pairs are printed beside them.
- It says whether the world meets the founders' goals, and not whether those are true of real shops.
- Seasons, prices, winters and the three rules for stock have lines of their own. This gate does not repeat them.
