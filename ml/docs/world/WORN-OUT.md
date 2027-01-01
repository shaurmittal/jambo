# What cutting hours costs in people

Two settings, `steady_hours` and `tired_owner`, **both off by default.** The code of both is `world/worn_out.py`. They close what [THIN-FLOOR.md](THIN-FLOOR.md) said it does not do. On the morning of 1 January we had left out people who quit over their hours, since no number was found. In the afternoon a founder gave directions, so it is in.

## `steady_hours`

1. **Everybody can lose some hours.** Over that, and after some weeks, they look for another shop.
2. **When somebody goes the others share the hours,** so the next one may stay. A shop that halves its hours ends with about half of its people.
3. **The owner looks for somebody new only when those who are left no longer reach.** That takes the weeks it always takes in this shop, showing them round is paid, and they begin as a beginner.
4. **A shop that cuts nothing has the people it always had,** to the day.

| What | Number | Where it comes from |
| --- | --- | --- |
| Hours somebody can lose | 10 to 50 of 100, likeliest 27 | A founder's answer of 1 January 2027: 25 to 30 |
| They wait | 1 to 8 weeks | Our assumption |
| Then they go | 3 to 25 of 100 each week, likeliest 10, up to three times that when they lose all | Our assumption |
| Somebody new is found in | 14 to 56 days (`people.py`, as before) | He said 2 to 6 weeks |
| Shown round | 8 to 40 paid hours | Our assumption |

## `tired_owner`

| What | Number | Where it comes from |
| --- | --- | --- |
| Hours a week an owner keeps up | 45 to 65, likeliest 55, and 4 to 14 of them are office work | His: 50 to 60 |
| Worn out at | 40 of 100 over that, by the last four weeks | Our assumption |
| A worn-out owner serves worse by | 5 to 35 of 100 | Our assumption |
| Mistakes | 1.2 to 2 times as many | Our assumption |
| Falls ill | 2 to 12 of 100 weeks, for 2 to 6 days, and a stand-in is paid where nobody else is there | Our assumption |

**An owner's evening gets shorter after a long day already** (`owner_evenings`), and with fewer people there are fewer quiet hours to order in (`quiet_hours`).

## What it does not do

- **Nothing says what the owner's own hour is worth.** The tables give what a shop earns, and beside it how many hours more the owner worked for it.
- **No least pay for a shift that is called off.** Here hours are cut in the plan and not on the morning itself, so there is nothing to call off.
- **No two people at every busy hour for safety,** and a lone owner loses no more to thieves.
- **Nobody is hired because the owner is worn out.**
