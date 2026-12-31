# A floor that can be full

Without this a shop serves everybody who comes: a Saturday sells to the same share of its shoppers as a quiet Tuesday, and fewer paid hours cost no sale.
The code is `world/busy_floor.py`, the setting is `busy_floor`, and it needs `staff_roster` ([PEOPLE](PEOPLE.md)).

**Every number below is our assumption.** Two of them are held against outside evidence (ids such as R2-070 are claims in
`docs/realism-rebuild/evidence/`), none of it about small shops. None comes from a dataset. **It is off by default.**

## How it works

1. **Each shopper who wants something needs somebody for some minutes.** Some help themselves and only need the till. People who only look need nobody.
2. **Whoever came first is served first,** by somebody who is free or by whoever is free soonest.
3. **Nobody waits for ever.** Each shopper has a patience of their own. Whoever would wait longer leaves. They asked for nothing, so no till and no list
   of requests ever has them. The hidden table `not_served` does, with `nobody was free`.
4. **With others waiting, the staff hurry.** They spend less time on each shopper, and some of the shoppers get only what they asked for: nobody speaks
   of another size, another style or a second thing, and nobody takes their name.
5. **A shop finds a way to serve the people it has.** Help for everybody may take a part of its hours and no more. Where it would take more, the goods are out
   on the shelf and more shoppers help themselves, on every day of the run.
6. **The shopper's own part stays the same whoever works.** Their minutes, their patience and their luck are theirs. So two runs that differ by one
   person on the floor differ by that person only.

**It is demand all the same.** Whoever left because nobody was free wanted a shoe, so the answer key counts them as demand that was not met.

## What a shop draws

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| Minutes with a shopper, shoes | 7 to 18 | By ratio | Between a quick sale of 5 to 15 minutes and a full fitting, of which one person does 2 to 4 an hour (R2-031) |
| Minutes with a shopper, clothes | 4 to 12 | By ratio | The sizes hang on the wall |
| One shopper against another | A spread of 0.45 | On a log scale | Two of three are between two thirds and one and a half of the usual |
| Shoppers who help themselves | 0 to 20% for shoes, 20 to 70% for clothes | Evenly | They need two minutes at the till |
| Patience | 10 to 60 minutes, on average | By ratio | Each shopper's own is drawn around it, and many have much less. The evidence lane suggests that 3 to 15% leave for each person ahead of them (R2-070). With ten minutes for each, that is an hour or more, so our range is on the impatient side |
| Most of a week's hours that go to shoppers | 25 to 70% | Evenly | The rest is boxes, cleaning, the till and waiting |
| Time saved when many wait | 0 to 40% | Evenly | |
| Shoppers who hear of nothing else when many wait | 20 to 90% | Evenly | |

## What it does not do

- **People who only look are not in anybody's way** and take nobody's time.
- **A full shop does not frighten anybody at the door,** and whoever left for want of help does not stay away the next time.
- **Nobody helps two at once.** In a shoe shop one person often fetches for three who sit side by side. That is why the minutes above are those that one
  shopper keeps somebody busy, and not the half hour that the shopper is there.
- **How a shop serves is set once,** from its hours and its shoppers on the first day. It does not change when the owner cuts hours or when more people come.
