# Shoppers who mind the price on the tag

Without this a shop's shoppers either react to a published discount or do not, by the shop's own draw. In five shops of eight the ordinary shopper never does. And the tag itself is nothing to anybody: a shop that tripled every price is asked for exactly as much (reality audit, Agent 3, finding 8 and demonstration D1). So "never mark anything down" raised the gross margin in 12 shops of 12.

**The settings are `price_matters` and `price_times`, both off by default.** The code is `world/price_sense.py`. The runtime's part is `WorldDemand.sees_prices` in `assembly.py` and two lines of `core/store_run.py`.

## How it works

- **Every shop's shoppers set the price they would pay beside the price they are used to.** The usual price of a shoe is the brand's list price of the day. What they would pay is what the till says this morning: after a markdown, an offer, or a tag the owner changed.
- **One rule for cheaper and dearer.** A shoe at `r` times its usual price is wanted `r` to the power of minus the shop's elasticity times as much. At an elasticity of 2, a shoe at 80% is wanted 1.56 times as much.
- **Above the usual price the wish falls faster the further the tag goes.** There the power is the elasticity times `r`. At an elasticity of 2 a shoe at 120% is wanted 0.65 times as much, one at 150% 0.30 times, and one at twice the price a sixteenth. The usual price is what the same shoe costs elsewhere, so a shop above it loses its shoppers to the next shop. A cent above and a cent below the usual price move the wish by the same amount, so there is no step at the usual price.
- **Only the price asked counts.** A tag put up by a quarter and marked down by a fifth is the usual price, and sells exactly as much. A test holds that.
- **A shoe at its usual price is wanted exactly as much as without the setting.** So a shop that changes no price keeps every shopper, and a run with it on and no offers is the same run. A test holds that.
- **Bargain hunters react more strongly** (`shopper_types`: those who come for the price).
- **It takes the place of two older draws** that decided whether a discount moves anybody (`shopper.py` and `product.py`). Those stay as they are when it is off.

It has to be one rule for both sides. A world where a markdown sells more and a higher tag costs nothing tells every owner to raise all prices and then mark them down.

### One shoe takes sales from another (added Dec 31, 2026)

As first written, the chance that a visitor buys rose by exactly what a cheaper shoe won. So no shoe ever took a sale from another: an independent audit put 10 styles of 21 at 40% off, and the full-price rest was asked for exactly as often as before. A markdown was all gain.

- **Each shop draws the share of a cheaper shoe's new buyers who would otherwise have bought nothing** (`new_buyers`, call it `s`). The rest are taken from the shoes beside it in the same size.
- **How it is done:** the shoes of one size are together `m` times as wanted as at their usual prices, and the chance to buy is multiplied by `m` to the power `s`, where it was `m` itself. Who gets the sale is shared out as before.
- **A dearer shoe loses more than its price alone says,** `t` to the power `1/s` where the price says `t`. Some of its shoppers leave and some take the next shoe, which gains.
- **A shop that raises every price loses exactly what it lost before.** The two powers cancel. A test holds that.
- **A sale on everything wins less than the sum of its parts,** `t` to the power `s`. It moves shoppers between shoes that are all cheaper, and brings in fewer new ones than one cheaper shoe among full-price ones does for its size. **That is our assumption.** Nothing was found that measures a whole-shop sale in an independent shop.
- **At the usual prices nothing changes at all.**

With a share of 0.6 and an elasticity of 2, worked out on one drawn shop and its first wishes only:

| What is done | The shoes it is done to | The other shoes | The whole shop |
| --- | --- | --- | --- |
| Every other style at 80% of its price | 1.41 times (1.56 before) | 0.91 times | 1.16 times (1.28 before) |
| Every other style at 60% | 2.13 times (2.78 before) | 0.79 times | 1.46 times (1.89 before) |
| Every other style at 115% | 0.65 times (0.73 before) | 1.09 times | 0.87 times (0.86 before) |

**What this does to markdowns:** each one is worth less than it was, because part of what it sells would have sold at full price. That is the direction the one study that could be read found in another trade (R6-111). It makes the open fault "never marking down wins" larger, not smaller. That fault is about which shoes get marked down, and is not mended by letting markdowns keep sales they did not make.

## The numbers, and where each comes from

Classes are those of `docs/realism-rebuild/evidence/README.md`.

