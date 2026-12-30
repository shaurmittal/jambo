# Shoppers who choose from what is on the wall

Without this setting a shoe that the shop has in no size is asked for like any other, for as long as the run lasts. Each time it counts as
somebody whose size was not there. In a real shop most people choose from what they see. Who does not see a shoe does not ask for it.

**How much that is.** In 12 stores (three of each of seeds 42, 7, 11 and 23) over 480 days at `dae58d9`, computed once, the shoe was gone in
every size in 30% of all missed first choices with `core_styles`, and in 16% without it. Most of those shoes had been gone for over four
weeks. The code is `world/on_the_wall.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. The founders are asked: of 10
people who leave because you do not have it, how many asked for a shoe that was not on the wall at all?

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it.

## How it works

Only wishes for a shoe that is not there in any size are touched. A shoe here is a style in one colour.

1. **Some come for that one shoe** and ask for it by name. The longer it is gone, the fewer still think of it. They ask as before, and are
   let down as before.
2. **The others look at the wall.** Who had a second choice takes the first of them that is there.
3. **Of the rest some find something else** of their size, as likely as it is wanted. The others leave without a word.
4. **What they pick can be gone in their size.** The shoe is on the wall, and "not in your size" is a missed first choice as ever.
5. **A shopper of the kind "exact"** ([shopper types](SHOPPER-TYPES.md)) wants one certain shoe. They ask for it by name as long as they
   remember it, and never pick another.

## What a store draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Who asks by name for a shoe that went yesterday (`by_name`) | Everybody | 5 to 100% | Evenly | From a shop where people stroll in to one they come to for a known model |
| After how many days half of them no longer think of it (`half_life_days`) | Never | 7 to 365 | Evenly on a log scale | From a shoe seen in the window last week to a model somebody buys again every year |
| Who finds something else, of those who look at the wall and had no second choice (`finds`) | Nobody | 30 to 100% | Evenly | Somebody who never knew of the missing shoe is likely to like another. In a small range not everybody does |

## One trial

8 stores of each of the seeds 42, 7, 11 and 23 for 480 days from 5 January 2026, at `dae58d9`, with every setting that was wired but
`one_back`, `pays_by_record`, `patient_shoppers` and `markdown_steps`, so with `core_styles`. A script outside the repository did what the last
section asks for. Computed once, by the session that built this.

| 32 stores | Without | With |
| --- | ---: | ---: |
| Wishes for a shoe that was not there at all | 25,485 of 481,351 | 25,089 of 483,761 |
| Of those: asked by name | all | 25% |
| ... asked for another shoe | | 58% |
| ... left without a word | | 17% |
| First choices missed, average store | 29.7% | **26.5%** |
| Stores that miss more than 30% | 14 | 8 |
| Stores that miss more than half | 1 | 1 |
| Units sold | 414,189 | 422,258 (+1.9%) |
| Sales | $44.0M | $44.8M |
| Closed for good | 3 | 3 |

- **It is an honest part of the misses and not all of them.** The worst stores hardly change: the one at 55% stays there. Their shoes are on
  the wall and their sizes are gone.
- **One store sells 13% more, and one 8%.** So much of their range is gone that many of their shoppers wanted something that was not there.
- **No number was chosen to move a row of the gate.** The ranges were set before the trial and not changed after it.

## Two things to count, and which is which

| | What it is | Who should use it |
| --- | --- | --- |
| **What they wanted** | The first choice as if the shop had everything it ever had. It does not depend on the shelf | The answer key a forecast is scored against (`truth.py`) |
| **What they asked for** | What a person at the counter hears | `lost_shoppers`, and anything about people who are told no |

**Both are printed in the gate, and until the founders decide row 6 goes by the stricter one,** everybody who wanted a shoe and did not get
it, also who never asked. The checks lane decided that. A setting that only makes people ask less must not make a failed row pass.

## What stays equal between two buying rules, and what does not

What everybody wants, and each shopper's throws, are equal. What they ask for goes by the shelf, so it is not. **The policy table should refuse
such runs,** as it does for `lost_shoppers`, or compare units, margin or money. It must not compare missed asks.

## What the runtime has to change to switch it on

**Wired on 29 December 2026,** as described here, but for the dice of point 10, which are the audit lane's. The names are those of `core/store_run.py` and `assembly.py` at `9b010aa`.

1. **A setting `on_the_wall`** in `WorldOptions`, off by default. It needs no other setting.
2. **When:** once a day, on days the store is open, for the requests that the demand source made. After `_who_comes` (`lost_shoppers`) and before `_who_waits`
   and `_who_comes_again`. Who comes back for a markdown or for their size asks by name, and is never sent to the wall.
3. **What is there:** the shelf at the opening, with the boxes of that morning. A shoe is there when any of its sizes has a unit. So one
   that sells its last pair at noon is asked for until the evening. **Not inside `_serve`.**
4. **`gone_days`:** for each launched shoe that is not there, the days since it last was, or since its launch if it never was. The runtime
   keeps the last day for each shoe. It is the true shelf and not the record, since a shopper sees the shelf.
5. **`menu`:** `SizeMenu.wanted()` of the day's menu of that shopper's kind that has their first choice in it. It is only needed for a wish whose
   shoe is not there.
6. **The answer:** the same `Asks` leaves the request alone. Another one replaces `first_choice` and `alternatives` and nothing else: the id,
   the time and the return plan stay. `None` takes the request out and leaves the visit.
7. **Hidden truth:** a table of its own, `not_on_the_wall`, with one row for each wish that changed: `event_id` (the id of the request), `wanted`, and
   `asked_for`, which is empty for who left without a word. Who asked by name has no row, because nothing changed.
   `truth.py` counts what they wanted. `resolved["on_the_wall"]` holds the three numbers of the draw. None of it is ever a feature.
8. **With `comes_again`** only who asked and got nothing can come again. Who left without a word named no size.
9. **With `baskets`** the second wish goes through the same call, with `/2` after the visit id. The wiring lane read this against `baskets` and
   found what the first version of this point left open:
   - **Nobody goes home with one pair twice.** Once both wishes have been to the wall, everything that is in the first one, its choice and its second
     choices, comes out of the second one. If that takes the second one's choice, the second wish falls away.
   - **Who wanted two of the same from the start** is the exception. It is one person and one shirt, so the second gets the answer of the first.
   - **Who left without a word has not met their first wish.** If they would ask for the second thing anyway, they stay, and it becomes a request of its
     own that keeps its `/2`. If not, the second wish goes to `unspoken_wishes`, although this person is not in `outcomes`.
10. **Papers.** The data card, and the dice in `simulate/audit/dice.py`: `on-the-wall-v1/` and `on-the-wall-shopper-v1/`.

## What it does not do

- **A shoe with one size left is on the wall** like any other. Many shops put it on a rack of last pairs, where only that size looks.
- **Nobody sees that the wall is thin.** A shop with half its range gone draws as many people. That they stay away later is for
  [`lost_shoppers`](LOST-SHOPPERS.md), which only hears those who asked.
- **The owner is not told** that somebody left without a word. No till shows it.
- **Nobody asks for a shoe the shop never had.** What people miss that is in no catalog is in none of our numbers.
