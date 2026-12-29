# A belief that is told against the average shoe

An owner who believes in a new shoe buys more of it. The belief is a number, and 1 is the *middle* shoe of the range. The buy it is multiplied with goes by what the
store sells of a size, and that is an *average*. A few hits lift the average far above the middle. So the hits count twice, and an owner buys too much of nearly everything.

**It is a fault and not a habit.** For a shoe that comes back the runtime puts it right already: what an owner remembers of a last season is told against the average of the
range (`_remember_last_season`). For a new shoe nobody did, and [CATALOG-HABITS.md](CATALOG-HABITS.md) says that "the two together lean to buying more".

**It is off by default,** so that no old run changes. The setting is `fair_beliefs`. The code is `Buyer.average_belief` and `Buyer.average_times` in `world/buying.py`. No new number is
drawn and none is assumed.

## How it works

1. **On the first day** the owner's beliefs in the range they have are each turned into what they do to a buy: the belief to the power of `belief_pull`, and at most 6. The average of those is
   `average_belief`.
2. **A buy that goes by the store's sales** is multiplied with what the belief does, over that average. That is a first buy, and the buy for a season of a shoe whose last season nobody saw.
3. **A buy that does not go by sales stays as it is.** While nothing tells what sells, the owner buys the usual packs, and those are for the middle shoe.
4. **A shoe that comes back** goes by what the owner remembers of its last season, and that is told against the average already. So it is not put right twice.
5. **An owner without an opinion of a shoe** takes it for the average one, as before.

## One trial

8 stores of each of the seeds 42, 7, 11 and 23 for 480 days from 5 January 2026, at `70305e3`, with every wired setting on but `one_back`, `cuts_hours`, `exchanges` and `supplier_stock`. A script
outside the repository did what the last section asks for. Computed once, by the session that built this.

| 32 stores | Without | With |
| --- | ---: | ---: |
| Units ordered for a season, 31 stores (without store 7 of seed 23) | 27,879 | 26,319 |
| Of those sold in the season, middle store | 54% | 59% |
| First choices missed, by what was wanted, average store | 25.9% | 26.0% |
| Stores that miss over 30% | 7 | 8 |
| Stores that miss over 50% | 1 | 1 |
| Units sold | 422,565 | 422,395 |
| Units sold with money off, average store | 32.6% | 32.2% |
| Stock at the end, at cost | $7.77M | $7.69M |
| Stores that lose money | 14 | 15 |
| Closed for good | 3 | 2 |

- **It does little.** What an owner's belief is worth on average is 1.08 in the middle store, and 1.97 in the one where it is most. An owner with a poor eye hardly follows a belief, so there is
  little to put right. It is right and small.
- **My first guess was too high.** Sums on paper, with the sales held as they were, said that the middle store would order 1.45 pairs and not 1.78 for each pair sold. That compared the middle store
  of one column with that of another, and they are not the same store.
- **It does not explain what is left of a season's buy.** What does is in [WHY-MISSED.md](WHY-MISSED.md): packs that are always rounded up, and owners who cannot tell beforehand which shoe will sell.

## What the runtime has to change to switch it on

Nothing here is wired. The names are those of `assembly_back_office.py` at `70305e3`.

1. **A setting `fair_beliefs`** in `WorldOptions`, off by default. It means nothing without `catalog_habits` with an eye, so refuse it alone.
2. **In `_judge_the_styles`,** once the beliefs are there: `average_belief=self.policy.average_times(...)` on the policy, of the styles in their colours that launched by the first day, the same
   range as `range_then` in `_remember_last_season`. The policy needs its `belief_pull` before that.
3. **In `_look_back_on_seasons`,** where an item has no season to remember, `before` is what the owner believed. It is then compared with an average too, so it is divided by
   `self.policy.average_belief`.
4. **The manifest:** `resolved` with `average_belief`. It follows from hidden numbers, so it is hidden.
5. **Papers and the gate:** the data card's row on first buys, and the name in the gate's list. There are no new dice.

## What it does not do

- **The owner does not know better which shoe will sell.** Only the level is right.
- **Whole packs are rounded up as before.** That is a question for the founders: a shop thinks that it will sell 14 pairs of a size, and the box holds 12. One box or two? Tried
  outside the repository, on top of this setting: with rounding to the nearest pack (and at least one) the 31 stores order 23,428 units, 64% of them sell in the middle store, and 27.4% of first
  choices are missed and not 26.0%. So it leaves less on the shelf and lets more people go without.
- **The opening stock stays as it was.** There the units of a size are shared out by belief, so the level was never wrong.
