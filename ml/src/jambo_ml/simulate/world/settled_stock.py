"""How much stock a shop has on the first day of a run if it has been there for years.

Off by default. catalog_habits.py draws 3 to 40 weeks of stock for every shop. What a shop lacks of
its usual shelves lies in its bank instead (level_shelves.py, owner_pay.py), and it buys that in the
first two months. So a run began with shops that looked as if they had just been robbed: 5 of 19
established ones had 5 to 9 weeks of stock, and missed up to 60 of 100 first wishes for six weeks.

With this an established shop has 10 to 40 weeks. That is to sell its stock 1.3 to 5 times a year,
2.6 in the middle. OUR ASSUMPTION: a guide for shoe shops says 2.5 to 4 times, one for outdoor shops
about 3, and shoe brands (not shops) report 4 to 5.8. None of them says how it was measured, and
no count of independent shops was found. The order of the shops stays: who had the least still has.
"""

from math import exp, log
from typing import Final

from .catalog_habits import RANGES

SETTLED_WEEKS: Final = (10.0, 40.0)


def settled_weeks(drawn: float) -> float:
    """The weeks of stock of a shop that is there for years, from the weeks it drew.

    The place in the one range becomes the same place in the other, by ratio in both.
    """
    low, high = RANGES["cover_weeks"]
    if not low * 0.999 <= drawn <= high * 1.001:
        raise ValueError(f"no shop draws {drawn} weeks of stock")
    place = log(drawn / low) / log(high / low)
    least, most = SETTLED_WEEKS
    return exp(log(least) + place * log(most / least))
