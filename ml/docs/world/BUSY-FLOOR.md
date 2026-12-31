# A floor that can be full

Without this a shop serves everybody who comes: a Saturday sells to the same share of its shoppers as a quiet Tuesday, and fewer paid hours cost no sale.
The code is `world/busy_floor.py`, the setting is `busy_floor`, and it needs `staff_roster` ([PEOPLE](PEOPLE.md)).

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. **It is off by default.**

## How it works

1. **Each shopper who wants something needs somebody for some minutes.** Some help themselves and only need the till. People who only look need nobody.
2. **Whoever came first is served first,** by somebody who is free or by whoever is free soonest.
3. **Nobody waits for ever.** Each shopper has a patience of their own. Whoever would wait longer leaves. They asked for nothing, so no till and no list
   of requests ever has them. The hidden table `not_served` does, with `nobody was free`.
4. **With others waiting, the staff hurry.** They spend less time on each shopper, and some of the shoppers get only what they asked for: nobody speaks
   of another size, another style or a second thing, and nobody takes their name.
5. **The shopper's own part stays the same whoever works.** Their minutes, their patience and their luck are theirs. So two runs that differ by one
   person on the floor differ by that person only.

**It is demand all the same.** Whoever left because nobody was free wanted a shoe, so the answer key counts them as demand that was not met.

## What a shop draws

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| Minutes with a shopper, shoes | 7 to 18 | By ratio | A shoe is fetched from the back and tried on, often two of them |
| Minutes with a shopper, clothes | 4 to 12 | By ratio | The sizes hang on the wall |
| One shopper against another | A spread of 0.45 | On a log scale | Two of three are between two thirds and one and a half of the usual |
| Shoppers who help themselves | 0 to 20% for shoes, 20 to 70% for clothes | Evenly | They need two minutes at the till |
| Patience | 3 to 15 minutes, on average | By ratio | Each shopper's own is drawn around it, and many have much less |
| Time saved when many wait | 0 to 40% | Evenly | |
| Shoppers who hear of nothing else when many wait | 20 to 90% | Evenly | |

## What it does not do

- **People who only look are not in anybody's way** and take nobody's time.
- **A full shop does not frighten anybody at the door,** and whoever left for want of help does not stay away the next time.
- **A shop does not change how it serves.** One with few hands for many shoppers would put more on the wall and let people help themselves. Here the way of
  serving is drawn without regard to how many come, so a few shops have far fewer people than their shoppers need. The paper of the package says how many.
