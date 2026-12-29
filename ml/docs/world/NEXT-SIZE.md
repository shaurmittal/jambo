# Shoppers who take the next size of the same shoe

Without this setting whoever takes something else takes another shoe in their own size. Nobody takes a size up or down. So a store that is
out of 9 sells no more of 10, and every pair of 10 that is sold went to somebody who came for 10. In a real shop the next size is the
first thing a seller offers. The code is `world/next_size.py`.

**Why it matters for Jambo.** Sales by size are what a store has to go by when it buys. If some of those who wanted 9 leave with 10, the
records say too little of 9 and too much of 10.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. The founders are asked: when a
size is gone, how many people of 10 take the next size of the same shoe?

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it.

## How it works

1. **Some shoppers would take the next size** of the shoe they came for. Each has one direction, up or down, and does not turn round.
2. **It comes before any other shoe.** They wanted this one.
3. **One step only, and only a size this shoe has in the shop.** Where a shoe goes from 8 to 10, whoever wears 8 or 10 has nothing beside them on that side.
4. **What they came for stays their first choice.** They were not given it, so it is a missed first choice as ever. The sale is of the size they took.
5. **Every kind of shopper does it,** also the "exact" one ([shopper types](SHOPPER-TYPES.md)), who wants this shoe and no other.

## What a store draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Who would take the next size (`takes_it`) | Nobody | 0 to 25% in a shoe store, 0 to 50% in a clothes store | Evenly | Our shoes come in whole sizes only, and few feet fit two of those. Many people wear both M and L |
| Of those, who goes a size up (`up`) | | 50 to 95% | Evenly | Too large can be worn with a thick sock or loosely. Too small hurts |

## One trial

8 stores of each of the seeds 42, 7, 11 and 23 for 480 days from 5 January 2026, at `f383d18`, with the settings of the trial in
[ON-THE-WALL.md](ON-THE-WALL.md) and without `on_the_wall`. A script outside the repository did what the last section asks for. Computed once, by
the session that built this.

| 32 stores | Without | With |
| --- | ---: | ---: |
| Sales of the next size | 0 | 7,320 (1.7% of all: 1.5% in 19 shoe stores, 2.8% in 13 clothes stores) |
| Left with nothing | 67,162 | 63,052 |
| Units sold | 414,189 | 419,835 (+1.4%) |
| Sales | $44.0M | $44.5M |
| First choices missed, average store | 29.7% | 29.5% |
| Closed for good | 3 | 2 |

- **It hardly moves the first choices missed,** and should not. Nobody finds their size more often.
- **In most stores sales change by less than 3%.** One gains 14%, of which the next size itself is only 0.8 points. It is a store near its
  end, and there a little more money at the right time changes a lot. That is one run of one store.

## What stays equal between two buying rules, and what does not

What everybody wants, and who would take the next size and which, are equal. Which size they leave with goes by the shelf, as for every
second choice. So the policy table can go on comparing buying rules with this setting on.

## What the runtime has to change to switch it on

**Wired on 29 December 2026,** as described here, but for the dice of point 9, which are the audit lane's. The names are those of `assembly.py` at `daae5f5`.

1. **A setting `next_size`** in `WorldOptions`, off by default. It needs no other setting.
2. **Once per store:** `next_size(seed, store)` and `sizes_beside(rows)`, with all rows of the store, also those of later collections.
3. **For each request that the demand source makes,** replace `alternatives` by the answer of `makes_do(...)`, with the id of the visit, its first
   choice and its alternatives. Nothing else changes. All sizes of a shoe come out on one day, so what it adds is always on offer.
4. **Before `on_the_wall`,** which leaves out what is not there. When a shoe is gone in every size, so is the next size.
5. **With `baskets`** the second wish goes through the same call with the same visit id, without `/2`. So one person has one direction for both things.
6. **With `patient_shoppers` and `comes_again`** a returning shopper is as before: the first asks for one thing only, and the second keeps the alternatives
   of the first request, the next size among them.
7. **Hidden truth.** The sale is a row like any other, and only `outcomes` says what they came for. `resolved["next_size"]` holds the two
   numbers of the draw. None of it is ever a feature.
8. **Counters that call every second choice "another style"** have to look at the size too. `truth.py` says "another variant", which stays right.
9. **Papers.** The data card, which says today that nobody takes half a size up, and the dice in `simulate/audit/dice.py`: `next-size-v1/` and
   `next-size-shopper-v1/`.

## What it does not do

- **No half sizes.** Our shoes go from 6 to 12 in whole steps. With half sizes far more people would take the next one.
- **It comes back no more often.** Somebody with the wrong size brings it back more easily than somebody with their own. Here the plan to return
  is made before the shopper knows what they get.
- **No shoe runs small or large.** That would send everybody a size up, also when their own is there.
- **The owner is not told.** Buying goes by what was sold in each size, as in life.
