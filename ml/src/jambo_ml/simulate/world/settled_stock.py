"""How much stock a shop has on the first day of a run if it has been there for years.

Off by default. catalog_habits.py draws 3 to 40 weeks of stock for every shop. What a shop lacks of
its usual shelves lies in its bank instead (level_shelves.py, owner_pay.py), and it buys that in the
first two months. So a run began with shops that looked as if they had just been robbed: 5 of 19
established ones had 5 to 9 weeks of stock, and missed up to 60 of 100 first wishes for six weeks.

With this an established shop has 10 to 40 weeks. That is to sell its stock 1.3 to 5 times a year,
2.6 in the middle. OUR ASSUMPTION: a guide for shoe shops says 2.5 to 4 times, one for outdoor shops
about 3, and shoe brands (not shops) report 4 to 5.8. None of them says how it was measured, and
no count of independent shops was found. The order of the shops stays: who had the least still has.

With fits_its_sales the weeks are of what the shop sells and no longer of what it is asked for,
and a founder's answer of 1 January 2027 is the guide: 13 to 20 weeks in most independent shoe shops
of the US and Canada, 10 to 14 in tight ones, 20 to 26 and more in those that bought too much. He
gave a direction and no measurement. Where in the range a shop lies is OUR ASSUMPTION. A quiet shop
then has fewer shoes too (sized_range in catalog.py): one pair of every size of 200 shoes is a year
of sales for a shop that sells 16 pairs a week, whatever its owner meant to hold.
docs/world/FITS-ITS-SALES.md says what was wrong and what it changed.
"""

from math import exp, log
from typing import Final

from .catalog_habits import RANGES

SETTLED_WEEKS: Final = (10.0, 40.0)
WEEKS_OF_SALES: Final = (9.0, 34.0)  # with fits_its_sales. By ratio, so 17.5 in the middle
# What a shop sells of what it was made to be asked for. Some never come, some look at the wall and
# leave, some find nobody free, and some find their size gone. In 16 shops (seeds 1111 and 1212)
# the middle was 0.5, from 0.2 to 1.1. It is read off this world, so look again when that changes.
SOLD_OF_ASKED: Final = 0.5
# And of the dollars that usual_week_cents (costs_of_sales.py) gives for a usual shop: 0.73 in the
# middle of the same shops. Rent and staff were a third too dear for what came in.
REALLY_SELLS: Final = 0.73


def settled_weeks(drawn: float, *, of_sales: bool = False) -> float:
    """The weeks of stock of a shop that is there for years, from the weeks it drew.

    The place in the one range becomes the same place in the other, by ratio in both. The answer is
    in weeks of what the shop is asked for, as everywhere. of_sales: see WEEKS_OF_SALES.
    """
    low, high = RANGES["cover_weeks"]
    if not low * 0.999 <= drawn <= high * 1.001:
        raise ValueError(f"no shop draws {drawn} weeks of stock")
    place = log(drawn / low) / log(high / low)
    least, most = WEEKS_OF_SALES if of_sales else SETTLED_WEEKS
    weeks = exp(log(least) + place * log(most / least))
    return weeks * SOLD_OF_ASKED if of_sales else weeks
