# Owners who try to win people back

An owner who sees fewer people writes to old customers, hands out cards or has an evening with drinks. It costs money every month, and often hardly anybody comes. It is effort (f)
of the [rescues](RESCUES.md). The code is `world/wins_back.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. The founders are asked: what does a small shop spend in a month on
messages and events, and of 10 shops that do it, in how many do they see more people?

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it. When it begins and ends is decided by `rescues` and not here.

## How it works

1. **A bill every 30 days,** from the first day of the effort. A month is paid when it begins, and all of it, also when the owner stops halfway.
2. **In half of the stores nobody comes for it.** They pay the same.
3. **In the others up to a tenth more people come.** They come little by little, the same number more each day, until all who will come do.
4. **It stays like that while the effort goes on.** The owner has to go on paying for it.
5. **After the end it fades,** as much each day, from wherever it had got to. Then it is gone, and visits are exactly what they would have been.

**There is one throw for the whole run.** So a second effort goes like the first, and who has one in vain has them all in vain. No owner learns, as the design says.

## What a store draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Nobody comes for it | No store does it | 50% of stores | | Most people do not read such messages |
| How many more come (`most_more`) | | 0 to 10% of the usual visits, in the others | Evenly | The design's: at most a tenth |
| What it costs (`cost_cents`), every 30 days | | 1 to 6% of the margin the owner expects in a month, and at least $50 | Evenly | From some messages to an evening with drinks |
| Until all who will come do (`builds_days`) | | 14 to 60 days | Evenly | |
| Until it is gone after the end (`fades_days`) | | 14 to 90 days | Evenly | From a card that is thrown away to a habit that lasts a season |

The margin is `fixed_costs.expected_margin`, as for the loan in [other costs](OTHER-COSTS.md). The cost is in whole tens of dollars. **What it costs and what it brings do not go together:** who
pays more does not get more people.

**What comes out,** for 2,000 stores of seed 42 that expect to keep $3,000 a week. Computed once from the draw alone, without a run. It costs $457 a month on average. If the store earned what its
owner hoped for, then in 32 of 100 stores the people who come would bring in more than it costs, once all of them come. A store in trouble earns less than that, so it is
fewer. This is to be measured in a run.

## What stays equal between two buying rules, and what does not

What it brings goes by the store and the days it began and ended. **Those days do not stay equal:** they go by the owner's books, so by the buying. Two rules then have
other visits too, and the policy table has to say so, or refuse the setting.

## What the runtime has to change to switch it on

Not wired. The names are those of `assembly.py` and `assembly_back_office.py` at `afcc44a`.

1. **Once per store:** `wins_back(seed, store_id, margin)`, with the `expected_margin` that `other_costs` gets. It is worked out only with `other_costs` today, and is needed without it too. The
   draw goes in the manifest. It is hidden.
2. **Two days from `rescues`:** `began`, the first day of the effort, and `ended`, the first day without it. A decision of tonight begins tomorrow.
3. **The bill.** In `_owe_rent_and_wages`, for each `(name, cents)` of `win_back_bills(rule, today, began, ended)` post an invoice due today, as `_others` does. The name begins with `events/`,
   which is not in `COMES_FIRST`. So rent and wages go before it, the owner's own money does not pay it, and it closes no store.
4. **The visits.** In `requests_for`, multiply `calendar_factor` by `visits_factor(rule, day, began, ended)`, as the lasting loss does. The demand does not know the two days
   today, so somebody has to tell it.
5. **Better, if it can be done:** draw only the people who are added, from dice of their own, with `visits_factor(...) - 1` as their share. With one more visit in an hour, everybody after it that day
   gets other throws. Then a store with this and the same store without it differ by more than the effort.
6. **Papers and the gate.** The dice `wins-back-v1/`, and a line in the data card.

## What it does not do

- **Those who come are shoppers like all others.** They are not old customers, do not want a bargain, and do not come for an event on one evening.
- **Nobody comes sooner who would have come later.** All of them are extra, which is kinder than life.
- **Nobody gets tired of it.** The third month brings as many as the second.
- **An effort that begins again while the last one fades** starts from nothing if only the new days are passed. Who wants to keep the rest takes the larger of the two factors.
- **The effort goes on when its bill is not paid.** Whether it stops then is for `rescues`.
