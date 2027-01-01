# Why never marking down still wins

**A finding. No rule and no number was changed for it.** The checks lane asked on 1 January 2027: does the owner cut too many pairs too soon (NF-84), or do old shoes keep too much worth?

**Neither, as far as 24 shops can say. A cut brings the shop almost no new money, because most of what the cut shoes win is taken from other sales of the same shop.** About half of the lead goes away when nobody waits for the next sale.

24 shops (seeds 42 and 7, twelve each), 365 days, `REBUILT` on `b4f6f64`, each shop against its own control, computed once. Earned is in points of sales. In brackets: where the middle shop lands in 90 of 100 draws of shops.

## 1. Shoe by shoe

Two runs of the same shop, one with the owner's cuts on single shoes and one without. The sales of the whole shop are in both. The owner cuts 1,448 shoes that have pairs left, 35,718 pairs on the evening of the first cut.

| Of these pairs | With the cut | Without |
| --- | ---: | ---: |
| Sold by the end of the year, of 100 | 43 | 29 |
| Paid, as a part of the tag | 0.72 | 0.99 |
| Money in, for each dollar the pairs had cost | 0.68 | 0.63 |
| Left at the end, for each dollar | 0.61 | 0.74 |
| Cut in the first half of the year: sold within 13 weeks, of 100 | 29 | 16 |
| and within 26 weeks | 40 | 23 |

- **The owner is right that it is too much.** 71 of 100 pairs would still be there at the end of the year. On an older version NF-84 found that two thirds would have sold at the full price. That does not hold here.
- **For the cut shoes alone a cut is about even.** It brings 5 cents more for a dollar of goods and leaves 13 cents fewer. So it is right when a pair that is left over is worth less than about 38 cents on the dollar.
- **A cut does not clear.** Six of ten pairs are still there.

## 2. What the other shoes lose

| All 24 shops together, with cuts less without | Pairs sold |
| --- | ---: |
| The shoes that were cut | +5,683 |
| The other shoes | -3,448 |

- **Of ten more pairs that the cut shoes sell, six are missing at the others.** In the mean shop the cut shoes bring 0.2 points of sales more money and the others 1.8 points less.
- **About four of the six are the rule `NEW_BUYERS`** in `goods.py`: 45 to 75 of 100 buyers won are new, by shop, and the rest come from the shoes beside.
- **Much of the other two are people who wait** (`patient_shoppers`): the more was marked down lately, the more of them hold back at the full price. In the two large shops where that is strongest (42/10 and 7/1) the cuts lower the number of requests in all.
- **It is not that people ask for a cut shoe in a size that is gone.** I thought so. 91 of 100 requests for a shoe on offer are met.

## 3. The owner's rule, one part at a time

| Changed | Middle shop, 26 weeks | Gain / lose over 1 point |
| --- | ---: | ---: |
| No cuts on single shoes | +0.6 (0.0 to +1.3) | 10 / 2 |
| Cuts only what is twice as much too many | 0.0 (0.0 to +0.3) | 2 / 0 |
| Cuts only once the season is over | +0.2 (0.0 to +0.5) | 6 / 2 |
| Never cuts a second time | +0.2 (0.0 to +0.4) | 5 / 3 |
| Begins six weeks earlier | -0.6 (-1.1 to -0.1) | 0 / 9 |

- **Every step toward fewer cuts is a little better, and none toward more.** So no part of the rule is the fault.
- **Twice as much too many changes nothing,** since what these owners cut is far too many already.

## 4. What an old pair is worth, and who waits

| The same two runs, where | No cuts against cuts, 26 weeks | Gain / lose over 1 point | With what is left at a bulk buyer's price |
| --- | ---: | ---: | ---: |
| the world is as it is | +0.6 (0.0 to +1.3) | 10 / 2 | +0.3 |
| last year's shoe is wanted 5 to 20% as much | +0.6 (0.0 to +0.9) | 7 / 3 | +0.5 |
| nobody waits for a sale | +0.2 (0.0 to +0.8) | 8 / 3 | +0.2 |

- **Old shoes that keep too much worth are not the reason.** With last year's shoes nearly worthless, and with what is left at what a bulk buyer pays, no cuts still win.
- **People who wait are about half of it.** Without them the two ways are close to even, and the owner of this world is no fool.

## What a real shop may have that this one has not

1. **Place.** When this was measured old boots took no room from new sandals. **Since the evening of 1 January a wall has an end ([WALL-ROOM.md](WALL-ROOM.md)), and never marking down still gains:** +0.6 (+0.2 to +1.4) on 24 fresh shops, 10 gain and 1 loses. An owner who chooses well hides the slow shoes in the back for nothing.
2. **A use for the money.** A shop with money to spare earns nothing with it here, and one without pays no price for that.
3. **More people for a real clearance.** `sale_draws` has some of it.

Place was added at a founder's word and not for what it did. The other two were not, for that would be a number chosen so that markdowns win. Question 37 in [NOTES-FOR-SHAURYA.md](NOTES-FOR-SHAURYA.md) asks shop owners which it is.

**Shaurya answered on 2 January 2027:** an owner marks down a shoe that does not sell, or to clear space, and in both cases because "lower price will attract customers". Money and looks were offered and not named. So what matters is how many of those who buy a cut shoe are new, and how many would have bought another shoe here. Our range for that is an assumption (`NEW_BUYERS`), and the World lane looks for evidence.

**Until then:** a model that learns here will find that cutting hardly pays. Nobody may take that as advice for a real shop.

## What this does not show

- Two seeds and one year. Small shops move by a few points for no reason.
- A cut changes what the owner buys later (1 of 100 pairs fewer). That is in the numbers of parts 2 to 4, and in part 1 only the pairs that were there are counted.
- 126 more shoes had no pair left on the evening of the first cut and are left out of part 1.
