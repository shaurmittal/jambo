# One box and not two

Without this every owner rounds up. A shop that expects to sell 14 pairs of a size, with 12 in the box, buys 24.

**Decided by both founders (29 December): one box.** Two are rare, and only for an everyday shoe that sells in any month.

**The setting is `nearest_box`, off by default and not wired yet.** The code is `world/nearest_box.py`, used by `world/buying.py`.

## How it works

- **A first buy goes to the nearest number of boxes, and is one at least.** With 12 in the box, 1 to 17 pairs are one box, and 18 to 29 are two.
- **For an everyday shoe an owner now and then takes one more,** as every owner does today. Each owner has a share of their own, 0 to 20 of 100 such shoes (`ONE_MORE`, our assumption). It is the same for all sizes of a shoe.
- **A shoe that comes back for its next season** goes to the nearest box too. With some left, a small rest is let go: 14 expected and 9 there buys nothing.
- **A refill is as before.** It rounds up to a box.

**Not answered by the founders:** whether an owner buys a size of which they expect to sell a third of a pair. Here they still buy one box, as before.

## What it does

32 stores (seeds 42, 7, 11 and 23), 480 days, with `smallest_shop` and `largest_shop` on in both columns. Computed once, with a changed copy of the runtime.

| | Always up | `nearest_box` |
| --- | ---: | ---: |
| Paid for goods, US dollars | 16.9 million | **15.5 million** |
| Units sold | 504,107 | **495,547** |
| First choices missed, average store | 26.4% | **28.0%** |
| Stores that miss over 30% | 8 | **11** |
| Shops that lose money / close | 11 / 2 | **11 / 2** |

- **8% less is bought and 2% less is sold.** The rest is stock that would have been left over.
- **What gets worse:** 23 of 32 stores miss at least a point more. In life too, one box is gone sooner than two.
- **On the old mix of shops** the rounding alone gave the same picture ([FAIR-BELIEFS.md](FAIR-BELIEFS.md)): 64 and not 59 of 100 units bought for a season were sold in it.

## What the runtime has to change to switch it on

1. **`WorldOptions.nearest_box`,** off by default.
2. **When the buyer is made:** `replace(policy, nearest_box=one_more_share(seed, store_id))`. Off, it is `None`.
3. **`resolved["nearest_box"]`** holds the share. It is as hidden as the other habits.
4. **Dice:** `nearest-box-v1/` and `nearest-box-item-v1/`.
