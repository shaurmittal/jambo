"""What an old shoe costs a shop: itself, and not the shoppers of the shoes beside it.

One setting, worn_range, off by default. Without it the chance that a visitor asks for anything
goes by the average wish over every shoe the shop ever launched, and the loss by age is in that
average. No shoe leaves it. So every pair that nobody wants any more keeps some people from asking
for the new ones, and the longer a shop is open the fewer ask.

With it age does two things and no third. A worn shoe is wanted less next to the others, as before.
And it is less range: how many ask goes by how much there is to want in the whole range against the
first day, by each shop's own range_pull (demand_habits.py), which until now took an old shoe for a
new one. What the weather, the season and the price do to how many ask stays as it is.

Nothing is drawn and no number is new. All of it is hidden. docs/world/WORN-RANGE.md says what it
changes.
"""

from collections.abc import Mapping, Sequence
from datetime import date

from .catalog import Variant
from .supplier_stock import SupplierStock, still_wanted

Item = tuple[str, str]  # a style in a colour


def left_of_range(
    seed: int,
    rows: Sequence[Variant],
    aged: Mapping[Item, float],
    stock_of: Mapping[str, SupplierStock] | None,
    today: date,
) -> dict[Item, float]:
    """What is left of the wish for every shoe that is not new any more. The others are out.

    aged is what its age leaves (goods.py, carry_over.py). A shoe that its supplier has stopped is
    worn for the same reason, a newer one, so the larger of the two losses counts and not both.
    """
    found = {item: part for item, part in aged.items() if part < 1}
    if stock_of is None:
        return found
    # It is the same for every size of a shoe.
    for item, row in {(row.style_id, row.color): row for row in rows}.items():
        wanted = still_wanted(seed, stock_of[row.supplier_id], row, today)
        if wanted < found.get(item, 1.0):
            found[item] = wanted
    return found
