# The sizes in which shoes and clothes really come

31 December 2026, world lane. Off by default and **not wired**. WP-07 and issue C15 of the realism rebuild. The rule is `simulate/world/size_runs.py`, with small additions in `catalog.py`, `choice.py` and `lifecycle.py`.

## What was wrong

A shoe came in seven whole sizes, 6 to 12, on one scale. Clothes came in five. In a third of the shops every size was wanted equally. No shop is like that. So each size sold more often than in life, a broken run was milder,
and what was left over did not lie in the end sizes. The second of the three outside audits calls it a finding of the highest rank (F-1).

## What the rule does

- **A style is for men, women or children** and has the sizes of that run: men's 7 to 14, women's 5 to 11, children's 11 to 3, with half sizes. Clothes have S to XXL for men and XS to XL for women.
- **A shop sells for some of them.** Most shoe shops for men and women, some for children too, some for one of them only. The styles fall on the runs as the shop's trade does, and each run has at least one.
- **The middle sells most, the ends least, in every shop.** How steeply, and where the middle lies, differs by shop.
- **One style in five comes in whole sizes only.** Whoever wears a 9½ does not ask for it.
- **One shoe shop in four carries wide fits** for some of its styles, never for children.
- **The owner is a little wrong about their sizes when they open.** In each run their middle lies a little off, the same for all styles.
- **A shop opens with as many pairs as before.** Where it has one of each size, it has the seven (clothes: five) that the owner thinks sell best. The others are in the catalog, and the shelf has them if the owner buys them.

What stays: how many people come and buy, a style that runs small or large, the next size that some take instead.

**Who sees what.** The sizes and the run of a style are in the store's own catalog, as part of the size: `mens-9.5`, `womens-8-wide`. How many shoppers want each is hidden.

## How it is built

All sizes of a shop make one long list, one run after the other, **with an empty place between two runs** that nobody wants. So whatever finds a size by its place goes on as before, and the size after a men's 14 is no women's 5.
`in_its_run` says where a size stands in its own run, from the list alone.

## The assumptions

Every number is **our assumption**. None was measured in a store, and none is fitted to anything.

| Number | Value | Why |
| --- | --- | --- |
| Sizes of a run | see above | How the trade in North America labels them, from general knowledge. Real brands differ at the ends |
| The middle size | men's 10, women's 8, children's 13½, up to 1½ to 2 places off by shop. Clothes: L and M | General knowledge, not looked up |
| So far from the middle a size is wanted half as much | 2½ to 4 places for shoes, 1.1 to 1.8 for clothes | The two best shoe sizes then take about 31 of 100, and never less than 25 |
| A half size beside the whole ones around it | 0.6 to 1 times | Many people round to a whole size |
| For whom a shoe shop sells | men and women 45 of 100, with children 20, women only 20, men only 10, children only 5 | A guess |
| For whom a clothes shop sells | men and women 45, women only 40, men only 15 | A guess |
| Styles in whole sizes only | 20 of 100 | Boots, slides and sandals of some brands |
| Shoe shops with wide fits, styles in them, shoppers who need them | 25 of 100, 20 to 60, 10 to 30 | A guess |
| How far off the owner's middle is | about 1.2 places | About as wrong as today's owner |

**Questions for a shop owner:** how many different sizes does one of your usual styles come in, half sizes and widths counted? Of 10 pairs of a style, how many are in its two best sizes?

## What the runtime has to change to switch it on

1. A setting in `WorldOptions`, for instance `size_runs`, off by default.
2. `_profile`: `with_size_runs(seed, store)` around what `business` gives.
3. `_range_rule`: `own_sizes=True` among what `catalog` is told, and the same for `sized_range` in `_range_settings`.
4. For the manifest, as hidden truth: `asdict(size_runs(seed, store))`.
5. **To look at:** `brand_has` (`seasonal_sells_out`, off) finds the core sizes in the middle of all sizes of a shoe. For a style with a wide fit that is the seam between the two widths. It should ask `in_its_run`.
