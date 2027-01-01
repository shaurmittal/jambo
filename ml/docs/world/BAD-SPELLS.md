# When a brand is in trouble, and for how long

*World lane, 2 January 2027. `world/network.py`, setting `bad_spells`, off by default and in `REBUILT`. Every number is our assumption.*

**What was wrong.** A brand that is in trouble (a strike, a port, a system that is down) holds up what it promised.
In our world that trouble always lasted for whole fortnights, and the fortnights began on the same days for every
brand. No real trouble keeps to a calendar. And a model could learn the calendar: a late box promised on the last
day of a fortnight says nothing about one promised the next day, and everything about one promised 13 days before.

**What it does.** Each brand's time is cut into spells of its own, 4 to 35 days long, short ones being commoner.
Each spell is a bad one with the brand's own chance, the one it had for a fortnight.

| | Without | With |
| --- | --- | --- |
| How long trouble lasts | 14 days, or 28 when two meet | 4 to 35 days, 58 of 100 times less than 14 |
| When it can begin | One day in 14, the same for all brands | Any day, another for each brand |
| How much of the year a brand is in trouble | Its own share, 0 to 30 of 100 days | The same |
| How often it gets into trouble | | About as often. A spell is 14 days on average |
| What trouble does to a box | 3 to 35 days late, and some orders never come | The same |
| Is it one trouble for all shops of the brand? | Yes | Yes |

So how many boxes are late does not move on average. Only which ones come late together does.

**What it does not do.**

- A box promised on the last day of a bad spell can still wait for five weeks, though the trouble is over. Real
  trouble that ends lets the boxes go. That would change how late boxes are, and a founder gave that number.
- The trend of fashion (`lifecycle.py`) has such a calendar too when `demand_habits` is off. With it on, as in
  every rebuilt world, it has spells of its own already.
- The check that guessed a late box from others of the same fortnight (`audit/attacks.py`, `late_orders`) goes by
  the old calendar. Since 2 January 2027 a second one goes by the orders promised within six days (`when_an_order_in_trouble_comes`).

**Question for the founders** (not urgent): when a brand lets you down, is it over in a week or two, or does it
take a month or more?
