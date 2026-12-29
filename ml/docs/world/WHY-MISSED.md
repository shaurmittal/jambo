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
- **Money is not the reason,** and neither are wrong records.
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
