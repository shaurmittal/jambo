# Messy till records (issue C21)

**In plain words:** a simulated shop can have wrong records, but it hands them over in a perfect file. No real till does. This takes the clean export of a run and gives back what a till would: sales with no item, two sizes with one barcode, refunds that belong to no sale, months that are gone. A second folder says what is really true, line by line, so that one can measure how much of the mess a program sees through.

Code: `simulate/messy_export.py`. Tests: `tests/core/test_sim_messy_export.py` and `tests/integration/test_sim_messy_export_world.py`. **Off by default:** nothing calls it, and no run and no clean export changes.

```bash
uv run python -m jambo_ml.simulate.messy_export --export <a clean export> \
    --out <a new folder> --answers <another new folder> --seed <a large random number>
```

`--without "wrong scan"` leaves a kind out, and never moves the dice of another.

## What the till hands over

`till/synthetic_till_<table>.parquet`: `stores`, `items` (the product file of today), `sale_lines`, `refund_lines`, `order_lines`, `delivery_lines`, `stock_today`, `stock_history`, `stock_changes`.

- **An item is a code and a text,** never the simulator's name for it. Joining lines to products, sizes and orders is now the reader's work.
- **Not in it, because it is no till's:** the shop's books and its bank balance (`postings`, `cash`), the calendar (`store_days`) and the list of every price change. What was paid stands on the line, and the product file has only the price of today.
- **The owner's notebook and the adviser's log** (`request_notes`, `advice_given`, new in the clean export on 31 December) are not a till's either, so they are left out. Whoever needs them beside messy records has to give them the till's codes first.
- **One time for a sale:** when it was keyed in. That it was sold the day before is not in the till.
- Shoes that are in the shop before they go on sale are in the stock. In the clean daily table they were missing.

## What can be wrong, how often, and what it rests on

Every shop draws its own numbers, for good. **All rates are OUR ASSUMPTION.** For most kinds a till's own help pages or forum posts say that it can happen. Nobody was found who counted how often (`evidence/stock.md`, sections 7 and 8).

| Kind | Least, usual, most | That it can happen | What would settle the rate |
| --- | --- | --- | --- |
| **Misc line:** a sale with no item. The stock stays | 1, 4, 10 of 100 lines | Documented (ES-019). That the stock stays is inferred there | Lines with an empty item in one year of a real export |
| **Wrong scan:** another size or colour of the shoe | 0.5, 1.5, 4 of 100 lines | Likely | A count of 200 sizes, twice, with the sales in between |
| **Shared code:** two sizes, one barcode. The till always sells the first | 0, 1, 5 of 100 items | A forum post, not opened (ES-020) | The product file, codes that are there twice |
| **Reused code:** a new shoe gets the code of one that is gone. Its old sales now carry the new name | 0, 5, 20 of 100 new items | **Nothing found** | An old and a new product file of one shop |
| **Refund with no sale:** on a gift card | 2, 10, 25 of 100 refunds | Documented (ES-018) | Refund lines with an empty order |
| **Split refund:** one refund, two rows, two ways of paying | 0, 2, 8 of 100 refunds | **Nothing found** | The same |
| **Edited later:** the day moved back, the price changed, or the line deleted, and no mark | 0, 0.3, 2 of 100 lines | **Nothing found** | Two exports of the same months, made a month apart |
| **History lost:** the till keeps so many months | 3, 12, 36 months | Documented for stock (ES-016, ES-022), a guess for sales | The first day in a real export |
| and a new till, which begins empty | 20 of 100 shops in two years | Documented that orders get lost (ES-025, not opened) | Asking the owner |
| and days that are missing | 25 of 100 shops, 1 to 14 days | Nothing found | Open days without a sale |
| **Stock of past days:** none, month ends, or 180 days | 40, 40, 20 of 100 shops | Each documented for one till (ES-016, ES-017, ES-024) | Which till the pilot shops have |
| **The stock means something else** from one day on: free to sell before, on hand after | 30 of 100 shops in two years, with 0, 2, 6 of 100 sizes put by | Documented for one till, 1 October 2026 (ES-017). The pairs put by are a guess | The export of a shop on that till |
| **Blank field:** no size or no colour in the product file | 0, 5, 25 of 100 items | Likely | The product file |

**One afternoon with one real export of a pilot shop would replace most of this table.** Until then no result on messy files says how well something does on a real shop. It only says what breaks it.

## Two rules that keep it honest

- **The stock follows from the lines.** A pair sold as another size is still there by the till, and the other one is missing. A code that two sizes share runs one of them below zero. The next count mends it, and its correction is another number than in the clean file. Without any mess the till's stock is the clean one in 2,007,254 of 2,007,254 rows that were compared (6 shops, 240 days, seed 11).
- **An earlier export has the same damage** as far as it had happened by then. Lines that are edited later are the exception on purpose: last month can look different in the next export.

## What it does to six shops

Seed 11, 240 days, the wired settings of 30 December, four draws of mess. Computed once.

| Of 100 | Four draws |
| --- | --- |
| Sale lines on a wrong item or on none | 7.7 to 8.2 |
| Sale lines that are handed over at all | 65, 88, 100, 100 |
| Items whose stock today is not the clean record's, by shop | 1 to 33 |
| Refund rows that point at no sale | 14 to 21 |

This is on top of what the run itself gets wrong. The clean record is not the shelf either.

## What it does not do

- **The owner never feels it.** They bought by the clean record. `wrong_rings`, `wrong_boxes` and late entries are the mistakes an owner acts on. **A run with `wrong_rings` has wrong scans already: leave them out here,** or they count twice.
- **No till is copied.** Shops draw each part by itself. In life one untidy shop is likely untidy in everything, and one brand of till decides several rows of the table together.
- **Not built:** sales that never reach the till or are entered twice, orders that nobody typed in, exchanges that are not rung, bills and emails outside the till, tax lines, discounts as lines of their own, half-spelled names. The register asks for some of them under C21. Nothing was found on how often.
- **A refund with no sale is worth what was paid.** One till caps it at the price of today (ES-018).
- **The names are ours** ("STYLE 40 CREAM 8"). Real ones are worse.

## For whoever uses it

- **A model gets the `till` folder and nothing else.** Not the answers, and not the clean export of the same run beside it. `made_from` in `messy_export.json` is the code of the run's seed, as in a clean export, so `exports_that_share_a_seed` finds a pair.
- `weekly.py` does not read these files. Turning them into a sales table is the test itself.
- `mess={store_id: Mess(...)}` in code sets a shop by hand. That is the place for a real shop's rates once there are some.
