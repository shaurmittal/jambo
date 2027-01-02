# Which older shops close, and what their bills are

2 January 2027, independent checker. Nothing new was run for it. It joins the runs I already had, none of them with a mend for closings. Ranges hold 90 of 100 and treat shops as on their own, so the true ones are wider. All reasons are counted, also owners who retire (about 2 of 100 a year).

## By size

Older shops that were open after year one, by what they sold in it. Three sets, 41 towns, two or four years:

| Sold in year one | Shops | Closed, of shop-years after it | Of 100 a year |
| --- | ---: | ---: | ---: |
| Under 150,000 dollars | 8 | 7 of 13 | 54 (32 to 74) |
| 150,000 to 300,000 | 25 | 9 of 56 | 16 (10 to 26) |
| 300,000 to 600,000 | 31 | 10 of 75 | 13 (8 to 21) |
| 600,000 to 1,200,000 | 22 | 3 of 44 | 7 (3 to 16) |
| More | 27 | 2 of 45 | 4 (1 to 13) |

- **From 600,000 dollars on closings are about what Ishnoor asks for (4 to 8): 5 of 89. Below it they are 26 of 144, 18 of 100.**
- It explains itself in part: a shop in trouble sells less in year one already.
- 20 of the small shops were chosen because their owner would stop buying in trouble. That was drawn and not seen, but they are not a fair draw of all.
- The sets differ. In one the shops of 300,000 to 600,000 close 2 times in 29 shop-years, in another 4 of 7 shops in a year.

## By what is left of 100 dollars

70 older shops of 18 towns that were open after year one. Rent, staff, overheads and the loan as planned on the first day, goods as they were sold, all over the sales of year one **before refunds** (about 9 of 100). Rises during the year, cuts of hours and markdown by a lender are not in it.

| Middle shop, of 100 dollars sold in year one | Open after year two (60) | Closed in year two (10) |
| --- | ---: | ---: |
| Left after the goods | 54 | 47 |
| Rent | 4 | 6 |
| Staff | 12 | 16 |
| Energy, insurance and the like | 4 | 7 |
| Left before the owner's pay | **30** | **12** |
| What the owner means to take | 4 | 9 |
| Left after it | **25** | **3** |

(Each number is the middle of its own column, so they do not add up.)

| Left after the owner's pay | Shops | Closed in year two |
| --- | ---: | ---: |
| 10 of 100 or more | 50 | **1** |
| less | 20 | **9** |

- **Too high, corrected the same evening:** sales here are before refunds and bills are those of the first day. Every dollar of 20 of these shops was then counted. After refunds and all real bills, before the owner, the middle open shop keeps 14 of 100 and the middle one that closes keeps nothing. The World lane counted 60: 17 left for larger shops that stay open, 3 for small ones, after the owner.
- **So closings are no luck. They can be read from the first day's plan and the first year's sales.** I looked for the line of 10 in the numbers, so somebody else has to see it in other towns.
- **Two things are odd at once.** The middle shop keeps 25 of 100 dollars after its owner is paid, before refunds. That looks far too good for a shoe shop. And the thin ones die within a year. In life, I would think, most shops are thin and go on for years. **The world seems to have too many rich shops and too few that live on little.** That is my reading and no measurement of real shops.
- Rent and staff are low against the founders' answers (rent 5 to 12 of 100, staff 15 to 25). Dearer bills alone would make the rich ones normal and kill more of the thin ones.
- Under 300,000 dollars the middle open shop *means* to pay its owner 19 of 100, above 1,200,000 it is 1.

**Corrected the same afternoon:** the first version said that the owner's pay decides in small shops, and that one should try a pay that is no more than the shop has earned. **The simulator does that already** (`pay_by_books`, and `pay_tonight` leaves a month of bills in the bank), and nobody closes over a pay. I had looked only at the pay that was planned. So the pay taken is smaller than in the table, and that advice is void. What really left the till of these shops is being measured.

`scripts/who_closes_by_size.py`, `who_closes_bills.py` and `who_closes_bills_read.py` were used for it. They read runs that are not in git.
