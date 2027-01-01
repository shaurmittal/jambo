# A third audit, of the rules of 1 January, by somebody who built none of them

An agent of the checks lane's session, told to break `bec76cce` and given no result to confirm. It ran 16 shops (seeds 606 and 707) for a year and read the code. Its findings, in its order, and what
was done. **Everything marked mended is in `711fe94e`.**

| Finding | How bad | What was done |
| --- | --- | --- |
| "Six weeks of stock beats the owner" was no fair comparison. Any other `buying_rule` also takes away what the owner knows of seasons, orders ahead and careful refills, and it changes the markdowns. +3.6 as it was, **+0.6** with the owner left whole | Would change a conclusion | Withdrawn in the paper and on the issue the same hour. `stress.py` has a fair test, "refills to six weeks", beside the old one |
| Shops without paid staff counted in the tests of staff hours. Of the 12 with staff 11 gain by halving them, about +1.7 | Would change a conclusion | The table leaves out shops that a test does not reach, and says how many |
| "Three times the stock" began below zero in 14 of 16 shops, so it tested a debt | Would change a conclusion | Run both ways: paid for, and in debt |
| "Hears more requests" was an adviser with a notebook | Would bias | Renamed, and the adviser with the sales alone stands beside it |
| Overheads and loans go by planned sales. Of real sales the overheads were up to 21% and one loan 20%. A family's rent left no room for its overheads | Would bias | The papers say so. A family's rent leaves room now |
| A shop that owns its building never paid for what broke in it | Would bias, small | Mended: a usual rent is the limit |
| Cover: wages that were cut still held the full usual cover, and a shut day shrank the owner's week | Small | Mended, both |
| In a slump, people of a shop that gains minded prices less | Small | Mended |
| Closeouts hardly reach anybody | Cosmetic | Was in the paper |
| "Something larger is missed" on full days was not so | Wording | Corrected |

**It checked and found right:** the cash of all 16 shops, rebuilt from the postings for every day. Each overhead, repair and damage once, on its day, in the right amount. No bill after closing. And no leak: with
everything after day 120 changed, every observed row before it stayed the same, in 4 shops over 200 days.

**It did not check:** the price and markdown tests, the tables of the missed-demand example, a deep slump, export files on disk, and whether the ranges are true. `settled_stock` and `known_dates` were only read.

**The lesson for the next test:** a switch is no experiment. Before a rule is set against the owner, count what else the switch changes.
