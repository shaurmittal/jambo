# Why shops shrink and close in their second year

1 January 2027. Ishnoor asked for four tests after 28 of 60 made-up shops closed within two years (the independent checker's run on `6c7b99e0`) and the others sold less each half-year. This page has the answers. Nothing was tuned and no rule was changed for it.

> **Correction, 1 January, late evening.** The row "owners take no money out" was run with `owner_pay=false`, and that switch also works out the money of the first day by an older rule. Shaurya's lane found this and ran the same 16 shops again with the two kept apart (`shaurya/realism-rebuild`, `633f056`): **7 close as it is, 3 when only the pay is stopped, 5 when only the first day's money is changed, 2 with both.** So the sentence below holds, and the number for the pay alone is 3 and not 2. The four shops that it keeps open still lose money, and their owners took 9,000 to 58,000 dollars a year, which is no lavish pay. They earn too little.

**In short**

- **The shops that stay open shrink because their seasonal shoes grow old.** Without that, year 2 is as good as year 1. It is not a lack of cash, not orders that follow lost sales, not wrong records, and nothing leaks.
- **Shops close because the money runs out.** They earn less than their bills, and in most of them the owner also takes out what would have carried them through the second year.
- **These are two faults and not one spiral.** The switch that mends one hardly moves the other.
- **Do not make training data on two-year runs yet.** A forecast would learn the slide as if it were real.

## What was run

16 shops (the first four of seeds 42, 7, 101 and 606), `REBUILT`, 728 days from 5 January 2026, on `b55f44eb`, **computed once**. Three shops are new openings, and the others exist already. 9 shops stay open in every version, and "survivors" are these 9. Percentages are the middle shop of the nine, year 2 against year 1, so the seasons fall out. The books are of the same shops on `d0ce9c0c`, where `pays_first` is on. There 5 close and 11 stay.

16 shops are few. A difference of a point or two, or of one or two closings, says nothing here.

## Test 1: what changes in the survivors

| | Year 2 against year 1 |
| --- | ---: |
| Visitors | -10% |
| Visitors who ask for a shoe | **-16%** |
| Sales | -12% |
| Pairs ordered | -15% |
| Pairs in the shop | **+34%** |
| Pairs of a size that sold none in 90 days | +50% |

First wishes that were there, by half-year: 74, 75, 78 and 79 of 100. So the shelves are not empty. **Fewer people want something from what is there.**

## Test 2: one thing changed at a time

| | Closed, of 16 | Survivors' sales | Against "as it is", in points | Better / worse by over a point |
| --- | ---: | ---: | ---: | ---: |
| As it is | 7 | -12% | | |
| A: cash never runs out | **0** | -12% | 0.0 | 0 / 0 |
| B: nothing stolen or broken, no mistakes in the records | 6 | -13% | -0.5 | 0 / 3 |
| C: the buyer sees what people first asked for, not what sold | 4 | -11% | -0.5 | 1 / 2 |
| Added: owners take no money out (**and the first day's money changed, see the correction above**) | **2** | -11% | 0.0 | 0 / 0 |
| Added: shoes do not age at all | 5 | **-1%** | **+8.3** | **9 / 0** |

The change in points is the middle of the nine differences, so it need not be the difference of the two middles.

**Which ageing?** Three rules take appeal away. The survivors again, with parts of them off:

| Off | Points | Better / worse |
| --- | ---: | ---: |
| Seasonal shoes wear off by the day (`Goods._age`) | +1.3 | 5 / 2 |
| Last year's shoe is wanted less when its season returns (`carry_over`) | +2.0 | 5 / 2 |
| A new version replaces an old model (`next_versions`) | +1.3 | 6 / 0 |
| `_age` and `next_versions` | +3.3 | 7 / 1 |
| **`_age` and `carry_over`** | **+8.0** | **9 / 0** |
| All three | +8.3 | 9 / 0 |

The first two stand in for each other, because a shoe has the larger of the two losses. **So switching one off alone hides the cause.** I first put it all on `_age`, and that was wrong.

## Test 3: where every dollar and every pair went

Thousands of dollars, by half-year. The shops differ much in size: one survivor (seed 101, the third shop) holds over three quarters of the survivors' cash at the end.

| | 11 shops that stay open | | | | 5 shops that close | | | |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| | 1 | 2 | 3 | 4 | 1 | 2 | 3 | 4 |
| Taken at the till | 6,188 | 8,832 | 5,437 | 7,699 | 453 | 532 | 170 | 30 |
| Refunds | 45 | 47 | 24 | 40 | 29 | 16 | 7 | 3 |
| From goods sold off, and loans | 1 | 40 | 35 | 44 | 1 | 4 | 4 | 0 |
| Paid to brands | 2,593 | 3,890 | 3,012 | 3,926 | 227 | 223 | 37 | 5 |
| Rent | 535 | 550 | 562 | 567 | 100 | 101 | 7 | 3 |
| Staff | 898 | 907 | 867 | 893 | 156 | 148 | 87 | 8 |
| Bank and other bills | 823 | 983 | 808 | 974 | 81 | 78 | 39 | 11 |
| **Taken by the owner** | **1,466** | 238 | **1,632** | 228 | **77** | 8 | 1 | 0 |
| *No cash, for comparison:* discounts given | 203 | 523 | 243 | 439 | 22 | 55 | 41 | 5 |
| *Stolen or broken, at cost* | 70 | 74 | 82 | 97 | 7 | 8 | 5 | 1 |
| *Sold off or thrown out, at cost* | 19 | 128 | 64 | 150 | 4 | 14 | 11 | 0 |

| What the shops have | Start | Day 182 | Day 364 | Day 546 | Day 728 |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Stay open:** cash | 6,178 | 6,007 | 8,264 | 6,831 | 7,946 |
| and stock at cost | 2,179 | 2,415 | 2,791 | 2,623 | 3,382 |
| less what is owed | 0 | 367 | 1,005 | 304 | 971 |
| **Close:** cash | 261 | 46 | 8 | 4 | 0 |
| and stock at cost | 144 | 187 | 196 | 135 | 15 |
| less what is owed | 0 | 23 | 63 | 124 | 7 |

- **Nothing leaks.** In all 16 shops and every half-year the cash is right to the cent, and the pairs are right to the pair: what was there, plus deliveries and sellable returns, less sales, losses and what was sold off.
- **Theft is not what does it.** It is about one dollar in 90 of what survivors sell.
- **The shops that close have spent their cash in the first half-year.** It went from 261 to 46 thousand. 77 went to owners. The other 138 is what goods, rent, staff and bills cost beyond what came in. 43 of it became stock. So these shops **lose money before the owner takes any**. Rent and staff alone are 60 cents of each dollar that stays in the till.
- **Overdue bills grow:** the survivors owed 7 thousand that was over 60 days late after the first half-year, and 60 at the end. Two that count as open have next to no cash at the end (7-2 and 606-1, seed and number). So the count of closings is, if anything, too low.

## Test 4: the age of a shop or the date

The same shops, begun 364 days later. Their first year has the same dates as year 2 of the others.

- **Sales:** the old shops sell 14% less than the later ones on the same dates, 8 of 9 less. So it is the **age**.
- **Visitors:** the old shops have 3% fewer. The later ones have 9% fewer in their own first year too. So the fall in visitors is mostly the **dates** these shops got. The World lane found 0.8% fewer over 48 other shops.

## The five causes that were suggested

| Suggested | Found |
| --- | --- |
| 1. Smaller orders because missed sales are not seen | **No.** A buyer who sees them shrinks as much |
| 2. Money flows one way | **For closings, yes:** the shops that close lose money, and owners' pay uses up what is left. For survivors, no |
| 3. Wrong records and dead stock in the way | **Records, no. Dead stock, yes,** but by how the simulator counts it (below) |
| 4. Brands that stop giving credit | **Not by itself.** With enough cash the bills can be paid, and the survivors still shrink. Closings: see the World lane's `ENDS-IT.md` |
| 5. Something decays by rule | **Yes.** The ageing of seasonal shoes |

## Why ageing pulls the whole shop down

1. **A shop begins too fresh.** No seasonal shoe that is there on day 1 began its season before the year before. A shop that has been open for years would have older ones already.
2. **An old shoe keeps people away from new ones.** The World lane found this one (issue #1, 1 January, 48 shops, demand alone). The chance that a visitor asks for anything goes by the average appeal of every shoe the shop ever had. So a shop with 100 fresh shoes and 300 dead ones would have a quarter of the shoppers of one with the 100 alone.

By their count the start explains about a third (-10.1% becomes -7.0%), and the average most of the rest. My own proposal was the start alone, so it would not have been enough. **They are mending both, as settings that are off by default.**

**Measured since (1 January, late).** With `worn_range`, which gives an older shop shoes of earlier seasons on its first day, 25 shops were run for two years with and without it, computed once:

| | Without | With |
| --- | ---: | ---: |
| Closed within two years | 7 | 6 |
| Second year against the first, middle of the 18 that stay open in both | -13.5% | -10.7% |

Shop by shop the middle gain is 4.5 points (1.8 to 5.9), 13 of 18 do better and 2 worse. **So it is real and it is about a third of the decline at most.** It is in `REBUILT` now.

## What I would do next

1. **Ageing:** wait for the World lane's two settings. Then run this page's first two tests again, on new seeds.
2. **Closings: ask Ishnoor or a real owner first.** What does the owner of a small shop take home in a bad half-year? Today owners still take money in the first half-year that the shop needs in the second. One question on how low the bank may go before they stop would settle more than any run.
3. **When are the two-year runs fit for training data?** Survivors about level in years 2 to 4, and fewer closings after the first year than in it, as Ishnoor asked. I have not run years 3 and 4.

## What this does not show

- **Whether real shops behave so.** No real data was used. In real life shops do lose sales with an old range. How much is not known to us.
- **Small differences.** See above: 16 shops, once.
- **The switches are not all pure.** "Cash never runs out" also lets a shop order more. "No mistakes" also removes theft. "Shoes do not age" is not a world to keep.
- **Credit terms alone** were not switched.

The scripts are in `scripts/two_years/`. The rows are not kept in git.

## Four years, with the first one cut off (2 January 2027)

**The question is Ishnoor's:** no training label until the shops that stay open are about flat over years 2 to 4, and closings fall after the first year. 64 fresh places, four years, `4ea005a5` (seeds 6401 to 6432). 21 of them are older shops of up to about 400,000 dollars, and only those were run. Computed once.

| | Year 2 | Year 3 | Year 4 |
| --- | ---: | ---: | ---: |
| Sales against the year before, shops open to the end of that year, middle | **0.87** (0.64 to 0.94) | **0.97** (0.85 to 1.14) | **0.96** (0.81 to 1.13) |
| Stock against the year before, the same shops | 0.96 (0.86 to 1.03) | 1.09 (0.97 to 1.13) | 1.06 (0.87 to 1.19) |
| Closed, of those open at the start | 3 of 21 | 4 of 18 | 2 of 14 |

In the first year none of the 21 closed.

**Flat after the first year: yes, as far as so few shops can tell.** The line was written down before: no more than about 5% a year. In the 12 shops that were open for all four years, sales go by 0.98 a year from the second to the fourth (0.91 to 1.04). The fall of 13% lies between the first year and the second, so cutting off the first year takes it away.

**Closings are wrong, in level and in shape.** None in the first year and then 9 in 53 shop-years, 17 of 100 a year (9 to 29). All nine ran out of money, and no owner had retired or fallen ill.

**An earlier form of this page said that this fits small shops, and that was wrong.** It went by 14 of 100 for clothing shops with 1 to 4 staff (R4-038). That figure mixes shops of every age, new ones too. It is a yearly figure and leaves out 2020 and 2021. By age the same source has 8, 7 and 6 of 100 a year for shoe firms of 11 to 15, 16 to 20 and over 26 years (R4-037), and retirements are in that.

**The rule from Ishnoor, 2 January 2027.** He changed it after we had seen our own numbers. His figures from the labour office (BLS) were not opened by us.

| | Closings of 100 shops in a year |
| --- | --- |
| New shops | 15 to 20 in year one, 10 to 12 in years two to five, towards 4 to 8 after year ten |
| Shops of ten years and more, all reasons | 4 to 8, steady, no jump after the first year |
| The same, only for want of money | **3 to 6** |
| Shops of two to five years | 7 to 12, still falling a little |

No training label before that holds, and before sales stay flat in years two to four on more than 21 shops. Ours are at 17 where 3 to 6 is asked. **A hidden first year takes the jump out of the records, and not one of these closings.** Their causes have to be mended.

**Our older shops have no age.** They are only "not new", so nobody can say yet which of the two lines for older shops is theirs.

**Who closes:** of the 7 shops that sold less than their owner's plan in the first year 6 closed, and of the 14 others 3. A real older shop that is far under its own plan would mostly be gone already. One hidden year does not sort all of them out. This was looked at afterwards and not written down before.

**What is still not right:** the stock goes on creeping up. In the 12 shops a year's sales are 2.8 times the stock at the end of the first year, then 2.6, 2.3 and 2.1. So "the stock stays after the first year", which I wrote from the second year alone, is true of the second year only.

**What it means for the data:** records of older shops should begin after 52 weeks that nobody sees. **Neither of Ishnoor's two conditions holds, so no training label is made.** Sales looked flat in these 21 shops. In the independent checker's 36 shops that stayed open they fall by 7 of 100 a year, 0.93 (0.87 to 0.95) (`readiness/FOUR-YEARS.md` on `cloud/rebuild-check`). That is more shops, and it counts.

## Four years of sales in four parts, new and older shops apart

Ishnoor asked for this split on 2 January 2027. The places are those of a 90-place run (seeds 6801 to 6830, three each, `aa33f17b`, none of the three new rules) that were open for two years or more: 27 older shops and 5 new openings, up to about 400,000 dollars a year. Computed once. The mean change a year, on a log scale, so that the parts multiply to the whole.

| Older shops | To year two, 27 shops | To year four, the 17 still open | Each of the three steps |
| --- | ---: | ---: | --- |
| Visits | 0.98 (0.93 to 1.03) | 0.96 (0.93 to 1.00) | 0.99, **0.88**, 1.02 |
| **Of these, who ask for a shoe** | **0.93** (0.89 to 0.97) | **0.95** (0.91 to 0.99) | 0.94, 0.96, 0.94 |
| Pairs for each who asks | 0.98 (0.94 to 1.02) | 1.00 (0.97 to 1.02) | 1.02, 0.97, 1.00 |
| Price of a pair | 1.02 (0.99 to 1.04) | 1.02 (1.00 to 1.03) | 1.03, 0.99, 1.02 |
| **Sales** | **0.91** (0.84 to 0.97) | **0.92** (0.87 to 0.98) | 0.98, 0.81, 0.98 |

- **The one part that falls in every step is how many visitors ask for a shoe.** Who asks is served as well as in year one.
- **It falls by as much as the missing shoes rise.** Of 100 visits 34.2 asked in year one and 30.0 in year four. Those whose shoe was there in no size, or not to be seen, went from 2.4 to 6.5. The sum stands still: 36.7, 36.1, 36.6, 36.5.
- **That is so for the mean and not shop by shop** (correlation -0.17 in 17 shops), and the range of the sum is wide (-4.0 to +3.5). So it is a strong lead and no proof. `moves_on` and `fills_gaps` are the test of it.
- **Visits fall in one step, from year two to year three, and that step is mostly luck of these 17 shops.** Every shop's calendar has good and bad stretches of 250 to 500 days (`drift` in `world/calendar.py`). Worked out for these shops alone they give 1.05, **0.90** and 1.04, where the visits went 0.99, 0.88 and 1.02, and shop by shop the two go together (0.82). Over 300 other shops the drift is fair: the middle step is 1.00 in every year. **Without it visits go 0.94, 0.97, 0.98:** most of the loss comes at first, as a street with a clean past would have it.
- **The drift alone is strong in some shops:** in a year it takes more than a fifth of the visits from 8 of 100 shops and adds as much to 6 of 100 (300 shops, computed once). Its size is our assumption, and no founder was asked.
- **New openings cannot be judged:** 5 lived two years and 2 lived four. In the 5, sales were 0.82 of year one (0.63 to 1.10).

What is left out: larger shops, shops that closed in the first two years, and any real shop. A shop that stays open to year four has done better than the rest, so the last column is too kind if anything.
