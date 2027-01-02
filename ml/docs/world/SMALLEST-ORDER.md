# A brand's smallest order

Without this a brand sends one pair of one size whenever somebody asks. One order in three is then smaller than the brand would take.

**The founders' answer (Ishnoor, 29 December, for both founders):** most brands have a smallest order. Small brands want 100 to 150 dollars, others something like 500 an order. Established ones want 6 to 12 pairs a style, larger ones 24 to 36, and for clothes it is 5 to 24 pieces or more.

**The setting is `smallest_order`, off by default and on in `REBUILT`.** The code is `world/smallest_order.py`.

## How it works

- **A brand has a smallest sum for an order, or none.** It is the same for all its shops.
- **Some brands also want so many pairs of a new style.** A refill needs no number of pairs.
- **An owner who needs less than that fills the order up** with what sells of that brand and will run out first. They add no more than they think is right: what the shop sells of the brand in some weeks, or a share of what they need, whichever is more.
- **Nothing that they fill up with may then last for longer than those same weeks,** with what is there already (mended on 2 January 2027, see below).
- **If that is not enough, the whole order waits** for another evening. By then more is needed, and the order is large enough by itself.
- **A new style that is too small an order for the brand** stays away, and the rest of the order goes without it.

| What | Range | Why this range |
| --- | --- | --- |
| Brands that send any order (`NO_SUM`) | 20 of 100 | "Most brands have one" |
| The smallest sum of the others (`SUM_DOLLARS`) | 100 to 1,000 dollars, half of them under 320 | The founders' 100 to 150 and 500, and some above |
| Brands that want no number of a new style (`NO_PAIRS`) | 50 of 100 | The founders say "or", so not every brand has both |
| Pairs of a new style (`PAIRS`) | 6 to 12. At one brand in five 24 to 36 | The founders. How many brands are large is ours |
| Pieces of a new style of clothes (`PIECES`) | 5 to 24 | The founders |
| What an owner adds at most (`WEEKS`, `SHARE`) | 4 to 26 weeks of the brand's sales, or 0 to 100% of what they need | Our assumption |

## What it does

32 stores (seeds 42, 7, 11 and 23, 480 days), with all that was wired at `1e40364`, computed once.

| | Without | The sum only | Both |
| --- | ---: | ---: | ---: |
| Orders, by brand and evening | 14,896 | 13,236 | **13,045** |
| The middle order, dollars | 479 | 718 | **754** |
| Orders below what the brand wants | 33 of 100 | 0 | **0** |
| New styles that never came to the shop, of 3,173 | 238 | 273 | **376** |
| First choices missed, average store | 35.4% | 34.3% | **34.5%** |
| Units sold | 469,404 | 477,351 | **477,144** |
| Shops that close | 3 | 3 | **2** |

- **On average it costs no sales.** Owners who fill an order up get sizes that would have run out a little later.
- **For some quiet shops it is bad:** the worst sells 23 of 100 fewer pairs, and the next ones 12 and 9. The worst one has 26 brands and sells four pairs a day. One shop moves a lot from any change, so read the direction and not the number.
- **More new styles stay away,** 376 and not 238. Most of that is the number of pairs a style, which is too much for a small shop.
- **My first try was worse, and I changed it.** There the owner could only take more of the sizes they were ordering already. In the one store I tried it on, sales fell by a quarter. No owner fills an order up like that.

**Two things were decided after this count** (29 December, 21:37 IST, on a question of the integrator). My trial let an owner fill an order up with seasonal shoes they do not buy again, and every new size counted for the pairs of its style anew. Both are mended below. The integrator tried the first on 8 stores: 35.3% missed and not 34.5%, and 36.9% without the setting.

## The mend of 2 January 2027: an owner does not fill up again with what they have plenty of

**The fault.** An owner adds at most what the brand sells in so many weeks. The rule asked that of each order and never looked at what was there from the last time. An owner who lacked one pair of a brand every few days filled up every time. One shop did so 294 times in a year. In the three shops where it mattered most, 39 to 58 of 100 added pairs brought a size above the owner's own limit.

**The mend needs no new number.** The same weeks are now also the most that a size may last for once it is filled up. When nothing fits any more, the order waits.

A year, each shop against itself, `5b084950` with every rule of `REBUILT`, computed once. In brackets is where the middle shop lands in 90 of 100 draws of shops.

| | The three shops it was found in | 18 other shops that stayed open |
| --- | ---: | ---: |
| Stock after a year | -16% (-20 to -15) | **-4% (-6 to -1)** |
| Pairs bought | -12% (-14 to -9) | -2% (-4 to -1) |
| Pairs sold | -1% (-4 to +0) | **-0.3% (-1.4 to 0)** |
| Part of the wishes met | -2% (-4 to -1) | -0.2% (-1.7 to 0) |
| Shops that close, without and with it | 0 and 0 | 2 and 2, of 20 |

- **It costs some sales.** More orders wait now: twice as many sizes are put off. The worst of the 18 sells 12% less, and the best 6% more.
- **It is a small part of the overbuying.** In the 18 shops the stock after a year is 1.28 times the first, and it was 1.35.

## What the runtime has to change to switch it on

1. **`WorldOptions.smallest_order`,** off by default. `resolved["smallest_order"]` holds `smallest_order(seed, supplier_id, shoes=segment != "apparel")` of each brand and `takes_more(seed, store_id)`. The first is on the brand's price list, so the owner knows it. The second is hidden.
2. **In `_review`, after `_decide` and before cartons are looked at:** `large_enough(...)` with `decided.orders`, and `decided.remaining_cents` as `free_cents`. `new` are the lines with an `announced_launch` of a style **of which no size was ordered yet**. Once some of it is ordered, the rest is a refill for the brand, or a last size could never come.
3. **`sells`** are tonight's lines that are on sale and that **this owner buys again** (a core style, or a seasonal one that sells so fast that they refill it now), not dropped, not marked down and not out of season: `a_week` is `7 * sold_28d / exposure_days`, `there` is `recorded + on_order`.
4. **What comes back** replaces `orders`, and `remaining_cents` goes by what the orders cost now. What was left goes into a hidden table of its own (`orders_too_small`, with the reason) and not to `deferred`, which means that there was no money. It leaves `trimmed`.
5. **Dice:** `smallest-order-v1/` (shared by a brand's shops on purpose) and `takes-more-v1/`.

In my trial the change was made around `_decide`, in the same way.

## What it does not do

- **No larger first order.** The founders say that a brand often wants more of a new customer, 250 dollars and 150 after that. Which brands are new to a shop is nowhere in the world.
- **No shop drops a brand** because it wants too much, or chooses its brands by that.
- **No fee for a small order,** as some brands ask instead.
- **Only brands and cartons of the world's own.** An order that is swapped for a carton afterwards is not looked at again.
