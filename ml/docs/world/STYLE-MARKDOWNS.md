# One markdown for the whole shoe

Without this setting an owner looks at every size alone. Size 8 can be 40% off while size 9 of the same
shoe keeps its price, because each size draws a discount of its own and one in four draws none. The audit
found it (row H3 of `docs/audit/FINDINGS.md`). A shop marks down the shoe. With this setting an owner
does too: a style in a colour gets one discount. The code is `world/style_markdowns.py`, used by `plan` in
`buying.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset.

**It is off by default.** Nothing changes until a caller sets `Buyer.style_markdowns`.
`tests/world/test_owner_golden.py` and `test_plan_golden.py` hold hashes of the owner's answers from the
code before the change.

## What a store draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| How many of the sizes in stock have to be quiet (`quiet_share`) | Each size decides for itself | 0.3 to 1 | Evenly | From an owner who acts when a few sizes are stuck to one who waits until the whole shoe is |
| Shoes reduced in every size (`whole_share`) | None | 0.5 to 1 | Evenly | In the others only the quiet sizes are reduced, all by the same. Some shops do that for the odd sizes that are left |

When a size counts as quiet, how deep the discount is and how many shoes keep their price are the
owner's as before (`markdown_after_days`, `markdown_bps` and `full_price_share` in
[OWNER-HABITS.md](OWNER-HABITS.md)). They are now drawn once for a shoe and not once for each size.

## What the owner does

- **They look at a shoe as often as at everything else** (`review_days`, `skip_probability`), on days of
  the shoe's own.
- **If enough of its sizes are quiet, the shoe is marked down.** A size that is out of stock has no say. A
  launch that has not begun is left alone.
- **A size that comes back into stock gets the tag of the others,** at once. The markdown of a shoe is
  over when no size of it is left.
- **A quiet size is still ordered** when the rule wants it. Before, a size was not ordered on the evening
  it was marked down.

## One trial in the real runtime

The real runtime ran 32 stores of each of the seeds 42, 7, 11 and 23 for a year from 5 January 2026, with
the thirteen settings proposed for training, `collections`, all the habits, the calendar, first buys by
sales, the season view and range drops. What is not wired yet was patched in memory, and nothing of that
script is kept. All 256 runs of a store reconciled. Computed once.

| | Each size alone | The whole shoe |
| --- | ---: | ---: |
| Two sizes of a shoe sold on one day, one of them reduced: how often the prices differ | 68.3% | 6.4% |
| The same per seed: 42, 7, 11, 23 | 68%, 63%, 72%, 73% | 3%, 8%, 8%, 9% |
| Sales at a reduced price | 16.1% | 16.9% |
| What shoppers paid, of the list price | 95.8% | 95.4% |
| First choice not met | 13.8% | 13.8% |
| Shoppers who left with nothing | 9.6% | 9.6% |
| Stock at the end, at cost, all stores | $16.9M | $16.9M |

- **It does what it is for, and moves little else.** After bills, 73 stores have more money and 53 less.
  All stores together have $0.3M less, of $82.8M.
- **6.4% is left on purpose.** Those are the shoes where only the quiet sizes are reduced.
- The reduced prices include campaigns, which are the same for every size of a shoe or for none.

## What the runtime has to change to switch it on

Nothing here is wired. The names are those of `assembly_back_office.py` at `9ee649e`.

1. **A setting in `WorldOptions`,** off by default: `style_markdowns`. It means nothing without an owner
   at work or with `markdowns` off.
2. **The owner.** In `WorldBackOffice.__post_init__` set `style_markdowns=style_markdowns(seed,
   store_id)` on the policy with `replace`. A run starts with a fresh copy of the owner, and a policy
   changed later is lost.
3. **The lines.** `_line` passes `marked_bps=self._marked_down.get(variant_id, 0)`. Without it a size that
   comes back keeps its full price, and nothing says so. `_review` clears markdowns that are over before
   it makes the lines, as today.
4. **The rest stays.** `Plan.discounts` holds what is new tonight, and `_review` adds it as it does now.
5. **The manifest.** `resolved["style_markdowns"]` with the two shares. Hidden truth, never a feature.
6. **Papers and tests.** The data card needs a row, the checks lane has to know the name, and
   `FOR_TRAINING` in `simulate/audit/dice.py` needs it.

## What it does not do

- **A shoe is marked down once.** No second and deeper markdown follows when the first does not help.
- **A marked-down shoe is still reordered,** as before. Many shops would let it run out. Such a shoe can
  keep its markdown for very long.
- **Two colours of one style are two shoes.** Each has its own discount.
- **No season and no price point.** A markdown does not come in January because it is January, and it does
  not end in .99.
