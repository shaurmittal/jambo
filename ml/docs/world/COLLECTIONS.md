# New styles through the year

Without this setting every style of a store is on sale by day 60 of a run, and stays for good. With
`collections` (`--collections`, off by default) new styles arrive through the year. The code is in
`world/collections.py`, and `catalog(..., days=..., collections=True)` adds the styles.

**Every range here is our own assumption. None comes from a real store.**

## What a store draws

Once, from random streams of its own, so no other draw of the store moves.

| What | Range |
| --- | --- |
| Collections a year | 0 (20% of stores), 1 (20%), 2 (25%), 4 (20%) or 6 (15%). A store with 0 never renews its range |
| Share of the range that is new in a year | 10% to 80% of the opening number of styles, spread over the year's collections as evenly as whole styles allow |
| The day of the year its calendar starts from | 1 to 365. The other collections follow at even steps |
| How long before a collection the store hears of it | 30 to 120 days |

- **The days are dates of the year,** not days of the run. A run of two years has them on the same dates in both.
- **None comes in a run's first 60 days.** The opening range has launches of its own then. So a run of 365 days misses the collections of those 60 days.
- **A new style is drawn like any other:** its supplier, cost, price, colours, sizes and how wanted it is. All its colours launch on the day of the collection, and it opens with no stock.
- **The opening range stays as it is,** row for row, and so does what the store opens with in the bank and the size of its suppliers' packs.

## When the store knows

A new style is in the store's `catalog` table from the day the store hears of it, at the opening. When
the store is closed that day, it is there from the next opening. Before that no table mentions it and
the owner does nothing about it. From then on it is a planned launch like those of the first 60 days.
A collection the store heard of before the run is on the first list.

**A run has every collection that the store hears of by its last day,** also one that launches after
it. Such a style is in the `catalog` table with its launch day still to come. The owner may already
have ordered it, and nobody can buy it yet. A collection the store hears of later is not in the run at
all. So a run is the beginning of any longer run of the same seed, stores, settings and first day.

It has no row in `opening_stock`, because it was not there at the opening. The store's habit is hidden.
It is only in the manifest, under `resolved.collections`:

| Field | What it says |
| --- | --- |
| `rule` | What the store drew |
| `arrival_days` | The launch day of each collection listed in the run that brings at least one style. A day after the run's last day is a collection that is announced and not on sale yet |
| `styles_added` | The styles of all of those together, on sale or not |

`resolved.styles` is still the number of styles of the opening range. The two together are the number
of styles in the store's `catalog` table.

## What it does not do

- **It drops nothing.** The range only grows, unless owners [drop slow items](RANGE-DROPS.md), a setting of its own.
- **No supplier discontinues a style** without [`supplier_stock`](SUPPLIER-STOCK.md).
- **No size or colour is added later** to a style the store has.
