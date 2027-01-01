# What a shoe costs in other shops

**Without this no shop is ever too dear.** `tag_price` compares every tag with a "usual price", and that was the shop's own middle markup times what the shoe cost. So a shop that asks 3.2 times the cost was as normal to its shoppers as one that asks 1.7 times, and half of the shoes of every shop counted as cheap. Two reviewers found it on the same day (issue #1, 1 January 2027).

**The setting is `price_elsewhere`, off by default.** It needs `tag_price`. The code is in `world/goods.py` and `world/choice.py`, and the runtime's part is `trial/price-elsewhere-runtime.diff`. Nobody has given us a number for any of this: **every range below is our assumption**.

## How it works

1. **Each shoe has a price elsewhere,** drawn on the first day and hidden. It lies between what the trade asks for goods of that cost and what this shop asks.
2. **Part of what makes a shop dear has a reason** that shoppers accept: service, the place, better shoes. For that part others ask as much. The rest is only dear. The same goes for a shoe that stands out in its own shop, and for what is cheap.
3. **Above the price elsewhere every buyer lost has gone to another shop,** and every buyer won back is new. Below it only a part of the buyers won is new (`NEW_BUYERS`, as before), and the others are taken from the shoes beside it.
4. **A shop as it was drawn keeps the shoppers it was drawn with.** Being dear does not empty it on the first day. It says what happens when a price changes.
5. **When a brand raises its price, it does so everywhere,** so nobody finds the shoe dear for that.

| What | Range | Why |
| --- | --- | --- |
| What the trade asks for goods that cost 1 (`TRADE_MARKUP`) | 2.26 | The middle of what the shops here ask (1.6 to 3.2) |
| How much of a difference has a reason (`HAS_A_REASON`), one draw for the shop and one for its shoes | 0.4 to 0.9 | A brand names the price of most shoes, so most of it |
| How far one shoe is off for no reason (`ELSEWHERE_APART`) | up to 8% either way | Two shops seldom ask the very same |

## By the rule alone

48 shops (seeds 42, 7, 11 and 23, twelve each), the first morning, every wish served, computed once. The change is in gross margin, in points of sales. **A count like this does not predict a run,** as the rebuild lane has shown.

| Plan | Middle shop, without | Shops of 48 that gain | Middle shop, with | Shops of 48 that gain |
| --- | ---: | ---: | ---: | ---: |
| Every tag times 0.8 | -7.8 | 4 | -6.4 | 11 |
| times 0.9 | -3.0 | 6 | -1.7 | 17 |
| times 0.95 | -1.3 | 7 | -0.4 | 19 |
| times 1.05 | -1.8 | 2 | -0.7 | 18 |
| times 1.1 | -4.0 | 1 | -2.3 | 14 |
| times 1.25 | -11.9 | 0 | -10.7 | 4 |
| times 2 | -40.9 | 0 | -46.4 | 0 |
| Every tag at the shop's own middle markup | -0.4 | 19 | +0.4 | 31 |
| Every tag at what the shoe costs elsewhere, which no owner knows | | | +4.1 | 48 |

- **Which way pays now goes by the shop.** A tenth off gains in 12 of the 19 shops that ask over 2.5 times the cost, and in none of the 14 that ask less than twice. A tenth on gains in 9 of those 14, and in none of the 19.
- **Before, hardly any shop could gain by any price.** Its own tags were the best it could ask.
- **What got worse:** one markup for the whole shop gains in 31 of 48 shops and gained in 19. The middle gain is small.
- **Knowing the prices elsewhere is worth a lot, 4 points.** That is what a look at other shops' prices would bring here. It hangs on the assumed ranges, so it is no finding about real shops.

## In whole shops

12 shops on each of the seeds 42 and 7, 365 days, on `d9771cc` with the 16 joined settings, each against its own control, computed once. What a shop earns is in points of its sales, with what is left valued at 26 weeks: the middle shop, then how many of the 12 earn more.

| Plan | Seed 42 | Seed 7 |
| --- | --- | --- |
| Every tag times 0.8 | -6.4, 0 | not run |
| times 0.9 | -1.8, 4 | -2.8, 3 |
| times 0.95 | -0.3, 4 | -1.0, 3 |
| times 1.05 | -0.8, 5 | +1.0, 9 |
| times 1.1 | -2.2, 3 | -0.5, 4 |
| times 1.25 | -9.2, 0 | not run |
| Every tag at the shop's own middle markup | +0.3, 7 | 0.0, 6 |
| The same without this setting | +0.9, 8 | -0.6, 4 |
| Half way to what each shoe costs elsewhere, which no owner knows | +1.5, 10 | +1.0, 9 |

**Who gains goes by how dear the shop is.** The same 24 shops, by what they ask for goods that cost 1:

| The shop asks | Shops | Earn more at 0.95 | Earn more at 1.05 |
| --- | ---: | ---: | ---: |
| under 2.2 | 11 | 0 | 10 |
| 2.2 to 2.5 | 3 | 1 | 2 |
| over 2.5 | 10 | 6 | 2 |

- **No plan wins nearly everywhere** but the one that needs to know the hidden prices.
- **The setting by itself changes little:** 0.5% and 1.2% more pairs sold. One shop fewer closes on seed 42, and as many on seed 7.
- **No finding here comes from one seed alone,** but two seeds are few.

## With everything that is joined (`REBUILT`)

The same 24 shops on `bec76cc`, a year, computed once. Earned at 26 weeks in points of sales, middle shop, then shops of 12 that earn more.

| | Seed 42 | Seed 7 |
| --- | --- | --- |
| The setting on, beside off | **+3.0, 11** | **+1.2, 10** |
| Pairs sold | +0.2% | +0.2% |
| First wishes missed, of 100 | 23.5 to 22.7 | 35.6 to 36.0 |
| Shops closed | 1 and 1 | 1 and 2 |
| With it on, tags times 0.95 | 0.0, 6 | -0.9, 4 |
| With it on, tags times 1.05 | -1.1, 3 | -0.3, 6 |

- **The world is a little kinder with it: shops sell as many pairs, and dearer ones.** Without the setting a shoe that is dear beside the rest of its shop was asked for less, whatever made it dear. Now most of that has a reason. In shop 7/1 the middle wish on the first day goes to a shoe of 158 and no longer 148, where the shelf holds shoes of 162 on average.
- **It is no gain of any plan,** since nobody in the shop did anything. But a run with it and a run without must never be compared as if an owner had done better.
- **Neither 5% up nor 5% down wins nearly everywhere.**

**Never marking down, on the same 24 shops** (no markdowns and no offers, each against its own control; in brackets where the middle lands in 90 of 100 draws of shops):

| | Middle shop | Gain / lose over 1 point |
| --- | ---: | ---: |
| Without the setting | +1.2 (-0.1 to +2.3) | 12 / 4 |
| With it | +1.2 (+0.6 to +1.6) | 16 / 0 |

- **This got worse, or at least no better.** The middle gain is the same, and no shop loses by it any more. The four that lost before are small, and a small shop moves by a few points for no reason, so it may be luck. Either way the setting does not mend the fault that markdowns seldom pay.

## What it does not do

- **No other shop is near.** This is one price for the whole trade, the same all year. Shops that open, close and hold sales near by are `neighbours` (THE-STREET.md), and their factor belongs in `Goods.usual`.
- **The owner knows nothing of it** and never looks at other shops' prices.
- **Nobody leaves a dear shop for good.** Shoppers mind a price, and do not remember a shop as dear.
