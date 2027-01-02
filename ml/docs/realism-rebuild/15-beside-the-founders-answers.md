# The world beside a founder's answers, 1 January 2027

**Newer numbers, from 24 fresh shops on 2 January, are in [16-before-and-after.md](16-before-and-after.md).** This page stays as it was written.

Ishnoor answered the questions we had for shop owners. **His numbers are directions for independent shoe shops in the US and Canada, with exceptions, and no measurements.** Nothing here has been compared with a real shop. Every run is computed once.

## Where the world was wrong

`scripts/realism_rebuild/beside_answers.py`. Before: 24 shops (1111, 1212, 1313). After: 16 shops (1313, 1414). The factors were read off 1111 and 1212. 1313 is in both columns, and 1414 is new. The runs after it was written have the stock of `fits_its_sales` and not yet its rent and staff, nor the other three settings.

| What | His answer | Before | After |
| --- | --- | ---: | ---: |
| Weeks of stock, mean of the year | 13 to 20 | **40** | 23 |
| Fullest month, emptiest month | 18 to 26, 8 to 12 | 51, 33 | 28, 14 |
| First choice not there, of 100 | 20 to 40 | 33 | 35 |
| Leave with nothing because of it | 10 to 25 | 20 | 18 |
| Take something else instead, of 100 such | about 50 | 34 | 43 |
| Stock that did not sell for 90 days, of 100 | 20 to 30 would gladly go | 59 | 48 |
| Arrive February to April, late July to October | two waves, the second larger | 40, 26 | 29, 32 |
| First cut, percent | 20 to 30 | 19 | 21 |

**Shops planned for twice the shoppers they serve.** So stock, rent and staff were all too large. That is mended by [`fits_its_sales`](../world/FITS-ITS-SALES.md). Three more settings follow his answers: [`sale_ladder`](../world/SALE-LADDER.md), [`steady_hours` and `tired_owner`](../world/WORN-OUT.md).

## What pays, in the same 24 shops before and after

Seeds 1515, 1616 and 1717, which nobody had looked at. Points of a shop's own sales against its own control, 26 weeks. In brackets: where the middle lands in 90 of 100 draws of shops.

| Changed | Without the four settings | With them |
| --- | --- | --- |
| half the staff hours (19 shops with staff) | +0.4 (-1.2 to +1.8), 7 gain / 6 lose | **-0.4 (-3.8 to +0.2), 4 / 8** |
| nobody but the owner | not run | -5.1 (-6.2 to -3.7), 4 / 14 |
| never marks down | +0.5 (+0.3 to +0.7), 6 / 1 | +0.4 (+0.1 to +0.8), 8 / 3 |
| slow shoes stay at full price | not run | +0.1 (0.0 to +0.6), 5 / 2 |
| a buyer who knows no seasons | +2.6 (0.0 to +5.1), 14 / 7 | +1.6 (-1.5 to +4.1), 14 / 9 |
| refills to six weeks | not run | +0.7 (-0.3 to +2.4), 11 / 5 |
| an adviser with the sales | not run | +0.3 (+0.1 to +0.7), 7 / 2 |
| an adviser with a notebook | +0.1 (0.0 to +0.5), 4 / 3 | +0.5 (+0.2 to +0.7), 6 / 3 |

- **Cutting hours now goes by the shop.** The owner works up to 13 hours a week more for it, and that is not in the numbers. At 20 dollars an hour 3 of the 19 would still be ahead.
- **Never marking down still pays a little.** His four suggestions for the cause were looked at. What is left at the end is valued by what would sell in 26 weeks and not at cost. The grade is profit and not margin. Old shoes that hardly anybody wants do not change it (World lane, [WHY-MARKDOWNS-LOSE.md](../world/WHY-MARKDOWNS-LOSE.md)). Steeper steps and cuts on odd pairs, his fourth, changed almost nothing.
- **Most of the notebook's gain is the adviser's.** Without a notebook it is 0.3. The 0.2 between them cannot be told from nothing here.
- **The ranges before and after overlap.** The direction is what he expected, and 24 shops are no proof.

## How the shops do

| The same 24 shops | Without | With |
| --- | ---: | ---: |
| The middle shop earns, of 100 dollars sold, before the owner's pay | 8.5 | 11.3 |
| Lose money | 9 | 7 |
| First choice missed, middle shop | 26 | 30 |
| Shops that miss over half | 5 | 6 |

**A correction.** The founders were told on the morning of 1 January that 6 of 24 shops lose money. In another 24 (1111, 1212, 1313), on the same version, it was 10. It goes by which shops are drawn: 25 in the three sets of 24 before today's settings, or about 35 of 100.

## Later the same day: why six shops missed over half, and a wall with an end

