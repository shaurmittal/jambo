# The same shoe from a second seller

**The setting is `two_sellers`, off by default, and in `REBUILT` since 2 January 2027 (judged by the third cloud Claude). It needs `supplier_stock`** (and that needs `on_the_wall`). The code is `world/two_sellers.py`.

**A founder's answer** (Shaurya, 2 January 2027, for both founders): yes, a shop can buy the same shoe from two sellers. It bought from X and finds the shoe cheaper at Y. Or X has run out of the shoe or of a size while it is selling, and the shop buys from Y so as not to lose the sales. **How often, for which brands and at what price was not answered** (question 42 in [NOTES-FOR-SHAURYA.md](NOTES-FOR-SHAURYA.md)).

Without the setting every shoe has one seller, so "whom to order from" (2.9) is no choice at all.

## What it does

- **Some brands also sell through a wholesaler,** the same one for every shop. It has a part of their shoes, at a price of its own for each.
- **The wholesaler sends any number, in full, on the day it says, with a right bill.** It gives no credit, so the bill is due when the box comes. It is out of a size for weeks at a time, whatever the brand has.
- **Two things bring an owner there.** It is cheaper by enough, and this owner compares prices. Or the brand **has said** that it has none of it, this owner asks elsewhere, and it is not too dear. An owner never knows that a brand is out before the brand says so.
- **It is only for more of a shoe that the shop already has.** What is bought for a launch or a season comes from the brand. So does everything from a brand that sends nothing because it waits for its money: that is not one of the two cases.
- **How many to order is the owner's own rule as before,** at the wholesaler's price and wait.

The order is in `purchase_orders` with the wholesaler as its supplier (`wholesaler-of-supplier-12`) and its own price, and so are the receipt and the bill. Nothing else new is observed. What the wholesaler would have asked for a shoe that nobody ordered there is in no table.

## The numbers, and why

Every number is our assumption. None was measured in a store or taken from a dataset.

| What | Number | Why |
| --- | --- | --- |
| Brands that sell through a wholesaler too | 35 of 100 | Many brands only sell to shops themselves |
| Of such a brand's shoes, those the wholesaler has | 20 to 80 of 100 | It picks what sells everywhere |
| Its price against the brand's | 0.85 to 1.3, mostly near 1.08 | It has to earn something too. Now and then it clears a lot |
| Days until the box is there | 2 to 10 | It sends what is on its shelf |
| It is out of a size | for 10 to 70 of 100 of the time, and has it again after 1 to 4 months | It buys a lot and sells it until it is gone |
| Owners who compare prices | 40 of 100, from 3 to 12% cheaper on | Few have the time |
| Owners who ask elsewhere when the brand is out | 75 of 100, up to 5 to 35% dearer | It is what Shaurya described |

## What it changes

18 shops (seeds 7, 11, 23 and 42), a year, each against itself, `REBUILT` on `4ee5374e`, computed once. In brackets: where the middle shop lands in 90 of 100 draws of shops.

- **10 of the 18 shops buy there at all.** In the middle shop 16 of 100 shoes have a second seller.
- **It is a small part:** 1,768 of 256,405 pairs ordered. 343 of the 506 orders there cost as much as at the brand or more, so they were for what the brand had run out of.
- **In those ten, the middle shop sells +0.5% more (+0.2 to +2.0).** Money and stock at the end: +0.2 points of a year's sales (-0.2 to +1.1). Single shops move from -4 to +9 points, mostly by chance.
- **2 shops close with it and 2 without it.**

So it is a real choice, and a rare one. **2.9 has something to learn from now, and not much of it:** 506 orders in 18 shop years.

## For whoever connects it to `REBUILT`

- `audit/dice.py`, `SHARED_WITH_REBUILT`: `"two-sellers-v1": "a brand sells through the same wholesaler to every store"`. I looked with it on: nothing else is shared, and no two places use the same dice.

## After the judging (third cloud Claude, 2 January)

- **No brand takes back a shoe of which some came from a second seller.** And no carton can bring a size that is ordered at the second seller on the same evening. Neither had happened in any run, and each now has a test that forces the case.
- **Whoever scores 2.9 has to take the money from `purchase_orders`.** The shop's own margin still goes by the brand's cost, also for pairs that were cheaper or dearer elsewhere.

## What is left out (INTERIM)

- Whoever asks a second seller is told at once, and asking costs the owner no time.
- The second seller is never late or wrong. It has no smallest order and no price for sending a box.
- It is a wholesaler, and no other shop or website.
- The table of prices that an owner compared is not kept. Without it a model sees what was paid and not what was turned down.
