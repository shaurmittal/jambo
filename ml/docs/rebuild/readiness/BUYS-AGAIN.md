# `buys_again`, judged on towns that nobody had seen

2 January 2027, independent checker. Built by the World lane, judged by lines that I posted on issue #1 (comment 8311361061) before the first run. 18 older shops of 18 towns (seeds 9601 to 9629) that let their range run down and open with at most 5,000 pairs, four years, each once as it is and once with `buys_again`. `moves_on` and `old_street` are on in both. 36 runs, none broke, computed once.

| Line | What came out | |
| --- | --- | --- |
| 1. Shops open all four years: sales of year four against year two, street divided out, above 0.85 in the mean | 0.98 (0.85 to 1.13) with it, 11 shops. 0.84 (0.70 to 1.02) without, 14 shops | holds |
| 1. The same shops sell more in year four than without | 1.25 times as much, 9 of 11 shops | holds |
| 2. It fails if three or more shops more close | 7 of 18 close with it, 4 without. Nobody was saved, and three closed more | **fails** |

**So by the lines it fails, and I do not call it ready.** What it was made for it does.

- **The three that closed more** are 9608/31, 9609/10 and 9626/13, on days 1417, 1279 and 1194. All three stay open to the end without it. Why they close I have not looked at.
- **Three against none can be luck:** if nothing were changed in the risk, three out of three that differ go the same way 1 time in 8 on one side. 18 shops cannot say more.
- **There is an argument for it all the same.** That shops which buy nothing new hardly ever close was itself the fault that the World lane wanted mended. 7 of 18 in four years is about 11 of 100 a year, 4 of 18 about 6. Ishnoor asks for 4 to 8 for older shops. I made the line before I saw this, and it stays as it is.
- **Without it these shops fell less than my eight before:** 0.84 and not 0.65. So the eight were partly an unlucky draw.
- **The step of year two stays:** 0.85 (0.74 to 0.98) with it, 0.76 (0.68 to 0.85) without, both with the street divided out.

Ranges hold 90 of 100. `scripts/last_gate_run.py` runs a shop, `scripts/buys_again_read.py` reads them.
