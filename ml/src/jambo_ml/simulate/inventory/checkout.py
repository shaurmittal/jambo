"""What happens when a shopper asks for something."""

from jambo_ml.simulate.core.interfaces import Request
from jambo_ml.simulate.inventory.ledger import Inventory


def checkout(request: Request, inventory: Inventory, *, on_record: bool = True) -> str | None:
    """Sell the first choice, or else the best alternative that is on the shelf.

    Returns the variant that was sold, or None when the shopper left with nothing. At most one
    unit leaves the shelf. What the record says plays no part: a shopper cannot buy a pair
    that exists only in the stock system. on_record is False when the sale is only keyed in later.
    """
    for variant_id in (request.first_choice, *request.alternatives):
        if inventory.physical(variant_id) > 0:
            inventory.sell(request.request_id, variant_id, on_record=on_record)
            return variant_id
    return None
