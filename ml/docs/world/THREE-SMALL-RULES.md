# Three small rules: who makes the good shoes, picked-over shoes, and brands that change

2 January 2027. The independent checker looked at what Jambo's five parts could learn from the made-up shops (`docs/rebuild/readiness/` on `cloud/rebuild-check`). Three things could not be learned at all, because the world did not have them. Each is a file of its own and off by default. **Nothing calls them yet:** the Mac connects them with a patch.

Every number is **our assumption**. None was measured in a shoe shop. Nothing was set to reach a result.

| | Without it | With it | File |
| --- | --- | --- | --- |
| `brand_taste` | The name of a brand says nothing about how well its shoes sell | In most runs some brands have more of the shoes people want | `world/brand_taste.py` |
| `broken_runs` | A shoe with two sizes left sells those two as well as before | Fewer people notice it, also those whose size is there | `world/broken_runs.py` |
| `brand_turns` | A brand delivers on the last day as on the first | One brand in five a year gets worse or better at delivering, for good | `world/brand_turns.py` |

## `brand_taste` (register RB-101, checker 4.4)

**What a shop owner would say:** "Everything from that brand sells."

It says which brand makes which shoe, and nothing else. No shoe is wanted more or less than before, and no shopper, price or pair moves. A liked brand gets more of the good shoes.

| What | Range | Why |
| --- | --- | --- |
| The part of the difference between shoes that goes with the brand, one for a run | 0 to 40 of 100 | Nobody has measured it for shoe shops, so "nothing" is in it. The most would leave over half to the shoe itself |
| The part of a brand's standing that is the same in every shop | 70 of 100 | A brand people love is loved in most towns, but not in all |

- **What comes out is a little less than what was drawn,** 85 to 95 of 100 of it, because a shop buys from few brands and no standing counts beyond 2.5 usual differences.
- **Simple on purpose:** colour, price and the kind of shoe still say nothing. RB-101 is only half answered.
- **The owner does not know it yet.** They buy by their own eye, as before. An owner who buys more from a brand that sells is a rule of its own.
- **What would settle it:** a year of one shop's sales with the brand on each line.

## `broken_runs` (checker 3.7)

**What a shop owner would say:** "Once only the 6 and the 12 are left, nobody looks at it."

| What | Range | Why |
| --- | --- | --- |
| Shops where it makes no difference | 20 of 100 | It may not be true at all |
| From what share of its sizes a shoe looks picked over | 25 to 60 of 100 | A US study found such a line and did not print where (R6-078). The `wall_room` rule calls a shoe odd below 35 |
| Who still notices it when next to nothing is left | 30 to 90 of 100 | Very wide, since there is no number |

- It falls evenly between the two. Who came for that very shoe still asks for it. The others do what they do when a shoe is gone: take their second choice, look around, or leave.
- **It makes missing sizes cost more,** and so makes filling up and clearing out worth more. That is the point, and also the risk: it must be judged together with the markdown tests, and not by whether markdowns win.
- **What would settle it:** the stock and sales by size of one shop for a season.

## `brand_turns` (checker 2.8)

**What a shop owner would say:** "They used to be good. Since they changed warehouses, half comes late."

| What | Range | Why |
| --- | --- | --- |
| Brands with a turn in a year | 20 of 100 | Assumed. A shop with ten brands sees about two a year |
| Turns for the worse | 60 of 100 | A brand that delivers well has less to gain |
| How much likelier a late box gets, beside one on time | 1.5 to 4 times, or the other way round | Smaller than 1.5 nobody could notice. At 4 a brand with 15 late boxes of 100 has 41 |

- Late, short and never sent move together, for every shop that buys from the brand, on the same day.
- **Hidden.** The rows a shop sees are only its boxes. The turns go to the hidden record, so that a test can ask how soon they were noticed.
- **What would settle it:** two or three years of one shop's orders and deliveries.

## Checked

45 tests. 26 mistakes were planted in the three files and 25 are caught. The last one only leaves out a shortcut and changes no result.
