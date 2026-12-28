# A careful or careless owner as a type

Every habit of an owner is drawn with dice of its own. So far no habit knew of another: an
owner who counts often was no more careful with orders, and one who never marks down was as
likely as anyone to cancel a late order. Real habits come in bundles. Our stores held mixtures
that hardly exist, and too few of the usual ones (`docs/realism/WEAKNESSES.md`, "Habits are
drawn apart from each other"). A model trained on them could learn that knowing one habit of a
store says nothing about the next.

With this setting each owner draws one hidden number, **how careful they are**, and the habits
that are the owner's own lean with it. The code is `world/owner_types.py`, and one line in each
of `habits.py`, `buying.py`, `late_orders.py`, `level_shelves.py`, `range_drops.py` and
`season_view.py`.

**It is off by default.** Nothing changes until a caller passes an owner's type to a draw
function. Without one, each function runs the code it ran before, and the tests that hold
today's draws (`tests/world/test_owner_golden.py`, `test_plan_golden.py`) pass unchanged.

**The runtime can switch it on** with `--owner-types` (since 29 December 2026). What the wiring
did is at the end.

## What it does and what it leaves alone

- **A habit keeps its range and its spread over the stores.** As many owners as before mark
  down after 30 days or after 150. Only which habits go together changes.
- **A store stays close to what it drew before.** The owner's type pulls on the store's own
  number for a habit and does not replace it.
- **The type is hidden truth,** like every habit. It is never in an observed table and never a
  feature. A model can only find it the way a person would, from what the store does.

## Every number here is our assumption

None was measured in a store, and none comes from a dataset.

- **One number per owner,** from a bell curve: 0 is the average owner, and two in three are
  between -1 and 1. It has dice of its own (`owner-types-v1/<seed>/<store>/careful`), so it
  moves no draw that exists.
- **The strength of the tie is 0.5** (`STRENGTH`). A leaning habit then goes with the owner's
  type with a correlation of about 0.5, and two leaning habits go together with about 0.25.
  Claude proposed it as a middle value: real owners are mixed, so the tie is far from total,
  and a tie much weaker than this would not show in a few hundred stores.
- **Which habits lean, and which way,** is the table below. Claude proposed it from what each
  habit's own document says it is. **Ishnoor has not been asked yet:** which habits does a
  careful owner really have together, and is "careful" one thing or two (with stock, with
  money)? His answer would check the table. It would not set it by a number from data.

| A careful owner | Habit | Where |
| --- | --- | --- |
| Sooner | Days without a sale before a markdown | `habits.py` |
| Less | Share of stale items left at full price | `habits.py` |
| More often | Decides about a campaign, reviews the orders, counts a quiet item, counts it again (`campaign_review_days`, `review_days`, `quiet_days`, `quiet_gaps_pct`, `quiet_least_days`, `recount_rest_days`) | `habits.py` |
| Fewer | Review evenings skipped, packs in a first buy | `habits.py` |
| More | The wait planned for, the safety margin, cash kept back | `habits.py` |
| More often | Orders exactly what the rule says | `habits.py` |
| More often | Cancels a late order at all | `late_orders.py` |
| More, sooner | Items that go for each one that arrives, days before leftovers are cleared | `level_shelves.py` |
| More, less | Items dropped for each arrival, how far their own liking counts against the sales | `range_drops.py` |
| More often | Sees a season coming at all | `season_view.py` |

**Left alone, because it is no matter of care:** how deep a discount is, how many days of sales
the owner looks back on, the number they like to round to, doubts about slow items, markdowns
by style, what a clearer pays, what the store opens with, the guesses about a season, and every
phase. **Left alone, because it is not the owner's:** rent and other costs, the shoppers
(demand habits, shopper types, lost shoppers, lasting loss) and the suppliers (their habits,
their credit, their cartons).

## One part of a two-part habit leans, never both

Some habits have a part that says whether and a part that says how much: an owner cancels late
orders or never does, and if they do, after so many days. The first version let both parts
lean. A test caught what that does: more of the owners who see a season are then careful, and
a careful owner's sight also leans up, so the owners who see a season saw it better on average
than today (0.48 against 0.44). That changes a habit's spread, which this setting must not do.

So only one part leans, and the other is drawn exactly as before:

| Habit | Leans | Drawn as before |
| --- | --- | --- |
| Changing orders by hand | Whether the owner follows the rule exactly | How many orders the others change |
| Late orders | Whether the owner ever cancels | How long those who cancel wait |
| Seasons | Whether the owner sees one coming | How well those who see it see it |
| Leftovers | How soon they are cleared | Whether the owner ever clears (one in ten never does, so how soon says more) |

## What was measured

At the level of the draws only, before the runtime could switch it on. The first 1,000
stores of each development seed. Each cell is seeds 42 / 7 / 11 / 23. "Goes with care" is the
correlation of the habit with the owner's hidden number. Computed once, on the commit that
added this document, on 29 December 2026.

| Habit | Average, off | Average, on | Goes with care, off | Goes with care, on |
| --- | --- | --- | --- | --- |
| Days before a markdown | 71.2 / 71.7 / 70.7 / 74.2 | 70.1 / 72.1 / 71.1 / 74.1 | +0.03 / -0.03 / -0.04 / +0.01 | -0.44 / -0.47 / -0.50 / -0.46 |
| Share left at full price | 0.250 / 0.248 / 0.250 / 0.241 | 0.247 / 0.248 / 0.249 / 0.243 | +0.00 / -0.03 / -0.05 / -0.02 | -0.49 / -0.49 / -0.52 / -0.50 |
| Days between campaign decisions | 30.3 / 30.6 / 29.8 / 30.0 | 29.9 / 30.5 / 29.7 / 29.9 | +0.01 / -0.01 / +0.04 / -0.01 | -0.48 / -0.47 / -0.49 / -0.49 |
| The wait planned for, percent | 134 / 136 / 134 / 135 | 135 / 135 / 134 / 135 | -0.02 / +0.05 / -0.01 / -0.02 | +0.47 / +0.52 / +0.47 / +0.46 |
| Safety margin, percent | 132 / 131 / 130 / 134 | 133 / 131 / 130 / 134 | +0.02 / +0.06 / -0.02 / -0.01 | +0.50 / +0.53 / +0.49 / +0.47 |
| Days before a quiet item is counted | 29.5 / 30.4 / 30.4 / 30.4 | 29.3 / 30.3 / 30.4 / 30.2 | -0.01 / -0.01 / -0.01 / -0.02 | -0.50 / -0.50 / -0.49 / -0.49 |
| Days before a recount | 29.2 / 30.0 / 29.9 / 29.6 | 29.1 / 30.1 / 29.9 / 29.8 | -0.03 / +0.00 / +0.02 / -0.01 | -0.50 / -0.49 / -0.47 / -0.48 |
| Orders exactly by the rule, share of owners | 0.284 / 0.259 / 0.244 / 0.257 | 0.271 / 0.254 / 0.260 / 0.255 | -0.02 / -0.01 / -0.03 / +0.02 | +0.32 / +0.37 / +0.38 / +0.35 |
| Share of orders changed by hand, all owners | 0.175 / 0.181 / 0.189 / 0.181 | 0.179 / 0.184 / 0.187 / 0.180 | -0.01 / -0.01 / +0.03 / +0.02 | -0.24 / -0.25 / -0.23 / -0.21 |
| Days between buying reviews | 6.30 / 6.42 / 6.43 / 5.98 | 6.12 / 6.43 / 6.38 / 6.08 | -0.02 / -0.02 / +0.02 / -0.02 | -0.46 / -0.45 / -0.44 / -0.48 |
| Review evenings skipped, share | 0.203 / 0.201 / 0.200 / 0.206 | 0.199 / 0.201 / 0.200 / 0.205 | +0.00 / +0.05 / +0.02 / -0.00 | -0.48 / -0.45 / -0.46 / -0.48 |
| Packs in a first buy | 2.65 / 2.54 / 2.57 / 2.64 | 2.60 / 2.53 / 2.58 / 2.63 | -0.00 / +0.04 / -0.02 / -0.05 | -0.45 / -0.41 / -0.47 / -0.47 |
| Cash kept back, hundredths of a percent | 2030 / 2040 / 2050 / 1960 | 2060 / 2030 / 2060 / 1970 | -0.03 / -0.09 / +0.05 / +0.02 | +0.45 / +0.40 / +0.50 / +0.47 |
| Never cancels a late order, share of owners | 0.314 / 0.321 / 0.313 / 0.374 | 0.304 / 0.311 / 0.324 / 0.346 | -0.00 / +0.03 / +0.02 / -0.00 | -0.37 / -0.33 / -0.38 / -0.38 |
| Items that go per arrival (`level_shelves`) | 0.753 / 0.742 / 0.754 / 0.766 | 0.758 / 0.747 / 0.759 / 0.757 | +0.05 / +0.02 / -0.06 / -0.01 | +0.43 / +0.41 / +0.41 / +0.44 |
| Days before leftovers are cleared | 79.7 / 83.5 / 83.2 / 82.8 | 79.6 / 83.0 / 82.4 / 82.4 | -0.02 / -0.02 / -0.01 / +0.03 | -0.49 / -0.48 / -0.50 / -0.47 |
| Items dropped per arrival (`range_drops`) | 0.488 / 0.479 / 0.509 / 0.480 | 0.507 / 0.480 / 0.502 / 0.494 | +0.03 / +0.01 / -0.03 / +0.00 | +0.40 / +0.45 / +0.42 / +0.47 |
| How far their own taste counts | 0.512 / 0.505 / 0.495 / 0.500 | 0.502 / 0.505 / 0.496 / 0.500 | -0.04 / -0.02 / -0.02 / -0.02 | -0.48 / -0.49 / -0.50 / -0.49 |
| Sees no season coming, share of owners | 0.293 / 0.291 / 0.310 / 0.309 | 0.292 / 0.286 / 0.314 / 0.303 | -0.04 / +0.05 / -0.02 / +0.02 | -0.43 / -0.36 / -0.38 / -0.39 |
| Depth of a markdown (left alone) | 4440 / 4270 / 4380 / 4350 | 4440 / 4270 / 4380 / 4350 | -0.02 / +0.03 / -0.01 / +0.01 | -0.02 / +0.03 / -0.01 / +0.01 |
| Days looked back on (left alone) | 30.1 / 30.5 / 30.0 / 30.4 | 30.1 / 30.5 / 30.0 / 30.4 | -0.03 / +0.00 / -0.04 / -0.05 | -0.03 / +0.00 / -0.04 / -0.05 |

What the table shows, in the same run:

- **On every seed, no habit's average moved by more than 0.06 of its own width** between off
  and on (the largest is owners who never cancel on seed 23, 0.374 to 0.346 with a width of
  0.48). The widths, not shown, moved by less than 4%.
- **Off, no habit goes with care by more than 0.1 on any seed. On, every leaning habit does,**
  by 0.21 to 0.53 in the direction of the table above. A yes-or-no habit and a pick out of
  three values show less of the tie than a number does.
- **Two habits together:** days before a markdown and days between buying reviews (both lean
  the same way) have a correlation of -0.01 / +0.09 / +0.00 / -0.03 off and +0.21 / +0.28 /
  +0.24 / +0.19 on. Days before a markdown and the wait planned for (opposite ways): -0.01 /
  +0.01 / +0.03 / +0.06 off and -0.20 / -0.23 / -0.21 / -0.16 on. Days before a markdown and
  days looked back on (left alone): -0.05 / +0.02 / +0.03 / -0.03 off and -0.04 / +0.03 /
  +0.05 / -0.01 on.

**Not measured:** what it does to stock, to first choices missed and to stores that close. A
careful owner now has a wide margin, frequent reviews and cash kept back together, and a
careless one has none of the three, so the weak stores may get weaker and the strong ones
stronger. That needs the four seeds in the runtime.

## How a draw leans

A habit's stream gives numbers between 0 and 1, and everything else is made from them. For a
leaning habit each such number is turned into a place on a bell curve, mixed with the owner's
type (half of the type, and 0.87 of the habit's own place, which keeps the curve the same
width), and turned back. A number made like that is as likely anywhere between 0 and 1 as the
plain one, which is why the spread stays. Whole numbers and picks from a list are taken
treated the same way: the habit's own pick is spread evenly over its step of the way from 0 to
1, pulled, and read off again, so that a higher number is a higher value or a later item in
the list, and a store stays close to the pick it had. `tests/world/test_owner_types.py` holds each of these for every kind of draw the habit
files use.

An average owner (type 0) is a little nearer the middle of each leaning habit than their own
dice say. That is what a type is: the owners far out in several habits at once are the very
careful and the very careless.

## What the runtime has to change to switch it on

Done on 29 December 2026 on `shaurya/wire-owner-types`: steps 1 to 5 and the data card of step 6.
`world_store` draws the type once per store and hands it to all five draws, and `careful` is in
the run's manifest under `resolved`, in `owner_types`. A store without an owner (`--no-buying`)
has no type. **Still open from step 6:** the leak checks have not been run with it on. The list
stays as the record. Its names are those of `assembly.py` and `assembly_back_office.py` at
`6e28fdd`.

1. **A setting `owner_types`** in `WorldOptions`, off by default, and `--owner-types`. The
   checks lane has its name already.
2. **Draw the type once per store:** `owner = owner_type(seed, store_id) if options.owner_types
   else None`, from `world/owner_types.py`.
3. **Pass it to the five draws,** each of which takes it as its last, optional argument:
   `buyer(seed, store_id, ..., owner=owner)`, `late_patience(seed, store_id, owner)`,
   `level_shelves(seed, store_id, owner)`, `drop_rule(seed, store_id, owner)` and
   `season_view(seed, store, calendar, owner)`.
4. **It only does something for the settings that are on.** With `owner_habits` off, `buyer`
   ignores the type (a test holds that). The same goes for `late_patience`, `level_shelves`,
   `range_drops` and `season_view`.
5. **The hidden truth:** write `careful` to the store's hidden settings beside its habits. It
   is never a feature and never in an observed table.
6. **Papers and tests:** a row in the data card, and the leak checks have to be run with it
   on. A model must not be able to read the type from anything but what the store does.

## What it does not do

- **`careful_refills`, `core_styles`, `pays_by_record` and `one_back` do not lean yet.** The
  first three were not merged when this was built. An owner who refills carefully and one who
  pays by the record are the next natural members of the bundle.
- **One kind of care, not two.** An owner who is careful with stock and careless with money
  does not exist as a type here. They exist as chance, because the tie is partial.
- **The second part of a two-part habit does not lean,** as said above.
- **It does not change during a run.** An owner does not get more careful after a bad year.
- **It does not show that a model gets better on a real store.** Only a trained model on real
  data can show that.
