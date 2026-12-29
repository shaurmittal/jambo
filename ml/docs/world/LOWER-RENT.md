# A landlord who takes less rent for a time

Without this a rent never changes. An owner who planned too large a shop pays for that until the end, and none of the other ways to save a shop touches it.

**Ishnoor's answer (29 December), a guide and no fixed value:** a landlord would much rather wait. They lower the rent when an empty shop would cost them more, and then mostly for a time, with a day on which the old rent comes back. Or it is lower for more
years on the lease, or a share of the sales for a while.

**Every number below is our assumption. It is off by default and not wired yet.** The code is `world/lower_rent.py`. It is a part of the effort `ask for time` of [rescues](RESCUES.md) and no setting of its own.

## How it works

- **Only a shop that has paid its landlord late can get it,** and more often the longer that goes on.
- **It holds from the next day.** What was owed before is not made smaller.
- **Nobody is asked twice in a year,** and no landlord gives way again within a year after the old rent is back.

| What | Range | Why this range |
| --- | --- | --- |
| A yes, for each rent of the last year that came late (`YES_PER_LATE`) | 0 to 12 of 100, one number for each landlord | Rare. After three late rents 18 of 100 on average |
| A yes at most (`MOST_YES`) | Every second time | Many would rather look for another shop |
| How much less (`LOWER_BY`) | 10 to 50% | From a gesture to half |
| For how long (`FOR_DAYS`) | 60 to 270 days | A season or three |
| It stays lower (`FOR_GOOD`) | 1 in 5 times | The shop signs for more years |

## What the runtime has to change to switch it on

1. **When the owner asks for time** (`rescues`), after the landlord's `more_days`: `lower_rent(seed, store_id, today, late=..., last_asked=..., was=...)`. `late` is the same list as for `more_days`, and `last_asked` the last evening on which this was asked.
2. **Keep** the last yes and the last evening of asking.
3. **`bills` of `fixed_costs`:** the cents of a `landlord/` bill become `rent_due(rent, day, agreed)`. `set_aside_cents` and `weekly_cents` may go on with the old rent: an owner is careful.
4. **What was agreed is seen by the owner,** as the bills are. `yes_per_late` is hidden.
5. **Dice:** `lower-rent-v1/`, `lower-rent-answer-v1/`, `lower-rent-for-good-v1/`, `lower-rent-days-v1/`, `lower-rent-less-v1/`.

## What it does not do

- **No share of the sales** as a rent. It would need the landlord to see the books.
- **Nobody moves to a cheaper shop.**
