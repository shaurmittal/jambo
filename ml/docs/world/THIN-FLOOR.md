# Fewer hands sell less, and somebody is paid for every hour

Two settings, `thin_floor` and `paid_cover`. The code of both is `world/thin_floor.py`. **Both are off by default.**

## Why they were built

The staff package ended with a fault it did not hide: a rule that always cuts the hours won in 28 of 29 shops
([`wp05-staff-and-attention.md`](../realism-rebuild/packages/wp05-staff-and-attention.md)). A shopper only noticed the staff when nobody was free, although the studies find more
than half of the effect of staff elsewhere (below). And hours beyond what an owner can work were worked for nothing. Those two are what is mended.

**Corrected on 1 January 2027.** This page first gave another reason: that 10% fewer hours cost 0.6 to 1.4% of the units here and 1.5 to 6.5% in the studies, so the world was outside of
what was found. The World lane ran the same scripts over a year with errors beside them. Without this rule the shops together react by 0.23 (0.12 to 0.35 in 90 of 100 draws of
shops). That is at the low end of the studies and not below them, and the middle of 15 shops cannot tell 0.06 from 0.23. **So the rule moves the world from the low end to the
middle of what was found. The outside numbers do not demand it.** Cutting hours pays more often without the rule, so whoever judges advice about staff should run both.

What would show that the mend is wrong: sales that react more than the studies found, or a usual year that sells clearly less than before.

## `thin_floor`

A shopper used to notice the staff only when nobody was free. In the studies more than half of the effect of staff comes from people who are looking or trying on
and get help (R2-014), or from things that lie where they belong (R2-047). So here, on a day with fewer hours on the floor than that day of the week usually
has, fewer of the same shoppers are won over. On a day with more, somewhat more are.

    won, against a usual day = (hours today / usual hours) ^ goes_with_hours

- The usual hours are those of the year before the first day, with people off sick and the owner away as they usually are.
- The throw is the shopper's own, as in [`able_staff`](ABLE-STAFF.md): whoever is won with few hands is won with more.
- Whom nobody won over is in the hidden table `not_served`, as `not won over`. No till knows them.

## `paid_cover`

The owner used to cover every hour that nobody else did, for as many hours as it took and for nothing. A stranger stood in while they were away, for nothing
too. Now an owner can only work so many hours a week. What is beyond it, and the hours of whoever stands in, are paid at what an hour costs this shop, on a bill
`staff/cover` on payday. What a usual year has of such hours is in the wages already, so only more than that is billed.

**Most shops never see such a bill.** An owner who sends everybody home can still work the whole week in half of the shops looked at.

## The numbers

| What | Range | Where it comes from |
| --- | --- | --- |
| `goes_with_hours` | 0 to 0.5, likeliest 0.2 | Outside evidence, from chains of clothing shops: 0.34 (R2-013), about 0.6 (R2-014), 0.155 (R7-084), and wide from shop to shop with some near nothing (R2-016). The queue of `busy_floor` adds some, so this is lower. Where in the range a shop lies is our assumption |
| The fewest that are won | 0.3 of a usual day | Our assumption. Nobody studied a shop with a tenth of its staff |
| Hours a week an owner can be on the floor | 38 to 72, likeliest 54 | Outside evidence: 54 on average in Canadian retail (R7-050), 39 in the smallest US firms of all trades (R7-051). Those are all the owner's hours and not only those on the floor |
| What an hour of cover costs | What an hour costs the shop | Our assumption. An agency costs more, a cousin less |

## What it does not do

- **Since the evening of 1 January the next two are settings of their own, [`steady_hours` and `tired_owner`](WORN-OUT.md).**
- Nobody whose hours are cut leaves sooner. Looked at on 1 January and left out: no number was found for how many do in a small shop, and in a chain 10% more turnover cost about as much as 0.6% higher wages (R7-090), so it would hardly move a result.
- The owner who works 70 hours a week does not get tired, and does not value their evenings. No number here says what an owner's own time is worth.
- Tidying, cleaning and the window are inside the one number and are no jobs of their own.
- When the hours were cut in the middle of a pay period, the cover goes by the new hours for all of it.

## What was measured

**How sales react to hours.** 16 shops of two seeds that nobody had looked at (404 and 505), 120 days, `REBUILT` with and without both settings, each computed
once. The share of sales that goes with a share of all hours on the floor, the owner's among them (0.34: 10% fewer hours, 3.4% fewer sales):

| The staff's hours | Without: middle shop, all together | With: middle shop, all together | Studies |
| --- | --- | --- | --- |
| 80 of 100 | 0.09, 0.11 | 0.34, 0.32 | 0.15 to 0.65 |
| Half | 0.15, 0.08 | 0.39, 0.34 | |

In a usual quarter the shops together sold 0.4% less than without the settings. 11 and 13 shops are in the rows: the others have too few paid hours. Single shops
lie between 0 and 2.4, and a small shop's number is mostly luck.