| What | Range | Class | Why this range |
| --- | --- | --- | --- |
| A shop's elasticity (`ELASTICITY`) | 1.0 to 3.5, most often 2.0, drawn by ratio. Half the shops are below 1.93 | measured-adjacent | For clothing and footwear as a whole category it is about 0.7 (R6-068, read second-hand). Published estimates for clothing items average 1.9 with a spread of 1.1 (R6-069, a student's review, extract only). An item in one shop has closer substitutes than a whole category, so no shop is at the category's figure: below 1 a shop takes in more money at every higher price, which no shop with a competitor does. **No causal figure for an independent shoe shop was found** |
| How much faster the wish falls above the usual price | the power is times `r` | our assumption | No study gives the shape far above the usual price. What it has to do is certain: at some price nobody buys. Loss aversion in reference-price studies points the same way, and this rule has none at the usual price itself |
| How many times as strongly a bargain hunter reacts (`HUNTER_TIMES`) | 1.2 to 2.2 | our assumption | At one chain about 18 customers in 100 were bargain hunters (R6-075). In a model fitted to one coat seller about 20% of the sales, not of the shoppers, went to buyers who wait for the price (R6-023). The studies give the share and not how much more they react |
| Of the buyers a cheaper shoe wins, the share who would have bought nothing (`NEW_BUYERS`) | 0.45 to 0.75, any share as likely | our assumption, from two measured-adjacent studies | In four sets of shop scanner records about a third of what a promoted brand gained was taken from other brands, a third from other weeks and a third was new to the category (R6-111, abstract only; that the other brands are in the same shop is our reading of "store-level"). A study of a US drugstore chain is reported to put switching inside the shop at about 45% of the gain (R6-112: **the paper could not be opened, so this is a lead and not evidence**). For a style that is a fifth of what its size has to offer, this range takes 20 to 48% of the gain from the shoes beside it. **Neither study is of shoes, and none of shoes was found** |
| The most a wish can grow (`MOST_TIMES`) | 12 times | our assumption | It only cuts off prices that no shop sets. There is no least: a floor under the wish is money for asking enough |

### What changed on Dec 31, 2026, and why

The first rule fell by one power all the way and stopped at a twelfth. Set beside the other rebuild's rule, three faults showed:

- **A shop asking twenty times the price took in 1.7 to 2.5 times the money,** because the wish could not fall below a twelfth.
- **In 9 shops of 100 the elasticity was below 1,** so every higher price took in more.
- **In 59 shops of 100 a higher price earned more gross profit** at the gross margin the shops of this world have (56.7% at the median, itself above the 47.5 to 51% measured).

With the rule as it is now, counted over 2,000 drawn shops and on the first wish only:

| Prices times | Shops where it earns more gross profit, at a 50% margin | At a 56.7% margin |
| --- | --- | --- |
| 1.05 | 44 in 100 | 28 in 100 |
| 1.10 | 34 in 100 | 22 in 100 |
| 1.25 | 16 in 100 | 9 in 100 |
| 1.5 | 2 in 100 | fewer than 1 in 100 |
| 2 and above | none | none |

And a cheaper shop, which the paper did not print before (the audit asked for it):

| Prices times | Shops where it earns more gross profit, at a 50% margin | At a 56.7% margin | At 56.7%, before shoes took sales from each other |
| --- | --- | --- | --- |
| 0.95 | 2 in 100 | 6 in 100 | 60 in 100 |
| 0.9 | 1 in 100 | 6 in 100 | 57 in 100 |
| 0.8 | none | 4 in 100 | 49 in 100 |
| 0.7 | none | 1 in 100 | 36 in 100 |

**The rule that one shoe takes from another changed this more than anything else it touches, so read it with care.** Before it, every second shop was drawn too dear and would have earned more with every price a tenth lower. Now hardly any is. That follows from two things and no third: the elasticity a shop draws is that of one item (the studies it rests on are of items), and part of what one cheaper item wins comes from the items beside it. Cut everything, and those parts cancel. The same is seen in the studies: about 0.7 for clothing and footwear as a whole against 1.9 for single items (R6-068, R6-069). **What it leaves out is that a sale brings people in.** Here it brings nobody (see below), so a shop-wide cut can only work on the visitors the shop has anyway. A real shop that advertises a sale gets visitors it would not have had, and this table is too hard on it by that much. How much that is for an independent shop is not known.

**This is a count on the rule, not a run of the world.** It leaves out the second choice, the shopper who does not come back, and the stock left over. That a small rise pays in some shops and not in others is meant: whether it pays is a question the shop's own records have to answer. Whether a third of the shops being priced too low is true of real shops is not known.

## What it does

Not measured yet. The paired runs are in `docs/realism-rebuild/` once they are made: the same shops with and without markdowns, and at 0.8, 1 and 1.25 times their prices, on the scorecard that values what is left on the shelf at the end.

**What a right answer looks like, from the evidence:** "never discount" should lose on seasonal goods, and no markdown policy should win by a lot. In a field test a fashion chain's better-planned clearance prices earned about 6% more clearance revenue (R6-073, measured). A model fitted to another chain's season says smaller, earlier cuts would have earned about 4% more (R6-077, modelled, abstract only). One coat seller sold 43% of its coats at full price, and its first cut averaged 38% (R6-021, R6-022).

## What it does not do

- **A sale brings nobody in.** How many people walk in does not depend on prices or offers (register issue RB-086). One study found that price changes how many enter and buy, and not only what they pick (R2-071, abstract only). `Morning.more_visits` could carry it.
- **Nobody learns a new usual price.** A shop that is always 20% off is always a bargain. Real shoppers stop believing sale signs as more items carry them (R6-071).
- **Nobody buys early and stays away later.** A markdown here takes sales from the shoes beside it and none from the weeks after it. In shop scanner records that was a third of the gain (R6-111).
- **A broken size run is marked down like a full one.** In life a cut on a broken run gives less (R6-078, abstract only), and here only the sizes that are left can sell.
- **No competitor.** The price down the street and online is nothing to anybody (RB-123).
- **Haggling.** The price paid is the tag. In one European study small shops gave a discount to 46 of 100 who asked (R7-110).

## What would settle the open numbers

One shop's sales by item for a year, with its price-change log: the lift at 20, 30 and 50% off gives that shop's elasticity. Five shops would give a range.
