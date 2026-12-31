"""What happens when a shopper asks for something."""

from collections.abc import Callable

from jambo_ml.simulate.core.interfaces import Request
from jambo_ml.simulate.inventory.ledger import Inventory


def checkout(
    request: Request,
    inventory: Inventory,
    *,
    on_record: bool = True,
    is_found: Callable[[str], bool] | None = None,
) -> str | None:
    """Sell the first choice, or else the best alternative that is on the shelf.

    Returns the variant that was sold, or None when the shopper left with nothing. At most one
    unit leaves the shelf. What the record says plays no part: a shopper cannot buy a pair
    that exists only in the stock system. on_record is False when the sale is only keyed in later.

    is_found is asked about each variant that is there, best first, until one is found. What is not
    found is passed over as if the shelf were empty. None: whatever is there is found.
    """
    for variant_id in (request.first_choice, *request.alternatives):
        if inventory.physical(variant_id) > 0 and (is_found is None or is_found(variant_id)):
            inventory.sell(request.request_id, variant_id, on_record=on_record)
            return variant_id
    return None
