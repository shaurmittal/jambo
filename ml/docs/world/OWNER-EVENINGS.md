# An owner with only so much time in an evening

Without this the owner does everything, every evening: looks at every size of every shoe that is due, orders, changes every tag, lays every bill beside
what came and pays each on its day. The code is `world/owner_evenings.py`, what the owner has not got to is kept in `assembly_evenings.py`, the setting is
`owner_evenings`, and it needs `staff_roster` ([PEOPLE](PEOPLE.md)), which says how long the owner stood in the shop and when they were away.

**Every number below is our assumption.** How long an owner's week is has been asked (38 to 65 hours, R7-050 and R7-051), and how long an evening at the
desk is has not. None comes from a dataset. **It is off by default.**

## How it works

1. **An evening has so many minutes.** Fewer after a day on the floor, fewer still after one of the busiest days, and none when the owner is away.
2. **Whoever has called about their money is paid first.**
3. **Then each owner has an order of their own:** the bills, the stock, or whatever is on top today. No job takes the whole evening while another waits.
4. **The owner thinks in shoes and brands.** They look at a shoe in one colour with all its sizes, and an order goes to one brand at a time. One look costs
   minutes, and the order to its brand costs more, once.
5. **A shoe comes round every few weeks,** as often as this owner looks at a shoe today. What sells fast comes round every week. What was not looked at waits,
   and what has waited longer and sells more goes first. A first buy, and the buy for a season, are on their mind from the day they are due.
6. **All the bills of one supplier are one pile.** They are paid in one go and checked in one go. A bill that nobody gets to is late although the money
   is there.
7. **What is left of the evening goes to price tags,** and then to telling somebody to count an odd size. What does not fit is wanted again tomorrow.

Rent, wages and the bank are paid without anybody sitting down for them.

## What an owner draws

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| Minutes on an evening after a day off | 20 to 150 | By ratio | A look at the phone to a whole evening at the desk |
| A day of 10 hours on the floor takes | 20 to 80% of them | Evenly | |
| The busiest day of all takes | 0 to 50% of the rest | Evenly | |
| Does the bills first | 35% of owners | | |
| Does the stock first | 40% | | |
| Does what is on top | 25% | | |
| The most one job takes while others wait | 50 to 90% of what is left | Evenly | |
| A look at one shoe | 0.15 to 1 minute | By ratio | A glance at a line to a think about it |
| An order to one brand | 4 to 20 minutes | By ratio | An email to a form in a portal |
| The tags of one shoe | 0.5 to 3 minutes | By ratio | |
| One supplier's bills beside what came | 1 to 6 minutes | By ratio | |
| Paying one supplier | 1 to 5 minutes | By ratio | |
| Asking for one odd size to be counted | 0.5 to 3 minutes | By ratio | |
| A supplier calls about a late bill after | 3 to 21 days | By ratio | |

## The quiet hours: `quiet_hours`

**Off by default. It needs `owner_evenings` and `busy_floor`.** An owner on the floor also works at the list, the orders and the bills while no shopper needs anybody.

**Why it came.** On 1 January 2027 six of 24 shops missed over half of the first choices. In two of them most of the misses were everyday shoes that had sold and were not ordered again. Their owners had under ten minutes an evening for about 400 shoes. With six times the minutes the four larger shops of the six missed about 30 of 100 and not 60. Without careful refills nothing changed. The two smallest hardly changed by either. **The world also contradicted itself:** `tired_owner` counts 4 to 14 hours of office work a week, and here there were one to five.

| What | Number | Where it comes from |
| --- | --- | --- |
| Of the quiet time on the floor an owner uses | 10 to 50 of 100 | Our assumption. With half of 38 hours quiet that is 2 to 10 hours a week, so about those of `tired_owner`. It was set by that, before any shop was run with it, and not by the misses |
| Shoppers helped for each pair sold | 2 | Our assumption |

**With it** two of the 24 shops miss over half, and not six.

**A full day leaves less of it, and so do fewer people.** So a shop that cuts its hours also orders later.

## What it does not do

- **Nobody helps the owner.** Many have a bookkeeper or a manager, and pay bills from a list that the bank works off.
- **What is unpleasant is not put off for longer.** Owners are said to put off markdowns and hard talks (R7-056). Here price tags only come last.
- **No mornings.** The quiet hours in the shop are a setting of their own, below.
- **Campaigns, choosing next season's range and rescues cost no time yet.**
- **A late bill costs nothing here but patience.** `supplier_credit` can make a supplier who waits too long stricter.
