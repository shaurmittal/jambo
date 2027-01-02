# Trial code

`rescues-runtime.diff` is the changed copy of the runtime that the trial of [RESCUES.md](../RESCUES.md) used, made on commit `7ef7537`. Apply it from the top of the repository with `patch -p1`.

It is here to be read beside the list in that paper. Do not merge it: it switches things on through globals, has no tests, and does `ask for time` in a short form.

`stock-counts-runtime.diff` is for [STOCK-COUNTS.md](../STOCK-COUNTS.md) and [WRONG-RINGS.md](../WRONG-RINGS.md). It is made on commit `1da19d5` of `shaurya/world`, where the others are wired already.

`new-openings-runtime.diff` is for [NEW-OPENINGS.md](../NEW-OPENINGS.md) and for the pay in a loss, on `8579ebe`. It has `costs_of_sales` in it.

`costs-of-sales-runtime.diff` is for [COSTS-OF-SALES.md](../COSTS-OF-SALES.md), on `49f309a` too.

`one-shipment-runtime.diff` is for [SHIPMENTS.md](../SHIPMENTS.md), on `49f309a` of `shaurya/wire-order-days`.

`order-days-runtime.diff` was made on `7ef7537` and has the ones for `rescues` and `owner_pay` in it. It adds `order_days` (`OD`) and the money that stays for the shelves (`SH`, `_short`).

`owner-pay-runtime.diff` is the same for the trial of [OWNER-PAY.md](../OWNER-PAY.md), also on `7ef7537`. It has the first one in it, and `smallest_shop`, `largest_shop` and `nearest_box` in a short form.

`brand-deals-runtime.diff` is for booking early, swaps and returns in [SUPPLIER-OFFERS.md](../SUPPLIER-OFFERS.md), on `d0ce9c0c` of `ishnoor/realism-rebuild`. Unlike the others it is meant to be merged: both settings are off by default, and it has its tests, the tables and the data card in it. It needs `world/brand_deals.py`, which is in the same commit.

`four-rules-runtime.diff` connects [THREE-SMALL-RULES.md](../THREE-SMALL-RULES.md) and [LINE-SHEETS.md](../LINE-SHEETS.md): `brand_taste`, `broken_runs`, `brand_turns` and `line_sheets`. It is cut for `c8930fef`. Apply it from the top of the repository with `patch -p1`. It has the tests, the data card and the four switches in `REBUILT`, and one new observed table, `passed_over`, which no export has. It changes `core/`: a shopper can now miss a shoe that is there.

`closings-runtime.diff` is cut for `9aaab91c` and has two things. Apply it with `git apply --3way`.

1. **The founders' smallest and largest shop go by what shops really sell** (`is_left_out(..., sells=)` in `shop_limits.py`) when `fits_its_sales` is on. Without that setting nothing changes. About one shop in eight of a rebuilt run becomes another shop.
2. **`owner_leaves`** ([OWNER-LEAVES.md](../OWNER-LEAVES.md)), off by default and **not** in `REBUILT`: another lane judges it first.

`plans-runtime.diff` is cut for `4ee5374e`. Besides one sign in `owner_leaves`, so that an evening that was missed is made up for (the checker's point, nothing changes today), it has one thing: `plans_by_sales` ([ONE-PLAN.md](../ONE-PLAN.md)), off by default and not in `REBUILT`. Apply it with `git apply --3way`. The fingerprint `eb5db267` holds with it.

`pay-by-books-runtime.diff` is cut for `5b084950` and has one thing: `pay_by_books` ([PAY-BY-BOOKS.md](../PAY-BY-BOOKS.md)), off by default and not in `REBUILT`. It needs `world/pay_by_books.py` and the changed `world/owner_pay.py` of the same commit. Apply it with `git apply --3way`. The fingerprint `eb5db267` holds with it.

`buying-budget-trial.diff` is the trial of [BUYING-BUDGET.md](../BUYING-BUDGET.md), on `5b084950`. **Do not merge it.** It made small shops starve.

`slow-shoes-runtime.diff` is cut for `f47cbbab` of `ishnoor/gaps-prices` and has one thing: `slow_shoes` ([SLOW-SHOES.md](../SLOW-SHOES.md)), off by default and not in `REBUILT`. It needs `world/slow_shoes.py` of the same commit. Apply it with `git apply --3way`. The fingerprint `eb5db267` holds with it.

`leaves-gaps-trial.diff` is the trial of [LEAVES-GAPS.md](../LEAVES-GAPS.md), on `afa77fd4` of `ishnoor/gaps-prices`. **Do not merge it.** It does nothing.

`hopes-in-sales-runtime.diff` connects [HOPES-IN-SALES.md](../HOPES-IN-SALES.md), on `aa33f17b` of `ishnoor/gaps-prices`. The module and its own test are on `cloud/three-small-rules` already, so merge that branch first.

`stocks-as-meant-runtime.diff` connects [STOCKS-AS-MEANT.md](../STOCKS-AS-MEANT.md), on `aa33f17b` of `ishnoor/gaps-prices`. The module, the argument in `catalog.py` and their test are on `cloud/three-small-rules` already, so merge that branch first.

`stocks-and-hopes-after-year-memory.diff` is `stocks-as-meant-runtime.diff` and `hopes-in-sales-runtime.diff` in one, for a tree that has World lane's `year-memory-runtime.diff` already. Use this one **or** the two. The two do not fit on top of each other without a hand, because all three add a name to the same lists.
