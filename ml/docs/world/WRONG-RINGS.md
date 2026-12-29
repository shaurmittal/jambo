# A pair that is rung up as another size or colour

Without this the till always knows what went out of the door. A record goes wrong only when a unit vanishes, a box is typed in wrong or a sale is keyed in late.

**In life somebody scans the wrong box or touches the wrong line.** One mistake makes two wrong records: the till still has the size that left, and misses one that did not. The sale in the books is of a size that nobody bought, so an owner may order that one again.

**The setting is `wrong_rings`, off by default and not wired yet.** The code is `world/wrong_rings.py`.

## How it works

Every number is our assumption.

| What | Range | Why this range |
| --- | --- | --- |
| Shops where it never happens (`NEVER`) | 25 of 100 | They scan every tag, and it is the right one |
| Of the sales of the others (`OF_SALES`) | 0.1 to 4 of 100, and few shops are near the most | From a careful shop to one that types by hand |
| In the size, or else in the colour (`SIZE`) | 70 of 100 mistakes | Sizes lie beside each other on the shelf and on the screen |
| A size next to it (`NEXT_TO_IT`) | 80 of 100 mistakes in the size | |

- **Only the same style is mistaken,** and only what came to the shop on the same day.
- **The till may say that there is none left** of what it is told. The record then goes below zero, and that is counted.
- **What is brought back goes by the receipt.** So the same two records are put right again.

## What it does

The same 32 stores as in [STOCK-COUNTS.md](STOCK-COUNTS.md), with `stock_counts` on, computed once. 2,958 of 436,338 sales are rung up wrong, or 7 in 1,000, and 3.5% in the worst store. 13 stores have none. Missed first choices go from 36.4 to 36.8%. The table there has the rest.

## What the runtime has to change to switch it on

1. **`WorldOptions.wrong_rings`,** off by default. `resolved["wrong_rings"]` holds `wrong_share(seed, store_id)`, and it is hidden.
2. **When a sale gets its row** (also a late one, on the day it is keyed in): `rung_up_as(share, seed, store_id, request_id, variant_id, all_alike(rows))`. The shelf loses what was bought, and the record what was rung up. The row in `sales` has what was rung up.
3. **The price is that of what is rung up,** and that is what is paid and later given back. Only a markdown or a price by size makes them differ. **My trial charged the price of the true one,** so its takings are a little off.
4. **A return** has the variant of the sale's row, and the record of that one goes up. The shelf gets back what was really bought. `exchanges` goes by what was really bought.
5. **A hidden table** says for each such sale what was really bought, or nobody can count these.
6. **Whoever compares sales with requests** has to go by that table: `fulfilled_variant` stays what the shopper took home.
7. **Dice:** `wrong-rings-v1/`, `wrong-ring-v1/`.

## What it does not do

- **Nobody rings up another style,** and nobody forgets to ring up at all. A unit that leaves without a sale is `shrinkage`.
- **The store's staff never notice it** when the shopper is still there.
