# When a shoe is marked down, and what follows

Without this setting more than half of the shelf is on sale on an ordinary day. We looked for the reason and found three:

- **Owners look at the sizes one by one.** A shoe with enough quiet sizes is marked down, also when it sold a pair in another size this
  week. In 12 stores over a year (three of each of seeds 42, 7, 11 and 23, computed once) 33% of the shoes that were marked down had
  sold a pair within the days that this owner waits, and 17% within the last week.
- **A shoe is marked down once,** by one amount. If that does not help, nothing more happens.
- **It is refilled meanwhile,** and the markdown ends only when the last pair is gone. So it can last for ever.

With this setting owners do as many shops do. The code is `world/markdown_steps.py`, used by `plan` in `buying.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. Ishnoor is asked how much of a shop
is on sale on an ordinary day, and whether a shoe ever goes back to the full price.

**It is off by default.** Nothing changes until a caller sets `Buyer.markdown_steps`. It needs [`style_markdowns`](STYLE-MARKDOWNS.md).

## What an owner draws

| What | Today | Range | Drawn |
| --- | --- | --- | --- |
| Asks when the shoe last sold, and not when each size did (`by_shoe`) | Nobody | 8 owners in 10 | |
| Takes more off when it still does not sell | Nobody | 3 owners in 4 | |
| After how many days without a sale at the lower price (`again_after_days`) | | 14 to 60 | Evenly |
| How much more each time (`step_bps`) | | 10 to 30% of the full price | Evenly |
| The most that is ever off (`deepest_bps`) | | 40 to 80% | Evenly. A first markdown can be deeper than that, and then stays |
| What happens to refills of a shoe on sale (`refills`) | It is refilled | **50%** order no more of it until the marked-down pairs are gone. **30%** go on as today. **20%** refill it, and put it back to the full price when a box brings at least half of the sizes that are there | |

**After how many days a shoe is first marked down (20 to 180) and by how much are not changed.** Both founders asked for that.

## What the owner does

1. **A shoe is quiet when none of its sizes sold for that long,** also not a size that is sold out by now. The two owners in ten who look at
   sizes do as before.
2. **They look at a shoe on the evenings they look at it anyway,** and skip some, as before.
3. **After each change of the price tag the count begins again.** A lower price gets its time to work, and a shoe that is back at the full
   price gets the days that a new one gets.
4. **More comes off every size that is marked down,** by the same.
5. **One pair of one size puts no shoe back to the full price.** It gets the tag of the others. At first any box did that, and in one small
   store the tags went back 208 times in a year (the integrator counted it).
   In the 11 stores of 48 whose owners do this (stores 0 to 11 of seeds 42, 7, 11 and 23, 480 days, computed once) it was 1,035 times and is
   now 198, and at most twice for one shoe where it was seven times. They sell more on sale for it, and their sales are 1.7% lower.
   **Ishnoor, 29 December: a shoe never goes back to the full price at the end of its season.** Counted in 32 stores (computed once): 92 shoes went back, 27 of them everyday ones.
   49 were seasonal with their season over, and every one of those got the boxes for its next season, 6 to 18 days before it began. 16 were in their season, five of them in its last
   three weeks. So nothing was changed.
6. **Who orders no more of a shoe on sale** orders it again when it is gone, at the full price, like anything that is out of stock. A
   first buy and the buy for a season (`core_styles`) are made all the same.

## One trial

8 stores of each of the seeds 42, 7, 11 and 23 for 480 days from 5 January 2026, with every setting that was wired at `980bd26` but
`one_back`, `pays_by_record` and `patient_shoppers`, so with `core_styles`. A changed copy of the runtime did what the last section asks
for. Computed once, by the session that built this.

| 32 stores | Without | With |
| --- | ---: | ---: |
| Units on the shelf that are on sale, average store, from day 85 on, looked at once a week | 47% | **41%** |
| The lowest and the highest store | 10% and 91% | 10% and 83% |
| How much is off, on average | 30% | 42% |
| Units sold at a reduced price, campaigns too | 27.5% | 22.8% |
| What shoppers paid, of the list price | 93.3% | 93.2% |
| Units sold | 410,005 | 408,080 |
| Sales | $43.4M | $43.2M |
| First choices missed, average store | 30.5% | 30.6% |
| Closed for good | 2 | 2 |

- **Less is on sale, and what is on sale is cheaper.** Money and shoppers hardly notice.
- **Looking at the shoe is what does it.** In 12 of these stores, on slightly older code and without it, deeper markdowns and the rule about
  refills alone took the share from 50% to 48% only, and 33.6% of first choices were missed and not 31.4%.
- **Two shoes in five are still on sale.** Those truly did not sell for as long as their owner waits. Whether that is right is for owners
  to say, and we turned no number to move it.

## What the runtime has to change to switch it on

**All of it is wired** (29 December 2026), but for the list of dice. The setting is still off by default. The names are those of
`assembly_back_office.py`, and the tests are in `tests/integration/test_sim_world_markdown_steps.py`.

1. **The setting `markdown_steps`** is in `WorldOptions` (`assembly.py`), with `--markdown-steps` on the command line. Without
   `style_markdowns`, without an owner or with `markdowns` off it does nothing and is not refused, like `style_markdowns` itself.
2. **The owner.** `__post_init__` puts `markdown_steps(seed, store_id)` on the policy, beside `style_markdowns`.
3. **The day of each price tag.** `_mark_down` is the one place where `_marked_down` changes. It notes in `_tag_changed` the evening on
   which a tag was changed: new, deeper, gone with the last pair, back to the full price or ended by a new season. `_line` passes
   `tag_days`, the days since then, or None. The new price is there from the next morning on, so the evening after that it is 1.
4. **What came in.** `_typed_in` reads the deliveries that were typed in today, and `_line` passes `came_in=True` for those with at least
   one unit. There is a review every evening, so today is all the time since the last one. A box that nobody entered puts no shoe back.
5. **`Plan.full_price`.** `_review` takes these variants out before the discounts of the evening are added. The price is back on the next
   morning, and `price_changes` shows it.
6. **Cartons.** Nothing was built. A carton can bring a size that nobody ordered, also of a shoe that is to run out. That is as in life.
7. **The manifest.** `_followed` writes `resolved["markdown_steps"]` with the five parts of the draw. A part that can do nothing is None:
   the step and the deepest for who never takes more off, and "runs out" under a simple buying rule. Hidden truth, never a feature.
8. **Papers.** The data card has its rows. **Still to do, by the audit lane:** the dice in `simulate/audit/dice.py`, `markdown-steps-v1/`.

**A simple buying rule refills in its own way,** also a shoe that its owner would let run out. The rest of the setting works under it. Two
buying rules never had the same prices, because a markdown follows from what was sold, and now one also ends when a box comes. The same
people walk in all the same, so the policy table (`decision_table.py`) still compares such runs.

## What it does not do

- **No rack of odd sizes.** A shoe with one pair left waits as long for its markdown as a full one.
- **No calendar.** Nobody marks down more in January because it is January.
- **What is on sale is not cleared sooner.** That is for [`level_shelves`](LEVEL-SHELVES.md).
- **An owner who sizes a refill does not think of the lower price.** What sold fast on sale is refilled as if it sold like that at the full
  price. With `careful_refills` the limit of that setting holds.
