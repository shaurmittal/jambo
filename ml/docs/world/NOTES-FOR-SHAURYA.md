# Notes for Shaurya

What the world lane decided while you were away, newest first. Each can be undone. Say so in the chat or on
issue #1 if you want it otherwise.

| When (IST) | What I decided | Why | To undo it |
| --- | --- | --- | --- |
| 29 Dec, 15:39 | **Owners order everything from a brand on one evening** (`order_days`), off by default. 15 of 100 still order whenever they notice something | Before, the middle shop placed orders on 252 days of a year, one shoe at a time. Jambo will propose such orders, so they should look real. Now it is 116 days, and the average shop misses 37 and not 35 of 100 first choices | Leave the setting off |
| 29 Dec, 15:39 | **An owner keeps the money that the shelves still need** | One owner took 95,742 dollars home on day 12 that were meant for stock. It moves the average little | Do not pass `shelves_cents` |
| 29 Dec, 14:17 | **I built `owner_pay` again, by Ishnoor's answer,** off by default. It replaces the one of 12:35 | The middle shop now has 3 to 6 weeks of all it spends in the bank, as Ishnoor said, and not 26. **It gets harder for shops:** 7 of 32 close and not 2, 15 lose money and not 11, and one first choice in three is missed. You two should say whether that is too dark | Leave the setting off |
| 29 Dec, 14:17 | **The smallest and the largest shop** (`smallest_shop`, `largest_shop`), off by default. Each run draws its own lines, near 120,000 dollars and between 3 and 5 million | You and Ishnoor decided it. 45 of our 128 shops are drawn again as other shops. None is lifted to the line | Leave the settings off |
| 29 Dec, 14:17 | **One box and not two** (`nearest_box`), off by default. An owner still takes a second one for 0 to 20 of 100 everyday shoes | You and Ishnoor decided it. How rare "rarely" is, is my guess. 8% less is bought, 2% less is sold | Leave the setting off, or change `ONE_MORE` in `nearest_box.py` |
| 29 Dec, 14:17 | **A landlord may take less rent for a time,** rarely, and only from a shop that has paid late | Ishnoor's answer. How often is my guess: 6 of 100 after one late rent, 18 after three | `YES_PER_LATE` in `lower_rent.py` |
| 29 Dec, 14:17 | **Nobody closes a shop on purpose that has money,** or before they have tried for half a year | The session that wired it found a shop closed with 159,600 dollars in the bank | `TRIES_FOR_DAYS` in `rescues.py` |
| 29 Dec, 12:35 | **I built owners who pay themselves** (`owner_pay`), off by default | No owner in our world ever took a cent out of the shop. So the middle shop had 29 weeks of its sales in the bank on the first day and 15 at the end, and hardly any owner had to choose what to buy. **It is a big change:** with it the middle shop ends with less than 2 weeks, 5 of 32 shops close and not 1, and misses go from 25.9 to 28.4%. Please see questions 14 and 15 | Leave the setting off |
| 29 Dec, 12:35 | **I built owners who try to save the shop** (`rescues`), off by default. Ishnoor asked for it | Each owner tries a few things: less pay, a loan, a sale, fewer new shoes. **It helps little:** 4 of 32 shops close and not 5, and none of the 17 in trouble earned money again. That may be too dark now | Leave the setting off |
| 29 Dec, 12:35 | **More buyers in clothes shops want two things:** in the middle shop 33 of 100 receipts and not 21 | Ishnoor said 35 to 55 in most shops, and nearly all of ours were below that | The line `SECOND_WISH` in `baskets.py` |
| 29 Dec, 12:35 | **About three shops in ten take nothing back** where the others swap sizes, and each run draws its own share (20 to 40%) | Ishnoor's answer: a shop that does not swap is final sale | `FINAL_SALE` in `operations.py` |
| 29 Dec, 10:55 | **I found a fault in how owners buy new shoes, and mended it as a setting that is off.** They bought too much of nearly everything they had never sold. The mend is small: 6% fewer for a season | The other sessions asked why half of a season's buy is left. Most of it has two other reasons: owners always round up to whole boxes, and nobody can tell which new shoe will be the hit | Leave `fair_beliefs` off |
| 29 Dec, 09:50 | **I mended a small fault in the suppliers who have none left.** They said "never again" of a shoe that they still made. Also: my first count of what is left of a season was pulled by one large store, so I corrected it | The session that wired it found the fault | Undo the commit "Nobody says never of a shoe that is still made" |
| 29 Dec, 09:20 | **I counted what is left of the shoes that our stores buy for a season: half of them.** At the same time half of the sizes run out. Nothing was changed | It is the other side of the missed sizes, and you two can say whether it looks like a real shop | Nothing to undo |
| 29 Dec, 07:50 | **I counted why shoppers in our stores do not get what they wanted.** Nothing was changed. 41% of the misses: a seasonal shoe was bought once, as Ishnoor said owners do, and one size ran out. Another 41%: the size was on order and not there yet | The gate fails on how much stores miss, and you two have to decide what it should count. See [WHY-MISSED.md](WHY-MISSED.md) | Nothing to undo |
| 29 Dec, 07:10 | **I built shoppers who bring a pair back and take another size** (`exchanges`), off by default | Our data card said that nobody exchanges. In a shoe shop it is an everyday thing, and it makes sales by size misleading. **It also makes fewer stores lose money** (11 and not 16 of 32), since a return is then not always a lost sale | Leave the setting off |
| 29 Dec, 06:45 | **I built suppliers who have none of a size for a while, or stop making a shoe** (`supplier_stock`), off by default | Until now a refused order was filled the next day as if nothing had happened. "Order this again" is what Jambo will say most, and the answer is often no. **It makes stores miss more** (25.9% to 29.7% in 32 stores, by what people wanted), and all of that is for shoes that nobody makes any more | Leave the setting off |
| 29 Dec, 06:10 | **I built owners who pay for fewer hours after a loss** (`cuts_hours`), off by default | 460 of 1,000 stores lose money in the checks lane's rehearsal, and our owners never did anything about it. **It makes fewer stores lose money, so only you and Ishnoor should switch it on** | Leave the setting off |
| 29 Dec, 04:45 | **A shoe on sale goes back to the full price only when at least half of its sizes come in,** and not after one refilled pair | One small store changed its tags 208 times in a year. No owner does that | The line with `there[shoe]` in `markdown_steps.py` |
| 29 Dec, 04:15 | **I built shoppers who take the next size** (`next_size`), off by default | Our data card said that nobody does, and in a shoe shop it is the first thing a seller offers | Leave the setting off |
| 29 Dec, 03:50 | **Shoppers no longer ask for a shoe that is nowhere in the shop,** unless they came for it (`on_the_wall`), off by default | 3 in 10 of our "missed" sales were for such a shoe. In a real shop most people would not know it existed. **It makes the miss rate look better by what people ask for. By what they wanted it stays the same** (27.1 and 27.3% in the integrator's run), and that is the one the gate goes by | Leave the setting off |
| 29 Dec, 02:55 | **Owners now judge a shoe as a whole before a markdown** (`markdown_steps`), off by default | I found that a third of the shoes marked down had just sold a pair. No shopkeeper does that | Leave the setting off |
| 29 Dec, 01:36 | **I built shoppers who come back for their size** (`comes_again`) before Ishnoor's answer, off by default | It was the last gap in how shoppers behave that nobody had. The answer can still change the numbers | Leave the setting off |
| 29 Dec, 01:10 | **At most half of the full-price shoppers wait for a sale,** in a store where everything is always on sale. I first had 80% | With 80% one store lost half of its full-price shoppers, which looked too much | `STRENGTH` in `patient_shoppers.py` |
| 29 Dec, 00:50 | **Bargain hunters are now moved by a discount in every store.** Before, in a quarter of the stores they were not, by my mistake | A bargain hunter who ignores a sale is none. Stores where no sale moves anybody go from 32% to 10% | Take `comes_for_the_price` out of `shopper_types.py` |
| 29 Dec, 00:25 | **Next I build shoppers who learn to wait for a sale** (`patient_shoppers`), off by default | The integrator on your Mac listed it as free, and nobody else had begun | Leave the setting off |
| 29 Dec, 00:16 | **`one_back` stays off** in the first dataset | Ishnoor described a better rule, small refills until a shoe has proved itself, and it is built | Switch `one_back` on |

**For you and Ishnoor, when you have time (nothing waits for it):**

1. On an ordinary day, about how many shoes of 10 in a small shop carry a sale price? In our stores it is 4 to 5.
2. Does an owner ever put a marked-down shoe back to the full price?
3. Out of 10 people whose size is not there, how many come back for it later? Does the shop note their name and call them?
4. How many suppliers want their money in less than 30 days?
5. Of 10 people who leave because the shop does not have it, how many asked for a shoe that was not on the wall at all?
6. When a size is gone, how many people of 10 take the next size of the same shoe?
7. When a shop loses money for some months, what does the owner do first: fewer hours for the staff, less stock, more work of their own, or nothing?
8. Of 10 times that a shop orders a size again, how often does the supplier say it has none?
9. Of 10 shoes a shop has this year, how many can it still order next year?
10. Of 10 pairs that come back, how many are for the size, and how many of those people take another size on the spot? Does the till book that as one exchange, or as a return and a new sale?
11. When a shoe was bought once for the season, how soon is the first size gone in a real shop, and how many sizes are gone by the middle of the season?
12. Of ten pairs that a shop buys for a season, how many are left when it ends? In our middle store it is between four and five.
13. (Answered: one box.) A shop thinks it will sell 14 pairs of a size in a season, and the box holds 12. One box or two? And a size of which it may sell one pair in three seasons: does it buy one?
14. (Answered: 3 to 6 weeks.) On an ordinary day, about how many weeks could a small shop pay everything (goods, rent, staff) from what is in the bank?
15. (Answered: 3,500 to 6,500 dollars a month.) What does an owner take for themselves in a month, and what do they do with money that is left over: take it home, or leave it in the shop?
16. (Answered: they rather wait, and 1 to 3 of 10.) When a shop is in trouble, does a landlord ever lower the rent, or only wait? Of 10 shops that try to save themselves, how many earn money again?
17. An owner expects to sell a third of a pair of one size in a season. Do they buy that size at all?
18. With owners who live on their shop, 7 of 32 shops close within 16 months. Is that too many for shops that sell 120,000 dollars a year or more?
19. Of every 100 dollars that a small shop sells, about how much goes to rent, and how much to staff? In our middle shop it is 18 and 12, and in a quarter of the shops the rent is over 36.
20. How often does an owner order again from the same brand: every few days, every week, every month? On one fixed day, or whenever a size is gone?
21. Does a brand ask for a smallest order, in dollars or in pairs, before it sends anything?