**In the shops that missed most, the owner had no time to order.** In the two where it was clearest, most misses were everyday shoes that had sold and were not ordered again. With six times the minutes the four larger shops missed about 30 of 100 and not 60. Without careful refills nothing changed. So an owner now orders in the quiet hours of the shop too: [`quiet_hours`](../world/OWNER-EVENINGS.md). A founder's other wish, a wall with so many places, is [`wall_room`](../world/WALL-ROOM.md).

| The same 24 shops | Before | `quiet_hours` | And `wall_room` |
| --- | ---: | ---: | ---: |
| First choice missed, middle shop | 30 | 27 | 26 |
| Shops that miss over half | 6 | 2 | 2 |
| Lose money | 7 | 6 | 6 |
| The middle shop earns, of 100 dollars sold | 11.3 | 10.9 | 10.2 |

| Changed, 26 weeks, with both | Points of sales | Gain / lose over a point |
| --- | --- | --- |
| half the staff hours (19 shops) | -0.6 (-2.8 to -0.3) | 4 / 8 |
| never marks down | **+0.8 (+0.3 to +1.4)** | 11 / 4 |
| slow shoes stay at full price | +0.2 (0.0 to +0.9) | 8 / 2 |
| a buyer who knows no seasons | +0.7 (-1.4 to +2.9) | 12 / 9 |
| an adviser with the sales | **0.0 (-0.4 to +0.1)** | 2 / 5 |
| an adviser with a notebook | 0.0 (-0.2 to +0.4) | 4 / 5 |

- **The simple adviser is worth nothing now.** It was +0.3 and +0.5 before. Much of what it gave was reminding an owner who had no time to look. This is the rule in `world/adviser.py` and no trained model. It is what a better one has to beat.
- **The wall did not make marking down pay.** Most shops sell as many pairs with it as without.
- At 20 dollars for the owner's own hour, halving the staff pays in 2 of 19 shops.
- These are the shops in which the fault was found. Fresh ones are below.

## Fresh shops, and whom an owner pays first

24 shops nobody had looked at (seeds 1818, 1919, 2020), a year, computed once. [`pays_first`](../world/PAYS-FIRST.md) is the World lane's rule, joined the same evening.

| The same 24 fresh shops | Without `quiet_hours` and `wall_room` | With both | And `pays_first` |
| --- | ---: | ---: | ---: |
| First choice missed, middle shop | 35 | 30 | 30 |
| Shops that miss over half | 3 | 2 | 2 |
| Lose money | 11 | 9 | 9 |
| Close within the year | 3 | 2 | 1 |
| The middle shop earns, of 100 dollars sold | 2.9 | 6.3 | 6.3 |

**The quiet hours help here too, and less than in the shops where the fault was found.** `pays_first` moves few shops. The closing it takes away is put off and not avoided: that shop ends the year with $309 in the bank and owes $35,736. A supplier who ends it is being built by the World lane.

| Changed, 26 weeks | Fresh 24 | All 48 of the day |
| --- | --- | --- |
| half the staff hours (18 and 37 shops with staff) | -0.4 (-2.5 to +0.8), 5 gain / 9 lose | -0.6 (-2.5 to +0.4), 9 / 17 |
| never marks down | +0.8 (0.0 to +2.3), 10 / 3 | +0.8 (+0.3 to +1.3), 21 / 7 |
| an adviser with the sales | +0.1 (-0.4 to +0.5), 2 / 4 | 0.0 (-0.3 to +0.2), 4 / 9 |
| an adviser with a notebook | -0.1 (-0.5 to +0.4), 5 / 5 | 0.0 (-0.2 to +0.3), 9 / 10 |
| a buyer who knows no seasons | **+4.7 (+2.7 to +6.4), 17 / 5** | **+2.7 (+0.4 to +4.7), 29 / 14** |

(The first 24 of the 48 were run without `pays_first`.)

- **The largest fault left is the buyer who knows no seasons.** On fresh shops it is plain.
- **What we suspect and have not tested:** that plan also puts back one pair of every size that is gone, whether it sold or not (`_weeks_of_stock` in `assembly_buying_rules.py`), and it orders nothing ahead. So it may win by whole runs of sizes or by buying less at once, and not by knowing no seasons. Next: the same plan without that one pair, and the owner with it.

## What is still open

1. **Never marking down pays more again,** in 21 shops of 48. What to do about it is a question for a shop owner.
2. **Two of 24 shops still miss over half of the first choices.** Both are small, hold far too many shoes for what they sell, and lose money.
3. **One factor for all shops.** An owner here does not know their own last year.
4. **A seasonless buyer beats the simulated owner** in 29 of 48 shops and loses in 14. See the fresh shops above.
5. **Who is paid first, and counts that cost and err:** World lane. Deals with brands: the third cloud session.
