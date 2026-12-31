# Shoppers who mind the price on the tag

Without this a shop's shoppers either react to a published discount or do not, by the shop's own draw. In five shops of eight the ordinary shopper never does. And the tag itself is nothing to anybody: a shop that tripled every price is asked for exactly as much (reality audit, Agent 3, finding 8 and demonstration D1). So "never mark anything down" raised the gross margin in 12 shops of 12.

**The settings are `price_matters` and `price_times`, both off by default.** The code is `world/price_sense.py`. The runtime's part is `WorldDemand.sees_prices` in `assembly.py` and two lines of `core/store_run.py`.

## How it works

- **Every shop's shoppers set the price they would pay beside the price they are used to.** The usual price of a shoe is the brand's list price of the day. What they would pay is what the till says this morning: after a markdown, an offer, or a tag the owner changed.
- **One rule for cheaper and dearer.** A shoe at `r` times its usual price is wanted `r` to the power of minus the shop's elasticity times as much. At an elasticity of 2, a shoe at 80% is wanted 1.56 times as much, and one at 120% 0.69 times.
- **A shoe at its usual price is wanted exactly as much as without the setting.** So a shop that changes no price keeps every shopper, and a run with it on and no offers is the same run. A test holds that.
- **Bargain hunters react more strongly** (`shopper_types`: those who come for the price).
- **It takes the place of two older draws** that decided whether a discount moves anybody (`shopper.py` and `product.py`). Those stay as they are when it is off.

It has to be one rule for both sides. A world where a markdown sells more and a higher tag costs nothing tells every owner to raise all prices and then mark them down.

## The numbers, and where each comes from

Classes are those of `docs/realism-rebuild/evidence/README.md`.

| What | Range | Class | Why this range |
| --- | --- | --- | --- |
| A shop's elasticity (`ELASTICITY`) | 0.7 to 3.5, most often 1.8, drawn by ratio | measured-adjacent | For clothing and footwear as a whole category it is about 0.7 (R6-068, read second-hand). Published estimates for clothing items average 1.9 with a spread of 1.1 (R6-069, a student's review, extract only). An item in one shop has closer substitutes than a whole category, so a shop is rarely below the category. **No causal figure for an independent shoe shop was found** |
| How many times as strongly a bargain hunter reacts (`HUNTER_TIMES`) | 1.2 to 2.2 | our assumption | About 18 to 20 shoppers in 100 are led by price and wait for it (R6-023, R6-075). The studies give the share and not how much more they react |
| The most a wish can grow or shrink (`MOST_TIMES`) | 12 times | our assumption | It only cuts off prices that no shop sets |

## What it does

Not measured yet. The paired runs are in `docs/realism-rebuild/` once they are made: the same shops with and without markdowns, and at 0.8, 1 and 1.25 times their prices, on the scorecard that values what is left on the shelf at the end.

**What a right answer looks like, from the evidence:** "never discount" should lose on seasonal goods, and no markdown policy should win by a lot. A chain that timed its markdowns better gained 4 to 6% (R6-073, R6-077). One coat seller sold 43% of its coats at full price, and its first cut averaged 38% (R6-021, R6-022).

## What it does not do

- **A sale brings nobody in.** How many people walk in does not depend on prices or offers (register issue RB-086). One study found that price changes how many enter and buy, and not only what they pick (R2-071, abstract only). `Morning.more_visits` could carry it.
- **Nobody learns a new usual price.** A shop that is always 20% off is always a bargain. Real shoppers stop believing sale signs as more items carry them (R6-071).
- **Nobody buys early and stays away later.** A markdown here makes new sales and takes none from the weeks after it.
- **A broken size run is marked down like a full one.** In life a cut on a broken run gives less (R6-078, abstract only), and here only the sizes that are left can sell.
- **No competitor.** The price down the street and online is nothing to anybody (RB-123).
- **Haggling.** The price paid is the tag. In one European study small shops gave a discount to 46 of 100 who asked (R7-110).

## What would settle the open numbers

One shop's sales by item for a year, with its price-change log: the lift at 20, 30 and 50% off gives that shop's elasticity. Five shops would give a range.
