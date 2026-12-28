# Shoppers who come back for a size that was gone

Without this setting whoever leaves with nothing is lost for good. So an empty shelf is always a sale lost, or a sale of
another shoe, and never one that comes later. In a real shop some people look in again next week, and some leave their name. The code is
`world/comes_again.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. Ishnoor is asked how many of 10
people come back, and whether the shop calls them.

**It is off by default.** No other file of the world uses it, and the runtime calls it only with `--comes-again`.

## How it works

1. **Who:** somebody who left with nothing, because their first choice was gone and they took nothing else. A drawn share of them still
   wants it.
2. **Some leave their name.** When a box brings that size, the store calls, and they come within four days. They cannot be sure to get
   it: nobody puts it aside for them.
3. **The others look in again** after some days. They do not know whether it is there.
4. **Who finds it gone again tries once more,** up to as often as this store's shoppers do, or waits for the next call.
5. **Nobody waits for ever.** After some days they have bought elsewhere.

It goes by who left with nothing and by what came in. It is never told what is on the shelf.

## What a store draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Who comes again (`share`), of those who left with nothing | Nobody | Nobody in one store of three. In the others 0 to 60% | Evenly | From a shop in a street full of others to the only one that has the size |
| Who leaves a name (`names`), of those | | Nobody in half of the stores. In the others 0 to 80% | Evenly | Many shops keep no list |
| The longest until somebody looks in again (`gap_days`) | | 3 to 21 days. Each takes any number of days up to it | Evenly | |
| The longest that anybody still wants it (`longest_days`) | | 7 to 60 days. Each any number of days up to it | Evenly | From a pair for a party to one for next season |
| How often somebody asks again at most (`most_times`) | | 1 to 3 | Evenly | |

## One trial

8 stores of each of the seeds 42, 7, 11 and 23 for 480 days from 5 January 2026, with every setting that was wired at `dd8a51a` but
`one_back` and `pays_by_record`. A changed copy of the runtime did what the last section asks for. Computed once, by the
session that built this.

| 32 stores | Without | With |
| --- | ---: | ---: |
| People who asked for something | 490,742 | 490,699 |
| Left with nothing the first time | 45,192 | 45,262 |
| Of those, who came again | | 5,329 (12%) |
| Of those, who got it in the end | | 2,544 (48%), half of them within 9 days |
| Units sold | 445,550 | 447,981 |
| Sales | $46.5M | $46.7M |
| First choices missed, average store, each person once | 20.0% | 20.1% |
| The same, each ask by itself | 20.0% | 21.3% |
| Closed for good | 2 | 2 |

- **6 in 100 of those who left with nothing buy it later.** A model that reads every empty shelf as a lost sale is wrong about them.
- **In 12 of 32 stores nobody comes again.** The most that a store sells more is 4%.
- **Count persons and not asks.** The last row but one is the honest one: nobody new was let down.

**One person must not spoil a store's name three times.** In a first trial the memory of `lost_shoppers` heard of every ask. A store
that was close to its end closed sooner for it, and sold 6.6% less. With only the first ask of each person that is gone, and as many
people stay at home as without the setting.

## What stays equal between two buying rules, and what does not

| Equal | Not equal |
| --- | --- |
| Who might come the first time, when, and what they would ask for at the same prices | Who comes again, because it goes by whom the owner let down |
| Each shopper's throws. Who is let down under both rules does the same, until a box comes | The number of requests |

## What it does not do

- **The store's list of names is not shown to anybody.** A real one is what Jambo wants to keep, but this is about how
  shoppers behave. A later piece could write it down as something the owner sees.
- **The owner orders nothing for them.** No special order, and nothing is put aside.
- **They want that one size of that one shoe.** What else they would take is as on the first day.
- **The price does not matter.** Who comes again pays what it costs on that day.
- **Who took another shoe is content,** and does not come again for the first one.

## What the runtime has to change to switch it on

All of it is wired, as `--comes-again`, but for three things: the dice in point 9 are the audit lane's to add, some counters of the checks and
the audit still count asks (point 5), and `baskets` (point 7) is not merged yet. The points below are as they were written before. Where each one is now:

| Point | Where |
| --- | --- |
| 1, 8 | `WorldOptions` and `world_store` in `assembly.py` |
| 2 | `_who_comes_again` in `core/store_run.py`, right after `_who_waits`. The queue and the first requests are in `WorldHope` in `assembly.py`. `check_who_comes_again` in `core/checks.py` stops a run whose day does not add up |
| 3 | `_let_hope` in `core/store_run.py`. `_receive` notes what a box really brought, and not what was typed in |
| 4 | `_remember` in `core/store_run.py`, with `is_first_ask` in `observations/hidden.py` |
| 5 | `FIRST_ASK` in `truth.py`, used there and in `measure.py`, and `demand_totals` in `observations/hidden.py`. The run report has two lines of its own. `decision_table.py` refuses such runs |
| 6 | Nothing had to change. `tests/integration/test_sim_world_comes_again.py` looks for the ids in everything a store sees |

There is no new hidden table. Who hopes, and who was called, follows from `outcomes`, `receipts`, `receipt_errors` and the draw, and that test works
it out again day by day.

**What counting persons does to a score.** Somebody asks on day 3, comes again on day 20 and buys. The answer key has 1 on day 3 and 0 on
day 20, and the sales have 0 and 1.

- **A daily score is touched.** On day 20 there is a sale without a demand of its own day. A model that rightly expects that sale is marked
  as too high.
- **A four-week score is touched only at its edges,** when the window begins or ends between the two days.
- **It gathers after a restock.** Who is called comes 1 to 4 days after the box.
- **Units sold** are the requests, less those who left with nothing, plus those who then bought. Without the setting the last part is zero.

Nobody has measured what this does to a score. In the trial above 2,544 of 447,981 units went to people who came again.

1. **A setting `comes_again`** in `WorldOptions`, off by default. It needs no other setting.
2. **In the morning,** on days the store is open, call `this_morning(hoping, today)`. For each of the first answer bring in one visit and one
   request: the request they first made, with the id `ask_id`, at the same time after the opening, or a minute before the close if the store
   shuts sooner today. **After `lost_shoppers` and `patient_shoppers`,** so that neither sends them home. Keep the requests of those who hope.
3. **After the close,** on the same days, call `tonight(...)` with the two answers of the morning, everybody who left with nothing (`walked_away`), and
   the variants of which a box brought at least one unit since the last call. A box that comes on a closed day counts at the next one.
4. **`lost_shoppers` hears only the first ask of each person,** both in `asked` and in `disappointed`. See the trial.
5. **Count persons.** The id ends in `/again-1`, `/again-2` or `/again-3`. The checks lane decided that one person who comes three times for one pair is
   one missed wish. Whoever counts missed first choices leaves these ids out, and so does the demand that a forecast is scored against.
6. **No id like that in anything a store sees.** A sale to somebody who came again looks like any other.
7. **With `baskets`:** only somebody who left with nothing at all. For the wish that ends in `/2` the id is `.../2/again-1`, so nobody has to
   guess which one it was.
8. **Hidden truth.** `resolved["comes_again"]` holds the five numbers of the draw. None of it is ever a feature.
9. **Papers.** The data card, and the dice in `simulate/audit/dice.py`: `comes-again-v1/`, `comes-again-shopper-v1/`, `comes-again-gap-v1/` and
   `comes-again-called-v1/`.
