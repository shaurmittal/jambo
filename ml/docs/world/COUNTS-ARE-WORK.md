# A count takes hours, and can be wrong

With `stock_counts` every owner has a way to keep the stock record right. **But a count cost nothing and was never wrong.** In a real shop somebody is paid for it, and they miscount now and then.

**The setting is `counts_are_work`, off by default and not connected yet.** It needs `stock_counts` and `staff_roster`. The code is `world/counts_are_work.py`, the patch for the runtime is [trial/counts-are-work-runtime.diff](trial/counts-are-work-runtime.diff).

## What Ishnoor said (1 January 2027), as the checks lane wrote it down

A count costs hours and is itself wrong 1 to 3 times in 100. Some owners look at the best-selling fifth every week. **These are middles of ranges with exceptions, and no measurements.**

## How it works

1. **Somebody counts 150 to 600 pairs an hour.** A shop with paid staff owes them for it on the next payday (`staff/count/` in the books). In a shop without staff the owner does it and nobody is paid.
2. **A size that looks odd, or that somebody asked for and was gone, is looked up in passing.** That costs nothing, as before.
3. **Of 100 sizes that are counted, 0.5 to 3.5 are written down wrong,** most by one pair, and more often too few than too many. An empty shelf is counted right.
4. **About one owner in three has every size of the best-selling fifth of the shoes counted once a week,** on a fixed evening. An owner without staff counts as many as the evening allows.

| What | Range | Where it is from |
| --- | --- | --- |
| Pairs an hour (`PAIRS_AN_HOUR`) | 150 to 600, by ratio | Our assumption |
| Sizes written down wrong (`WRONG`) | 0.5% to 3.5% | Around Ishnoor's 1 to 3 |
| Wrong by one pair, and not by two (`BY_ONE`) | 85 of 100 | Our assumption |
| Too few, and not too many (`OVERLOOKS`) | 60 of 100 | Our assumption |
| Owners who look at the best every week (`LOOKS_WEEKLY`) | 35 of 100 | Ishnoor: some. The number is ours |
| What counts as the best (`BEST`) | The best-selling fifth of the last four weeks | Ishnoor |

## What it does

24 shops (seeds 42 and 7), 365 days, `REBUILT` on `b55f44e` (before `pays_first` was joined), each shop against its own control. Computed once.

| In the middle shop | Counts are free and right (as today) | As drawn | Nobody looks weekly | Everybody looks weekly |
| --- | ---: | ---: | ---: | ---: |
| Of 100 sizes and days, the record is wrong | 10.0 | 11.7 | 11.7 | **6.4** |
| The same for the best-selling fifth | 18.1 | 15.3 | 21.2 | **5.9** |
| The record says there is a pair and there is none, best fifth | 1.65 | 1.22 | 1.50 | **0.32** |
| Paid for counts, of 100 dollars sold | 0 | 0.06 | 0.05 | 0.72 |

| Against | Earned at 26 weeks, points of sales | First choices missed, percent |
| --- | --- | --- |
| As drawn, against today | **-0.2** (-0.8 to -0.1), 1 gains / 6 lose | -0.6 (-1.3 to -0.2) |
| Everybody looks weekly, against nobody | **-0.6** (-1.0 to -0.3), 2 / 8 | -1.5 (-4.0 to +0.2) |

(In brackets: where the middle shop lands in 90 of 100 draws of shops. Gain or lose: by more than a point.)

- **A full count is cheap:** about 5 cents of 100 dollars sold. So the yearly or twice-yearly count stays what it was.
- **A weekly look at the best makes the record of those shoes right, and costs more than it brings back in our world.** The record is wrong a third as often, slightly fewer shoppers go without, and the shop earns about half a point less. This goes by our own range for how fast people count. **It is no advice to a real shop.**
- **A wrong count does little by itself.** Seen on an older version, `b4f6f64`: with the same owners and counts that are always right, the middle shop earned 0.1 points more (0.0 to +0.5).

## What it does not do

- **The hours are on top of the week.** Staff come earlier for it, and nobody has less time for shoppers.
- **An owner without staff who counts the whole shop** does it before opening. It costs them nothing in our numbers, although it is days of work.
- **No row says that a count was wrong.** It can be seen by setting the record beside the shelf in the hidden tables.
- **Nobody counts twice.** Real shops count again what looks wrong.

## Tests

`tests/world/test_counts_are_work.py` has 22, and the patch brings 10 on whole shops. We planted mistakes in the rule and 13 more in the wiring. The tests found all but one, and that one changes nothing that we could see: whether sizes the shop does not have are left out before or after they are counted. With the setting off both reference fingerprints are as they were.
