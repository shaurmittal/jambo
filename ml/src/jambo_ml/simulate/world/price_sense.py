"""Shoppers who mind what a shoe costs: the price on the tag moves how many buy, in every shop.

Off by default. Without it a shop's shoppers either react to a published discount or do not, by
the shop's own draw, and in five shops of eight the ordinary shopper never does. The price on the
tag itself is nothing to anybody: a shop that tripled every price would be asked for as much
(reality audit, Agent 3, finding 8 and demonstration D1).

With it every shop's shoppers set the price they would pay beside the price they are used to for
that shoe, which is the brand's list price of the day. What they pay is what the till says this
morning, after a markdown, an offer or a tag the owner changed. A shoe at seven tenths of its usual
price is wanted more, one at eleven tenths less, and by how much is each shop's own draw. A shoe at
its usual price is wanted exactly as much as without the setting, so a shop that changes no price
keeps its shoppers.

One rule serves the dear and the cheap side. It has to: a shop where a markdown sells more and a
higher tag costs nothing would be told to raise every price and then mark it down.

Above the usual price the wish falls faster the further the tag goes. The brand's list is what the
same shoe costs elsewhere, so a shop above it loses shoppers to the next one, and a shop far above
it sells nothing. Without that a shop whose shoppers hardly mind could ask twenty times the price
and take in more (found by setting this rule beside another, Dec 31, 2026).

**A price also moves shoppers between the shoes of one shop.** Of the buyers a cheaper shoe wins,
a share would have bought nothing, and the rest would have bought the shoe beside it. The first
rule had no such share: the chance that a visitor buys rose by exactly what the cheaper shoe won,
so with half the styles at 40% off the full-price rest sold to the last pair what it sold before
(found by an independent audit, Dec 31, 2026). Now a shop draws the share that is new. A dearer
shoe loses the same way: some of its shoppers walk out and some take the next shoe. What a shop
loses when every price rises is as before, and a sale on everything wins less than the sum of its
parts, because it only moves shoppers between shoes that are all cheaper.

The numbers are in docs/world/PRICE-MATTERS.md with where each comes from. How strongly a shop's
shoppers react is hidden. It belongs in the private manifest and never among a model's features.
"""

from dataclasses import dataclass
from math import exp, isfinite, log
from random import Random
from typing import Final

# By what power the wish for a shoe falls as its price rises: at 2, a shoe at 80% of its usual price
# is wanted 1.56 times as much. Above the usual price the power is times the ratio, so at 120% it
# is wanted 0.65 times and at twice the price a sixteenth. The least, the most and the likeliest a
# shop draws. Below 1 a shop would take in more at every higher price, and no shop with a
# competitor is like that. See PRICE-MATTERS.md for the studies the ends stand on.
ELASTICITY: Final = (1.0, 3.5, 2.0)
# How many times as strongly a bargain hunter reacts (shopper_types.py: they come for the price).
HUNTER_TIMES: Final = (1.2, 2.2)
# A wish is never more than this many times what it is at the usual price. It only cuts off prices
# that no shop sets: a shoe at a hundredth of its price. There is no least: any floor under the
# wish is money for asking enough, and a shoe at a thousand times its price is wanted by nobody.
MOST_TIMES: Final = 12.0
# Of the buyers a cheaper shoe wins, the share who would have bought nothing in this shop. The
# rest are taken from the shoes beside it. Two studies of shop records, neither of shoes, put what
# is taken inside the shop at a third and at 45% of the gain (PRICE-MATTERS.md), and the ends are
# set wider than both because the trade is another. Our assumption.
NEW_BUYERS: Final = (0.45, 0.75)


@dataclass(frozen=True, slots=True)
class PriceSense:
    """How one shop's shoppers react to a price. Hidden, like every habit of theirs."""

    elasticity: float
    hunter_times: float
    # At 1 no shoe takes a sale from another, which is the rule as it was first written.
    new_buyers: float = 1.0

    def __post_init__(self) -> None:
        if (
            any(
                type(n) is not float or not isfinite(n)
                for n in (self.elasticity, self.hunter_times, self.new_buyers)
            )
            or self.elasticity < 0
            or self.hunter_times < 1
            or not 0 < self.new_buyers <= 1
        ):
            raise ValueError(f"impossible sense of prices: {self!r}")

    def beside(self, times: float) -> float:
        """How wanted a shoe is next to the others of its shop, from how wanted its price makes it.

        A cheaper shoe is wanted as many times as its price says. A dearer one loses more than
        that, since its shoppers can take the next shoe as well as leave. It is set so that a
        shop that raises every price loses exactly what the price says, see buying.
        """
        return times if times >= 1 else times ** (1 / self.new_buyers)

    def buying(self, wanted: float) -> float:
        """How many times as many visitors buy, when the shop's shoes are this many times as wanted.

        wanted is what the shoes of one size are wanted today, each as beside says, over what
        they are wanted at their usual prices. Less than in step with it: part of what one shoe
        wins, the others lose.
        """
        return wanted**self.new_buyers

    def times(self, usual_cents: int, asked_cents: int, *, hunter: bool = False) -> float:
        """How many times as wanted a shoe is at this price as at its usual one."""
        if type(usual_cents) is not int or type(asked_cents) is not int:
            raise ValueError("prices are whole cents")
        if usual_cents <= 0 or asked_cents < 0:
            raise ValueError("a usual price above 0 and an asked price from 0 are needed")
        if asked_cents == usual_cents:
            return 1.0  # exactly, so that a shop that changes no price keeps every shopper
        power = self.elasticity * (self.hunter_times if hunter else 1.0)
        if asked_cents == 0:
            return MOST_TIMES
        ratio = asked_cents / usual_cents
        # Dearer than usual, the power grows with the ratio. At the usual price both sides meet.
        wanted = exp(-power * max(1.0, ratio) * log(ratio))
        return min(MOST_TIMES, wanted)


def price_sense(seed: int, store_id: str) -> PriceSense:
    """One shop's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"price-sense-v1/{seed}/{store_id}/{name}")

    least, most, likeliest = (log(n) for n in ELASTICITY)
    return PriceSense(
        elasticity=exp(draw("elasticity").triangular(least, most, likeliest)),
        hunter_times=draw("hunter").uniform(*HUNTER_TIMES),
        new_buyers=draw("new-buyers").uniform(*NEW_BUYERS),
    )
