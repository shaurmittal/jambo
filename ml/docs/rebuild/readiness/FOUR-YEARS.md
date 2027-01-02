# 60 shops over four years

2 January 2027, independent checker. Base `3759ff7e`, seeds 8303, 8311 and 8317, 20 shops each, all sizes, four years of 364 days. Computed once. 47 older shops and 13 new openings. Ranges in brackets hold 90 of 100. They treat every shop as on its own, and shops of one seed share a town's economy, so **the true ranges are wider: these are three towns.**

The first try broke off when the machine ran out of memory. 21 shops were saved from it and the other 39 were made one by one. None of the 39 failed.

## Corrected on the evening of 2 January: most of the fall is streets and one kind of shop

Points 1 and 4 below are what I wrote in the morning. **They blamed the owner for more than the owner does.** The World lane found two things in its 60 towns, and I tested both on these 47 shops, which are from other towns:

- `keeps_up` draws about 12 of 100 shops that let their range run down, and half of those never take in a new shoe. Who they are is drawn before the first day.
- Each shop's street has luck of its own. It can be worked out without an owner, so it can be divided out.

| Shops open all four years | Sales, year 4 of 2 | Their street | **Sales, street divided out** | Fell |
| --- | ---: | ---: | ---: | ---: |
| 8 that let their range run down, mean | 0.65 (0.49 to 0.86) | 1.00 | **0.65** (0.50 to 0.84) | 7 of 8 |
| 28 that keep up, middle | 0.88 | 0.93 | **0.99** | |
| the same, mean | 0.85 (0.77 to 0.94) | 0.89 | **0.96** (0.88 to 1.03) | 16 of 28 |

- **So shops that keep up hold their sales from year two to year four, as far as 28 shops of three towns can show it.** These towns had bad streets. A slow fall of up to 6 of 100 a year still fits the numbers.
- **The eight that run down lose a third in two years, and not one of them closed.** That is no real shop, as the World lane says itself.
- **One step is left: year two against year one,** 0.91 with the street divided out (0.88 to 0.94), in 24 of 28. It is there in every set of shops so far. In 45 other older shops with 200 wishes a week or more (seeds 9001 to 9015) year two sells 0.86 of year one in the middle, street not divided out.
- What I found about sizes that stay empty is still so. It is where the eight lose their sales, and hardly what moves the others.

`scripts/streets_apart.py` repeats it.

## In short, as written in the morning

1. **Shops that stay open do not hold their sales. They lose about 7% a year.** That misses the line written down before the run (0.95 a year or more), and it misses Ishnoor's first rule.
2. **Older shops here close about as often as Ishnoor asks for: 7 of 100 a year, 4 of 100 out of money.** That is not what the two builders found in small shops (17 and 23 of 100, out of money). The code is the same in all that touches a closing, so the places differ. Nobody should call the closings right or wrong from one of the three sets.
3. **There is no cliff after the first year.**
4. The stock grows in the second year and then stays, while sales go on falling. **People still come and still want shoes. The right one is there less often.**

## Who closes

**The goal changed on 2 January, after all of us had seen our own numbers.** It was "no cliff, about 14 of 100 a year". It is now Ishnoor's: for shops of ten years and more 4 to 8 of 100 a year for all reasons, and 3 to 6 out of money.

| Of those open at its start | Year 1 | Year 2 | Year 3 | Year 4 | Years 2 to 4, a year |
| --- | ---: | ---: | ---: | ---: | ---: |
| Older, all | 3 of 47 | 2 of 44 | 5 of 42 | 1 of 37 | **8 of 123: 7%** (4 to 11) |
| of these out of money | 3 | 2 | 2 | 1 | **5 of 123: 4%** (2 to 8) |
| of these the owner left, as the world had planned it | 0 | 0 | 3 | 0 | 3 |
| Older, under 200 wishes a week | 2 of 21 | 2 of 19 | 2 of 17 | 0 of 15 | 4 of 51: 8% (4 to 16) |
| Older, 200 wishes a week or more | 1 of 26 | 0 of 25 | 3 of 25 | 1 of 22 | 4 of 72: 6% (3 to 12) |
| New openings | 1 of 13 | 1 of 12 | 1 of 11 | 1 of 10 | 3 of 33 |

"The owner left" means that the shop closed on the very day which `owner_leaves` had set. All others count as out of money. I did not look up each one's bank account.

**Beside the other lanes**, older shops with few wishes, out of money, years 2 to 4:

| | A year | Seeds |
| --- | ---: | ---: |
| World lane (`15d67b59`) | 24 of 104: 23% | 4 |
| Third cloud Claude (`4ea005a5`, up to 400,000 dollars) | 9 of 53: 17% | 32 |
| Here | 3 of 51: 6% | 3 |

Luck among single shops hardly explains 3 of 51 beside 24 of 104 (about 1 chance in 200). Luck among towns may. The set over 32 seeds is the one to trust most, since it has the most towns. It is still two to four times too many.

New openings: closings do not fall with age here, and 13 shops are too few to say so.

## Do shops hold their sales?

