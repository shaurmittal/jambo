"""How the first day's stock of an older shop lies over its shoes and sizes.

Off by default (settled_mix). Without it a shop that has been there for years begins with its stock
spread nearly evenly: a size that sells one or two pairs a year has 37 weeks of them, and one that
sells over 20 has 6 (independent checker, 46 older shops, 2 January 2027). Its owner then fills up
the good sizes, which is right, and nothing takes the slow ones away. So the stock grows by a third
in the first nine months of every run.

An owner who has sold a shoe for a year knows what it sells, as well as a year of sales can tell.
Here the pairs beyond the first of each size go by that, for the same money. One pair of every size
stays, also of what hardly sells: no shop is rid of all its old stock. A shop that opens today has
sold nothing yet and is left alone.

How well a year tells is arithmetic: a count of n is off by about the root of n. No other number
here is new. docs/world/SETTLED-MIX.md says what it changed.
"""

from collections.abc import Mapping, Sequence
from dataclasses import replace
from math import isfinite, sqrt
from random import Random

from .catalog import Variant

Item = tuple[str, str]  # a style in a colour


def seen_to_sell(
    seed: int, store_id: str, appeal: Mapping[Item, float], sold_a_year: float
) -> dict[Item, float]:
    """What the owner has seen each shoe sell in a year, give or take the luck of that year."""
    if not isfinite(sold_a_year) or sold_a_year < 0:
        raise ValueError("a shop cannot have sold less than nothing")
    whole, seen = sum(appeal.values()), {}
    for item, wish in appeal.items():
        usual = sold_a_year * wish / whole
        luck = Random(f"settled-mix-v1/{seed}/{store_id}/{'/'.join(item)}").gauss(0, 1)
        seen[item] = max(0.0, usual + sqrt(usual) * luck)
    return seen


def settled_mix(
    rows: Sequence[Variant], seen: Mapping[Item, float], sizes: Sequence[float]
) -> tuple[Variant, ...]:
    """The same money in the same sizes of the same shoes, with more of what was seen to sell.

    sizes is what the owner thinks of each size, by its index. What opens with nothing stays so.
    """
    there = [i for i, row in enumerate(rows) if row.opening_units]
    spare = sum((rows[i].opening_units - 1) * rows[i].cost_cents for i in there)
    wish = {i: seen[rows[i].style_id, rows[i].color] * sizes[rows[i].size_index] for i in there}
    at_cost = sum(wish[i] * rows[i].cost_cents for i in there)
    if not spare or not at_cost:
        return tuple(rows)
    result, left = list(rows), spare
    parts = {i: spare * wish[i] / at_cost for i in there}
    for i in there:
        result[i] = replace(rows[i], opening_units=1 + int(parts[i]))
        left -= int(parts[i]) * rows[i].cost_cents
    # What rounding down left over goes to the sizes that lost most by it.
    for i in sorted(there, key=lambda i: (int(parts[i]) - parts[i], rows[i].variant_id)):
        if rows[i].cost_cents <= left:
            result[i] = replace(result[i], opening_units=result[i].opening_units + 1)
            left -= rows[i].cost_cents
    return tuple(result)
