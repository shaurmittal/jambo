"""Version 1 synthetic assortment. All draws are stress-test assumptions."""

from dataclasses import dataclass
from datetime import date, timedelta
from random import Random

from .business import Store


@dataclass(frozen=True, slots=True)
class Variant:
    store_id: str
    style_id: str
    color: str
    size_index: int
    size: str
    supplier_id: str
    launch: date
    cost_cents: int
    price_cents: int
    opening_units: int

    @property
    def variant_id(self) -> str:
        return f"{self.store_id}/{self.style_id}/{self.color}/{self.size}"


def catalog(
    seed: int, store: Store, start: date, styles: int = 24
) -> tuple[Variant, ...]:
    """Emit only ranged variants. Launch is first eligible sale date, not a receipt."""
    if styles < 1:
        raise ValueError("styles must be positive")
    labels = (
        ("6", "7", "8", "9", "10", "11", "12")
        if store.segment == "footwear"
        else ("XS", "S", "M", "L", "XL")
    )
    if len(labels) != len(store.size_weights):
        raise ValueError("size count mismatch")
    result = []
    for i in range(styles):
        key = f"catalog-v1/{seed}/{store.store_id}/{i}"
        rng = Random(key)
        supplier = f"supplier-{rng.randrange(4)}"
        cost = rng.randint(500, 12000)
        price = round(cost * rng.uniform(1.35, 3.5))
        for color in ("black", "blue", "sand")[: rng.randint(1, 3)]:
            draw = Random(f"{key}/{color}")
            offset = (
                0
                if i == 0
                else draw.choice((0, draw.randint(-180, -1), draw.randint(1, 60)))
            )
            launch = start + timedelta(days=offset)
            depth = draw.choice((2, 8, 20, 60))
            omit = draw.choice((0.0, 0.15, 0.4))
            anchor = draw.randrange(len(labels))
            for j, label in enumerate(labels):
                if j != anchor and draw.random() < omit:
                    continue
                units = round(depth * store.size_weights[j] * draw.uniform(0.3, 1.7))
                if launch > start or draw.random() < 0.12:
                    units = 0
                result.append(
                    Variant(
                        store.store_id,
                        f"style-{i}",
                        color,
                        j,
                        label,
                        supplier,
                        launch,
                        cost,
                        price,
                        units,
                    )
                )
    return tuple(result)
