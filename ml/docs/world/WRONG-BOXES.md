# Pairs in the wrong box, and a till that is wrong before the first day

Without this a record goes wrong when a unit vanishes, a delivery is typed in wrong or a sale is rung up as another size. And every shop opens its books with a perfect till. At a yearly count of everything 10 of 100 records are then wrong, in the average shop.

**The founders' number (Ishnoor, 29 December, for both founders):** at a count of everything 35 to 65 of 100 records are wrong by a unit or more.

**The setting is `wrong_boxes`, off by default and not wired yet.** The code is `world/wrong_boxes.py`. It is meant to go with [`stock_counts`](STOCK-COUNTS.md) and [`costs_of_sales`](COSTS-OF-SALES.md), which says who is new.

## How it works

- **Whoever tries on two sizes leaves two pairs and two boxes on the floor.** Now and then a pair goes into the box of the size beside it. By its boxes the shop then has one pair less of one size and one more of the other. Nobody writes that down, and the till knows of neither.
- **No unit is lost by it.** The next count puts both records right.
- **A shop that exists already has done this since it last counted everything,** and has lost a unit now and then. So its till is wrong on the first day. What is really there stays as it was drawn. A new opening begins with a till that is right.

| What | Range | Why this range |
| --- | --- | --- |
| Shops where it never happens (`NEVER`) | 10 of 100 | They look into every box before it goes back |
| Of 100 people who ask, after how many it happens (`OF_ASKS`) | 1 to 15, half of the shops under 4 | Our assumption. A busy floor on a Saturday, and one that nobody tidies |
| The same with clothes (`CLOTHES`) | 0.3 times as often | A shirt carries its size on itself. It hangs in the wrong place, or its tag is off |
| Since when, in a shop that exists already | Since its last count of everything, by its own habit. 156 weeks for who never counts everything (`LONGEST_WEEKS`) | Our assumption |

## What it does

32 stores (seeds 42, 7, 11 and 23, 480 days), with all that was wired at `1e40364`, computed once.

| | Without | With |
| --- | ---: | ---: |
| Records wrong on the first day, of sizes that are there. The 8 shops that counted everything 44 to 52 weeks ago, the middle one | 0 | **56 of 100** (14 to 74) |
| The same in all 24 that exist already, the middle one | 0 | **46 of 100** (2 to 87) |
| Records wrong at a count of everything within the run, average store | 10 of 100 | **19 of 100** |
| Days on which the record of a size is wrong, average store | 7.3% | **13.1%** |
| The till says there is some and the shelf is empty, average store | 0.6% | **1.3%** |
| First choices missed, average store | 35.4% | 35.3% |
| Units sold | 469,404 | 469,788 |
| Shops that close | 3 | 3 |
| Pairs in a wrong box | 0 | 11,691 |

- **A shop that has not counted for a year is where the founders put it.** That is the count they speak of. I set the range for that, and did not move it after I had seen the result.
- **Within the run it is less:** 19 of 100. Owners look into a few odd sizes on an evening, half of the counts come sooner than after a year, and the numbers of the run have sizes in them of which there is nothing, by the till and on the shelf.
- **It hardly costs sales.** What a shop has too few of in one size it has too many of in the next.

## What the runtime has to change to switch it on

1. **`WorldOptions.wrong_boxes`,** off by default. `resolved["wrong_boxes"]` holds `wrong_box_share(seed, store_id, shoes=segment != "apparel")` and is hidden.
2. **The first day:** `wrong_at_first(...)` gives what the till says of every variant on sale by the first day. `opening` is `opening_units` of those, `alike` is `all_alike(rows)` (`wrong_rings.py`) with only such variants in it, `weeks` is `weeks_since_a_count(stock_counts(...), first_day)`, `asks_a_week` is the weekly visits times the conversion, and `lost_a_day` the `daily_loss_chance` of `record_habits`. Not for a new opening. **The record then starts at another number than the shelf,** which `Inventory` cannot do yet, and the books have to say so in a hidden table.
3. **After each request is answered:** `put_back_as(share, seed, store_id, request_id, first_choice, alike, shelf)`, with the shelf as it is then. When it gives a pair, the shelf loses one of the first and gains one of the second. The record does not move.
4. **A hidden table** says for each time which size went into which box, or `reconcile` cannot add up the shelf.
5. **Dice:** `wrong-boxes-v1/`, `wrong-box-v1/`, `wrong-at-first-v1/`.

**The opening stock's value** in the owner's books goes by the record, and in the hidden ones by the shelf. That is as in life.

## What it does not do

- **Nobody finds the wrong size in the box** and goes home annoyed. The shopper gets what the box says.
- **A box is never put on the wrong shelf,** where it is there and nobody finds it.
- **Mistakes in deliveries before the first day** are not in the first till.
