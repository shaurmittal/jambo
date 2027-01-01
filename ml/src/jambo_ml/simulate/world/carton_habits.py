"""Carton deliveries by a supplier's own habits. Without habits: cartons.carton_deliveries."""

from datetime import date

from .cartons import CartonQuote, carton_deliveries
from .merchant import Terms
from .network import Disruption, deliveries
from .supplier_habits import SupplierHabits
from .supply import Fulfillment, Order


def carton_deliveries_by_habit(
    seed: int,
    quote: CartonQuote,
    placed: date,
    *,
    override: Disruption | None = None,
    habits: SupplierHabits | None = None,
    own_spells: bool = False,
) -> tuple[tuple[str, Fulfillment], ...]:
    """Draw in whole cartons, then expand each event into the ledger's variant lines.

    The same steps as carton_deliveries, which has no way to pass the habits on. own_spells is the
    one of network.deliveries, and needs them.
    """
    if habits is None:
        if own_spells:
            raise ValueError("a brand's own bad spells go by its habits")
        return carton_deliveries(seed, quote, placed, override=override)
    offer = quote.offer
    first = offer.contents[0][0]
    key = f"carton/{placed}/{offer.supplier_id}/{first}"
    terms = Terms(quote.total_cents // quote.cartons, 1, offer.minimum_cartons, offer.lead_days)
    carton = Order(key, first, placed, quote.cartons, terms)
    events = deliveries(
        seed, offer.supplier_id, carton, override=override, habits=habits, own_spells=own_spells
    )
    return tuple(
        (
            line.order_id,
            Fulfillment(
                line.order_id + event.event_id.removeprefix(key),
                event.due,
                event.received * line.terms.pack,
                event.cancelled * line.terms.pack,
            ),
        )
        for event in events
        for line in quote.orders(placed)
    )
