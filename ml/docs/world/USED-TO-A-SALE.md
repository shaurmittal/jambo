# People get used to a sale

31 December 2026, world lane. In `goods.py`, on top of the price rule of `shaurya/port-price-2`. Finding 5 of the independent audit of the rebuild. Nothing changes until the runtime keeps the memory (below).

## What was wrong

A markdown is seen as a bargain, so it brings more people than a price that is simply low. The bargain was worked out against the full tag for ever. So a sign "5% off" that never came down brought the extra people every day, for good.

## What the rule does

People know a price, and a bargain is one beside **the price they are used to**. While a sale goes on they get used to it. After 20 to 60 days, by shop, half of the cut is no news any more, and after half a year nearly all of it.
- **A sale that never ends is only a lower price.**
- **Ending it for a day** and beginning again brings next to nothing.
- **A deeper cut** is a bargain again, for the part that is new.
- Once the sale is over people forget it as slowly as they got used to it. Nobody is angry at the full price.

The 20 to 60 days are **our assumption**, fitted to nothing.

## What it does, by the rule alone

200 shops with their own tags and costs, everything in the shop marked down for 365 days, gross profit against no markdown. Worked out from the rule, without a run of a shop. Computed once.

| Always off the tag | Before: shops that earn more, and the middle shop | Now | The same price with no sign |
| --- | ---: | ---: | ---: |
| 5% | 90 of 100, +5.2% | 78 of 100, +3.6% | 74 of 100, +3.0% |
| 10% | 86, +10.6% | 74, +6.5% | 71, +5.2% |
| 20% | 78, +20.8% | 68, +10.0% | 64, +6.6% |

What is left between the last two columns is the first two months, when the sale is news. On for 30 days and off for 30 days gives +2.2%, +4.7% and +8.2%.

**Still open, and not mended here: a plainly lower price pays in two shops of three.** How strongly shoppers react to a price is drawn from 1.4 to 3.5 for every shop, whatever its margin. The middle shop sells at 2.2 times its cost. At that margin a price is right for a shop whose shoppers react with about 1.8, and the draw lies around 2.2 to 2.4. Whoever owns that rule could draw it around the shop's own margin.

## What the runtime has to change to switch it on

1. `WorldDemand` keeps `used_to`, empty on the first day. It passes `partial(self.goods.priced, day, used_to=self.used_to)` as `priced`.
2. At the end of every day of the calendar, also a closed one: `self.used_to = a_day_later(self.goods.rule, self.used_to, cuts)`. `cuts` is what was off each style in a colour that day, the largest of its sizes.
3. It has to be the cut that shoppers really saw that day. A question of "what if" must not change the memory.
4. It is hidden, like every rule of the shoppers. An owner sees that a long sale sells less and less.
