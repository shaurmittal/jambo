# Why shoppers here do not get what they wanted

A count on the wired code, not a setting. It answers the integrator's question of 29 December: of the wishes that are missed, how many could a better buying rule have
saved?

**48 stores** (0 to 11 of each of the seeds 42, 7, 11 and 23), 365 days from 5 January 2026, at `2f93430`, with every wired setting on but `one_back`. 542,000 wishes.
Counted by what people *wanted*, as `truth.py` and row 6 do, and each store counts the same. Computed once, by the session that wrote this, with a script outside the
repository. **These are our made-up stores.** The numbers follow from our assumptions and say nothing about a real one.

**The average store misses 27.2% of the first wishes.** What was wrong with the shoe:

| | Points | Of all misses |
| --- | ---: | ---: |
| (a) The owner had dropped it, or its season was over | 2.8 | 10% |
| (b) It was carried, and gone in every size | 4.1 | 15% |
| (c) **It was there, and that one size was not** | **20.4** | **75%** |

**And why there was none,** for (b) and (c) together, 24.5 points:

| | Points | Of all misses |
| --- | ---: | ---: |
| **A seasonal shoe that this owner buys once and does not refill** | **11.1** | **41%** |
| **A box is ordered, and not late yet** | **6.5** | **24%** |
| **A box is ordered, and late** | **4.6** | **17%** |
| Nothing is on order | 1.5 | 6% |
| The record says that there is one, so nobody orders | 0.8 | 3% |
| The owner wanted to order and had no money | 0.1 | 0% |

## What this says

- **Shoes that nobody can want any more are not the reason.** I had expected them to be. Without (a) the average store misses 25.2%, 12 of the 48 stores and not 18
  miss over 30%, and the one that misses over half still does. In two stores (a) is large, 20 and 14 points.
- **A shoe that the owner dropped is wanted for ever** (`range_drops`): most of (a). A shoe that the supplier stopped is not, because [`supplier_stock`](SUPPLIER-STOCK.md) lets people
  forget it. The founders should see the two side by side when they say what row 6 counts.
- **The 18 stores that miss over 30%** miss more of everything. The season's shoe makes the largest difference: 16.5 points there and 7.9 in the others.
- **Two things make up four fifths of the misses.** The season's shoe was bought once and one size of it ran out, or the order went out too late for the supplier's wait.
  The first is about how many of each size to buy, the second about when to order. **Both are what Jambo is for.**
- **The first follows from Ishnoor's answer** that seasonal shoes are "mostly bought once before the season". `core_styles` does that. So the largest part of what row
  6 counts is something that Ishnoor told us real owners do. How much they miss by it nobody has told us.
- **Money was not the reason then,** and neither were wrong records. Since `owner_pay` money is one: see the end.
- **It is not a reason to change a number.** Which misses row 6 should count, and how many are realistic, is for the founders.

## And at the same time half of a season's buy is left

A second count, of the buys for a season: 32 stores (0 to 7 of each seed), 480 days, the same settings. Every first buy of a new seasonal size whose season ended within the
run, if the owner could tell by then what that size sells. Computed once.

| Units | 31 stores | Store 7 of seed 23 |
| --- | ---: | ---: |
| Buys | 4,809 | 1,088 |
| What the owner thought the season would take | 26,200 | 16,800 |
| What they meant to buy of it (most buy less than all of it) | 19,000 | 15,700 |
| The same in whole packs, and at least what the supplier sells at once | 25,400 | 18,900 |
| Bought, with what the owner believes of the style | 27,900 | 19,500 |
| **Sold in the season** | **17,800** | **6,900** |

- **In the middle store 54% of what was bought is sold when the season ends.** The stores run from 24% to all of it, and a few sell more, because they refill.
- **A third of the sizes sell nothing in their season, and half of them run out at some time in it** (the average of the stores). So the misses do not come from buying too little,
  but from the wrong sizes of the wrong shoes.
- **Packs add a third.** A supplier here sells 2.6 of one size at a time on average, and small stores need one.
- **One store stands apart, so it has a column of its own.** It renews 71% of its range on one day in November, and bought for that by what it sold in its busy autumn. Then came
  its quiet winter, which this owner does not see coming, and in March half of its shoppers went elsewhere for two months. That is `collections`, the calendar and `lasting_loss`
  on top of each other, each as written. It is not a fault.
- **In the other 31 the season takes two thirds of what the owner thought,** and part of the rest is what ran out: a size was there on 85% of the days.
- **The integrator's Mac counted it a second time,** with a program of its own, and the six rows hold. It adds three things. Units bought are units *ordered*, and in the middle store 13% of
  them never came. Of the sizes that were out on some day (53.5%) a good third had not arrived when the season began. And in all the owners' guess is about right, 25,944 wanted against 26,434
  thought, but it goes to the wrong shoes: seven in ten new shoes are below the average, because a few hits lift it.
- **The belief in a new shoe was told against the wrong shoe.** That was a fault, and [`fair_beliefs`](FAIR-BELIEFS.md) mends it. It is a small part of this.
- **For the founders:** of ten pairs bought for a season, how many are left when it ends?

## How it was counted

- **There in the morning:** the true stock at the last closing, and the boxes of that morning. A shoe that sold its last pair at noon is there.
- **Its season was over:** it was gone in every size, and wanted less than half as much as in its season.
- **On order:** ordered before that day, and the supplier's last word on it was still to come. **Late:** the promised day had passed.
- **The record says there is one:** at the last closing, with the size gone and nothing on order.
- **No money:** the owner had put off an order for that size in the last 14 days.
- **Seasonal:** what the owner takes for seasonal, right or wrong. The few that such an owner refills are "on order" while a box is coming.
- The reasons are asked in this order, and the first that fits counts.