Takings of older shops that were open all four years, 36 shops:

| | Middle shop |
| --- | ---: |
| Year 2 against year 1 | 0.94 (0.88 to 1.01) |
| Year 3 against year 2 | 0.90 (0.87 to 1.00) |
| Year 4 against year 3 | 0.90 (0.86 to 0.98) |
| **A year, from the second to the fourth** | **0.93** (0.87 to 0.95) |
| Year 4 against year 1 | 0.83 (0.75 to 0.96) |

27 of the 36 sell less in year four than in year two. By seed it is 0.93, 0.89 and 0.99. This is money taken in. Brands here raise prices by 1 to 2% a year (`price_rises`), so pairs probably fall a little more.

These are the shops that lived. The ones that closed are left out, so the fall of all shops together is larger.

**Cutting off the first year does not mend this.** The fall goes on in years three and four.

## Stock

The same 36 older shops:

| | Year 1 | Year 2 | Year 3 | Year 4 |
| --- | ---: | ---: | ---: | ---: |
| Times the stock is sold in the year | 3.2 | 2.7 | 2.2 | 2.2 |
| Weeks of sales in stock at the end of the year | 17 | 21 | 22 | 21 |

Against the year before, among all older shops open through both years, the stock is 1.15, 1.04 and 0.97 and the goods sold are 0.92, 0.90 and 0.91. So from year three on the stock no longer grows, and the sales still fall.

## Why they sell less

Looked at afterwards, in the 12 older shops that lived four years and were saved whole. They are not picked at random (the largest shops are missing), so this is a direction and no size.

**It is not the crowd, the price cuts or the wish. The right shoe is there less and less often.**

| What could it be | What I found |
| --- | --- |
| Fewer people come | No. Visits in year four are 0.94 of year one in the middle shop |
| Fewer want anything, with no owner and no stock in the sum (92 older places, 9 seeds) | Hardly: 0.99 a year (0.985 to 1.00) |
| The same in shops that never take in a new shoe (11 of those 92) | **Yes: 0.88 a year** (0.82 to 0.94) |
| People get used to price cuts (5 shops, their own cuts played back) | No: 0 to 4 points in three years |
| People stay away after an empty shelf | Little: in the 5 shops of 12 where anybody does, 0 to 7 of 100 more than in year one |

Of 100 people who want a shoe, mean of the 9 shops that take in new ones:

| | Year 1 | Year 2 | Year 3 | Year 4 |
| --- | ---: | ---: | ---: | ---: |
| The size is there | 63 | 65 | 64 | **53** |
| The shoe is there and the size is not | 26 | 24 | 23 | 27 |
| No size of it is there, and the owner had not dropped it | 10 | 8 | 9 | 13 |
| No size of it is there, for the owner had dropped it | 1 | 4 | 4 | 7 |
| **They buy** | 47 | 45 | 43 | **38** |

- **The shops hold more stock and have the wanted size less often.** So the money is in the wrong shoes. That fits what the Mac found of the owner beside the six-week buyer.
- In the last year and a half it gets worse quarter by quarter (from 68 to 49 of 100). I do not know why it begins then.
- **People go on wanting shoes that the shop has dropped.** That part grows from 1 to 7 of 100. Most of them ask for another shoe or leave without a word. Whether a real shopper still misses a shoe that left years ago is a question for the founders.

### When the shoe is there and the size is not

Looked at on the afternoon of 2 January, in the same 12 shops (`scripts/empty_size.py`). Of 100 people who want a shoe, mean of the shops:

| The size is missing, and | Year 1 | Year 2 | Year 3 | Year 4 |
| --- | ---: | ---: | ---: | ---: |
| **9 shops that take in new shoes:** it is on its way | 12 | 10 | 9 | 9 |
| out for three months at most, none on its way | 11 | 11 | 11 | 12 |
| **out for longer, none on its way** | 2 | 3 | 3 | **5** |
| **3 shops that never do:** it is on its way | 9 | 6 | 5 | 4 |
| out for three months at most, none on its way | 13 | 12 | 10 | 7 |
| **out for longer, none on its way** | 3 | 13 | 21 | **22** |

So a part of it is sizes that run out and that nobody orders for months, and that part only grows. The three shops that never take in a new shoe show it most. Why it is not ordered this cannot say: the brand may have stopped making the shoe, its season may be over, or the owner may not want it.

`scripts/who_asks.py`, `wishes_end.py` and `empty_size.py` repeat this.

## What I could not check

- Whether any of it holds in a real shop.
- **Why owners hold the wrong shoes.** I show that they do, in 12 shops, and not which rule of theirs does it.
- The rules that came after this base (`year_memory`, `stocks_as_meant`, `hopes_in_sales`, `place_year`, `winters`). They are off here.
- How old the older shops are. The world gives them no age, so the goal for shops of ten years is the nearest there is.
- Ishnoor's labour office figures. Nobody here has opened the source.

`scripts/years.py` and `mean_stock.py` make the tables for a run that is saved whole. The 39 shops that were made one by one went through the same sums in a throwaway script.
