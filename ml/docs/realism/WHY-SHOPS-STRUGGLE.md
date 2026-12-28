# Why shops struggle, and whether ours do

28 Dec 2026, 18:45 IST. **Ishnoor's list of 26 reasons, held against the code** at `shaurya/simulation` `8772f1c`. Ishnoor adds that these are only some of the many reasons. "In our shops" was read from the code. **How many shops each reason hurts was not measured.**

**On that day 4 were in, 10 partly in and 12 not.** No number here is a range for the simulator.

## Why shops struggle and close

| Reason | In our shops | What we have, and what is missing |
| --- | --- | --- |
| Buying too much for the peak | Yes | Owners guess the seasons, well, badly or not at all, and can buy new styles deep (`season_view`, `launch_packs`) |
| Core sizes gone, odd sizes left | Yes | It comes about by itself: some sizes sell faster, and stores drift from the usual sizes (`size_lean`) |
| Late deliveries that miss the season | Partly | Boxes come late and some styles are seasonal. Owners who cancel a late order are built (`late_patience`, `shaurya/world`) and not wired |
| Rising rent and extra charges | Built, off | Rent exists (`fixed_costs`). A rent that goes up is built (`other_costs`), off by default |
| A second shop too soon | No | Each history is of one shop |
| Costly debt | Built, off | A loan with monthly payments is built (`other_costs`), off by default |
| Suppliers cut the credit | Built, off | Before, owners ordered only what their cash covered: 31 of 563,983 suppliers' bills in 128 stores were paid late. With `supplier_credit` they buy on credit, and a supplier that is paid late wants cash and then stops |
| Brands sell direct and cheaper | Partly | `shopper_types` has people who try a shoe on and buy it elsewhere (built, not wired). `lasting_loss` lets customers leave for good, whatever the reason |
| A big neighbour leaves | Partly | A shop can fade over 250 to 500 days (`drift`). No sudden loss that stays |
| Weather and shocks | Partly | Weather in blocks of three days, and shocks of one day. No roadworks for months |
| Theft and staff fraud | Partly | Stock vanishes, more in some shops (`record_habits`). No fraud by staff, such as false refunds |
| A worn-out founder | No | An owner's habits stay the same for the whole history |

## Why shops just struggle

| Reason | In our shops | What we have, and what is missing |
| --- | --- | --- |
| Old stock kept for years | Yes | Some owners wait up to 180 days before a markdown, and leave up to half of the slow items at full price (`owner_habits`) |
| Ordering by feel | Yes | Up to half of an owner's orders are not what the sales say (`changes_share`, `doubt_share`) |
| Too many brands, too little of each | Partly | Wide ranges with few of each size, and many suppliers. A brand as such does not exist |
| Messy shop and back room | No | A shoe that is in stock is always found |
| Constant discounts | Partly | Some owners run many offers. **Shoppers never learn to wait for them** |
| Many returns, slow restocking | Partly | Returns differ by shop, and some items cannot be sold again. The others are back on the shelf at once |
| Card fees and freight | No | Neither is paid |
| No view of profit or wrong bills | Partly | Suppliers' bills can be wrong. The owner catches every bill that is too high. An owner who does not is built (`shaurya/wire-pay-by-record`) and not in the plan yet |
| Counting by hand | Partly | Counts are rare and records drift. The time it costs is not there |
| Shop and online stock apart | No | No online shop |
| Weak training, staff who leave | No | No staff but their wages |
| No phone numbers or emails | No | Nobody is won back by a message |
| Stale marketing | No | Shops differ in visitors, and nothing says why |
| Old layout, light or fitting | No | Shops differ in how many visitors ask for something, and nothing says why |

## What we propose

**Ishnoor said yes to all three on 28 Dec 2026, 18:52 IST.** Shaurya said yes as well. **They are built** on `ishnoor/wire-struggles` `d0214cd`, off by default, and measured on four seeds ([HANDOFF](HANDOFF.md)). The table above says what there was before, apart from the rows marked as built.

A reason is worth building when it changes what is ordered, sold or paid, because that is all a model sees.

**Before the first dataset, each a small setting that is off by default:**

1. **Suppliers who cut the credit.** A shop that pays late has to pay on delivery, and later gets nothing. And owners buy on credit, which Ishnoor asked for.
2. **Money that leaks away.** Loan repayments, card fees, freight and a rent that goes up. Before this, 36 of 128 shops lost money on their trade, and 50 do with all three.
3. **A lasting loss of customers.** From one day on fewer come, for months or for good: a neighbour leaves, a road is dug up, a brand sells direct. One setting covers all three.

**After the first dataset:** shoppers who learn to wait for discounts, an owner who does not catch wrong bills, and an owner who tires.

**Leave out for now:** training, marketing, layout and phone numbers. In the records they would all look like "fewer people buy", which our shops already differ in. A second shop and an online shop are other businesses than the first dataset is about.

**A warning.** All three make shops weaker, and too many are too weak already ([GATE](GATE.md)). With all three on, 8 of 128 stores close within 16 months and not 4 (four seeds). `level_shelves` still has to be measured together with them.