## Since owners take money out, it is money too (29 December, 23:39 IST)

32 stores (the first 16 of the seeds 7 and 23), 480 days, `b37b5b4`, everything on without `new_openings`, missed first wishes counted as row 6 of the gate does. Computed once.

| | Missed, average store | Over half | Order evenings short of money | Closed | Units sold |
| --- | ---: | ---: | ---: | ---: | ---: |
| Everything on | 41.2% | 9 | 32% | 4 | 530,248 |
| With the first day's bank of a shop without `owner_pay` | 38.9% | 7 | 21% | 3 | 534,806 |
| Without `owner_pay` | **34.7%** | 4 | **1%** | 0 | 557,913 |

**Of 100 first wishes, everything on:** in the 10 shops that are short of money on half of their order evenings 40.5 are missed because the size ran out, 4.9 because it never came and 6.1 because the shoe never came. In the 22 others it is 33.5, 1.8 and 1.2.

**By kind of owner. This split does not hold on more stores.** The checks lane has it on 128 stores of all four seeds: as it comes 43.4%, steady 42.2%, into stock 46.3%. So the kind of owner is **not** why wishes are missed. What it does change is who runs out of money (50% of the order evenings against 27%) and who closes (10 of 29 against 14 of 99). In these 32:

| Kind | Stores | Missed | Without `owner_pay` |
| --- | ---: | ---: | ---: |
| Steady pay | 19 | 36.6% | 34.6% |
| Into stock | 3 | 55.2% | 42.0% |
| **As it comes** | 10 | **45.7%** | **32.6%** |

**What would help the 10 who take it as it comes,** each run once:

| | Missed | Order evenings short | Closed | Units sold | Taken home, dollars |
| --- | ---: | ---: | ---: | ---: | ---: |
| As they are | 45.7% | 57% | 4 | 99,576 | 1,849,826 |
| They leave in the shop what orders wait for, and take a third of the pay | 46.1% | 56% | 4 | 99,549 | 1,826,347 |
| **They look at the bills to come before they take anything,** as a steady owner does | **38.7%** | 34% | **1** | 117,227 | 1,332,626 |

- **It is too late once the shelves are empty.** What waits for money costs little next to what has gone home already.
- **Owners with a steady pay who cut it for stock change nothing either:** 41.2% in all, and 41.1% when 80 of 100 do. So no such rule was built.
- **It is no reason to change a number.** Ishnoor told us that such owners exist. How many of 100 they are (20 here) is our assumption.
- **What stands:** without `owner_pay` the average store misses 6.5 points less, and 2.3 of them are the bank of the first day. **What does not:** any reason I gave for the other 4. The checks lane now runs the 128 without `owner_pay`.

## With the kinds of brands (30 December, 06:29 IST)

32 stores (0 to 7 of each seed), 480 days, `fbf8b90` with everything on, `steady_start` and `supplier_kinds`, before `hits_again`. Counted once, with a script outside the repository.
Points of all first wishes in the average store. The 23 shops with money were short of it on less than half of their ordering evenings.

| The shoe was gone in that size, and | 23 shops with money | All 32 |
| --- | ---: | ---: |
| **It is the season of a seasonal shoe, bought once** | **8.6** | **10.0** |
| A box is on its way and not late | 5.2 | 4.8 |
| A box is late | 0.9 | 1.0 |
| The brand does not make it any more | 3.3 | 2.9 |
| The owner has dropped it | 2.5 | 3.1 |
| It is a seasonal shoe out of its season | 2.9 | 2.9 |
| It sells all year, and the owner takes it for seasonal | 2.3 | 2.9 |
| It is a core shoe with nothing on order | 2.7 | 7.1 |
| It was there in the morning, or something else | 1.8 | 1.5 |
| **Missed in all** | **30.2** | **36.2** |

- **Late boxes are no reason any more.** They were 4.6 points in the first count above.
- **A core shoe with nothing on order is no fault.** In shops with money it is 0.8 for the days until the next ordering evening, 0.5 for a size overlooked on one, 0.4 for a wrong record and 0.4 for a brand
  that has none until later. In the 9 broke shops it is money and the efforts to save the shop.
- **8 to 9 points are wishes for a shoe that the shop does not carry now.** Whether row 6 should count them is for the founders.
- **Nobody forgets a shoe that the owner dropped,** and that stays so. If people did, two buying rules would no longer meet the same customers. A shoe that the brand stopped is forgotten, because the brand stops it under
  every rule alike.

## Which shops miss more than half (30 December, 13:20 IST)

The sixth set of 128 shops (`a37bec4`), computed once. **Of the 17 shops that miss more than half, 16 have no money for an order on most evenings,** and 13 of them close.

| Evenings with an order that the money does not reach | Shops | Missed, average | Over half | Close |
| --- | ---: | ---: | ---: | ---: |
| Up to 10 of 100 | 73 | 27.4% | 1 | 0 |
| 10 to 50 of 100 | 23 | 26.0% | 0 | 4 |
| More than 50 of 100 | 32 | 55.0% | 16 | 22 |

So "34 of 100 missed" is two kinds of shops: about 27 of 100 where there is money, and 55 where there is none.

**The one shop with money that misses more than half is `23/13`** (53%). It is a large clothes shop with 288 styles that keeps one piece of a size. I looked for a fault and found none:

- 36 of 100 misses are seasonal styles, bought once and gone. 28 are on order.
- 14 are core styles that the owner dropped. This owner drops one for each that comes in, which is the far end of what we draw. They drop the weaker ones: 6 pieces sold in the 13 weeks before, in the middle.
- It is the end of a line and no jump. Of the 73 shops with money, those with about one pair of a size miss 33 of 100, and those with three or more 22.
