# An owner who sees the seasons coming

With a [calendar](CALENDAR.md) December brings more visitors than October, and January fewer. The owner
did not know that. They ordered as if every coming month would be like the last four weeks. So shelves
ran empty before Christmas, and in January the owner still ordered at the pace of December. With this
setting each owner has a view of their own store's seasons. Some see them well, some badly and some not
at all. The code is `world/season_view.py`, used by `merchant.py` and `buying.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset.

**It is off by default.** Nothing changes until a caller sets `Buyer.seasons`.
`tests/world/test_owner_golden.py` and `test_plan_golden.py` hold hashes of the owner's answers from the
code before the change.

```python
from dataclasses import replace

from jambo_ml.simulate.world.season_view import season_view

view = season_view(seed, store, calendar)  # hidden: only for the private manifest
policy = replace(policy, seasons=view)
```

## What an owner knows

The dates are public, so an owner has them right. How strongly a store feels a season is hidden truth,
and no owner is ever given it. For each season an owner has a guess of their own, drawn like the
strength of any store of the same country and trade. What they believe lies between that guess and the
truth, on a log scale.

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Sees no season coming (no view) | Every owner | 30% of owners | Per store | Enough of them that a model meets both kinds |
| How well the others see (`sight`) | - | 0 to 0.9 | Evenly | From a guess that fits any such store to a good view. Nobody is always right. The same range as the eye for styles |
| Their guess for each season | - | The range of that season in `CALENDAR.md` | By ratio | An owner who does not know their own store has heard how it goes in others |
| Their guess when the run-up to Christmas begins | - | 24 to 47 days before | Evenly | The same as in the calendar |

A bad view goes both ways. An owner may miss a strong Christmas, and may stock up for one that never
comes: one store in five does not feel a given season, and its owner is not told.

## What an owner does with it

One number: how busy the days to buy for will be, in percent of the days the owner looked back on
(`SeasonView.percent`). The days to buy for are the wait and the days until the next review, as always.
The days seen are those the sales come from, so an item that came back a week ago is compared with that
week.

- **A refill** is sized by the recent sales times that number. On 1 December the days ahead are busier
  than the days seen, so the owner buys more. A few days before Christmas they are quieter, so the owner
  buys little or nothing.
- **A first buy by sales** (`first_buy_by_sales`) is sized for the days after its launch, by the same
  number. The usual first buy, a number of packs, follows no season.
- **Nothing else moves.** Packs, minimums, the money kept back, the order in which money is handed out
  and the owner's own hand work as before. An owner who sees December coming and has no money still
  cannot buy.
- **Whole percents.** So that the last digit of a computer's sum never decides an order, and the same
  run comes out on every machine.

## One trial in the real runtime

The real runtime ran 32 stores of each of the seeds 42, 7, 11 and 23 for 270 days from 6 July 2026, with
the thirteen settings proposed for training, `collections`, all the habits, the calendar and first buys
by sales. The runtime was `ishnoor/wire-codex` at `a5aa66a`. The calendar, the first buys and the view
were patched in memory, and nothing of that script is kept. "The truth" is an owner who was given the
real strengths. No store can have that owner. It shows how much there is to gain. All 384 runs of a store
reconciled. Computed once.

| First choice not met | No view | Views as drawn | The truth |
| --- | ---: | ---: | ---: |
| 28 September to 1 November | 10.4% | 10.5% | 10.6% |
| Week of Black Friday | 16.2% | 15.2% | 13.2% |
| 30 November to 27 December | 23.0% | 18.8% | 14.1% |
| 11 January to 28 February | 7.9% | 9.1% | 9.5% |
| All 270 days | 16.6% | 15.8% | 15.0% |
| Shoppers who left with nothing, all days | 11.7% | 11.0% | 10.5% |
| Stock at cost, week of 24 December, all stores | $17.0M | $17.6M | $17.7M |
| The same, week of 31 January | $19.0M | $18.6M | $17.7M |

- **Shelves are fuller before Christmas.** Of 127 stores with at least 20 requests in those four weeks, 71
  miss fewer and 8 miss more. The others are mostly the owners without a view.
- **They are a little emptier in January and February.** 24 stores miss fewer and 48 more. The owner holds
  back for a quiet winter, and with the truth it is the same. Part of the stock that was ordered at
  December's pace used to serve those weeks.
- **It costs nothing overall.** Money after bills plus stock at cost is higher in 66 stores and lower in 21.
- **About half of the gain is left on the table,** by the 30% who see nothing and by views that are wrong.

## What the runtime has to change to switch it on

**Done on 28 Dec 2026** as the setting `season_view`. The list is kept as the record.

1. **A setting in `WorldOptions`,** off by default, for example `season_view`. It means nothing without
   `store_calendar` and an owner at work, so it is best refused without the calendar.
2. **The view.** In `world_store`, `season_view(seed, store, calendar)` with the same calendar that the
   shoppers get. It is `None` for an owner who sees nothing coming.
3. **The owner.** Give it to `WorldBackOffice` as a field, and set `seasons=view` on the policy with
   `replace`, in `__post_init__`. A run starts with a fresh copy of the owner, and a policy changed later
   is lost. `plan` needs no new argument. The policy that is given to `plan` a second time under a
   simple buying rule keeps the view by itself. The refills of a simple rule follow no season.
4. **The manifest.** Write `resolved["season_view"]`: `None`, or the `sight` and the five strengths and
   `christmas_days` of `believed`. It is hidden truth and never a feature.
5. **Papers and tests.** The data card needs a row, the checks lane has to know the name, and
   `FOR_TRAINING` in `simulate/audit/dice.py` needs it for the check of shared dice.

## What it does not do

- **An owner does not get better.** A view stays the same for the whole run, also after the owner has
  seen a Christmas. In a run of one year that hardly matters. In a longer one an owner should learn.
- **Nobody buys months ahead.** Many shops order for Christmas in summer. Here an owner buys when the days
  until the next delivery reach into the season, so with a slow supplier earlier than with a fast one.
- **The yearly wave of the traffic is not in the view,** nor are the weekday pattern, the closed days,
  the good and bad months or the weather. Summer and winter surprise every owner as before.
- **No season changes what is bought.** The owner buys more of everything that sells, as the shoppers do.
- **No markdown clears what is left in January.** An item is marked down when it has not sold for a while,
  as before.
