# Three rules for stock, judged: `stocks_as_meant`, `year_memory`, `hopes_in_sales`

2 January 2027, independent checker. I built none of them. Joined on `aa33f17b` on my own machine. Seeds 9001 to 9015, used by nobody: 45 older shops and 26 new openings with at least 200 wishes a week, among them all with 169 shoes or more. Two years, each shop against itself, one rule at a time. 175 runs, none broke off, computed once. **The lines were posted on issue #1 before the first run, and nothing was read before the last one.** Ranges hold 90 of 100. They treat shops as on their own, and there are 15 towns, so the true ranges are somewhat wider.

## The verdicts

| Rule | Line | What came out | |
| --- | --- | --- | --- |
| `stocks_as_meant` | Agreement between the stock an owner means and the stock after a year rises by 0.2 or more | From 0.48 to 0.63: **0.14** (0.05 to 0.26) | **misses its line** |
| the same | Stock, pairs and sales of the middle shop move by no more than 5% | +3%, +1%, 0% | holds |
| `year_memory` | Less stock after two years, whole range under 1 | 0.95 (0.94 to 0.98) | **holds** |
| the same | Pairs no more than 2% down, wishes met no more than 1 of 100 down | 1.00 (1.00 to 1.01), +0.2 | holds |
| the same, sizes gone at least half of year one | No worse than 2 wishes of 100 | +0.7 (-0.7 to 2.1), 25 shops | holds |
| `hopes_in_sales` | 62 of 100 new openings that miss their plan lies inside the range | 13 of 25, 52 (36 to 67). Without it 24 of 25 | **holds** |
| the same | No more close in two years than without it | 2 of 26, and 4 without | holds |

## What they mean

- **`stocks_as_meant` does something, and too little.** The rise is real, for its range stays above 0, and after two years it is 0.23. But I had asked for 0.2 after one. It does no harm to the middle shop. In the widest ranges the sales of the second year were 9% lower, and those are only 5 shops. Who wants to switch it on can say that it helps a little. They cannot say that it passed.
- **`year_memory` is safe and small.** It takes 5% off the stock and costs nothing. It does not stop stock from growing. **Passing my line is no reason to switch it on:** Shaurya said today that owners look back a few weeks, and a season only for seasonal shoes. My line never asked whether owners do this. Their word goes before it, so it should stay off or be drawn for a few owners.
- **`hopes_in_sales` mends what was plainly wrong.** Without it nearly every new opening missed its plan and sold half of it. With it the middle one sells 97% of it (85 to 112). In the first year 1.7 wishes of 100 fewer are met, since less is bought for hopes.

## What this does not say

- **Nothing about closings.** Only 2 and 4 of 26 new openings closed in two years, where about 32 of 100 do in life. These are openings with many wishes, and the small ones close more often.
- Nothing about years three and four, or about the three together. The third cloud Claude has run them together.
- Small shops are not in it. 62 of 100 is a number that was given to us, and I did not open its source.

`scripts/three_rules_run.py` and `three_rules_read.py` repeat it.

# A lead of mine that failed: owners who stop buying

I had written that an owner who is short of money and stops buying may never begin again (`freeze` and `light season` in `rescues.py` have no longest time), and that this may be why some shops collapse. **Tested, and it is not so.** 20 small older shops, chosen by what their owner would try and not by how they did, four years on `e50cf425` with `moves_on`, with a longest time of half a year for both. The line: at least 10% more sales in year four in the shops that it touches.

| The shops it touched | Year four, or the day it closed, as it is | With a longest time |
| --- | --- | --- |
| 9306, 7 | 103,000 dollars | **65,000** |
| 8311, 0 | 121,000 | 122,000 |
| 8303, 1 | closed on day 796 | day 792 |
| 9308, 0 | day 822 | day 823 |
| 9313, 6 | day 427 | day 427 |
| 9314, 9 | day 741 | day 755 |

It saved none, and in the shop where I had found it sales were 37% lower. **So the stop is a sign of a shop in trouble and not its cause.** No rule needs to change for it.

(One of the 20 had not ended when this was written. It cannot turn the result.)
