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

A first trial of the rounding alone, on 31 stores with the old mix of shops ([FAIR-BELIEFS.md](FAIR-BELIEFS.md)): 11% fewer units ordered for a season, 64 and not 59 of 100 of them sold in it, and 27.4 and not 26.0 of 100 first choices missed. The trial with the
new mix of shops is running.

## What the runtime has to change to switch it on

1. **`WorldOptions.nearest_box`,** off by default.
2. **When the buyer is made:** `replace(policy, nearest_box=one_more_share(seed, store_id))`. Off, it is `None`.
3. **`resolved["nearest_box"]`** holds the share. It is as hidden as the other habits.
4. **Dice:** `nearest-box-v1/` and `nearest-box-item-v1/`.
