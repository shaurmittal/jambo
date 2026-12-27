"""Optional hidden store rules for style lifecycles, trends and markdowns."""

from dataclasses import dataclass
from random import Random
from typing import Literal

Mix = tuple[int, int, int, int]
Response = Literal["none", "linear", "saturating", "threshold"]


@dataclass(frozen=True, slots=True)
class ProductRules:
    trends: bool
    # Relative weights for basic, fad, slow-start and seasonal. None reuses legacy shapes.
    mix: Mix | None
    response: Response
    threshold_bps: int

    def __post_init__(self) -> None:
        if (
            type(self.trends) is not bool
            or self.response not in ("none", "linear", "saturating", "threshold")
            or type(self.threshold_bps) is not int
            or not 1 <= self.threshold_bps <= 10000
        ):
            raise ValueError("invalid product rules")
        if self.mix is not None and (
            not isinstance(self.mix, tuple)
            or len(self.mix) != 4
            or any(type(n) is not int or n < 0 for n in self.mix)
            or not any(self.mix)
        ):
            raise ValueError("invalid lifecycle mix")

    def multiplier(self, sensitivity: float, bps: int) -> float:
        """Apply the existing shopper sensitivity to a validated markdown."""
        if self.response == "none" or (self.response == "threshold" and bps < self.threshold_bps):
            return 1.0
        if self.response == "saturating":
            # Same initial slope as linear, half of the asymptotic lift at 25% off.
            return 1 + sensitivity * bps / (10000 + 4 * bps)
        return 1 + sensitivity * bps / 10000


def product_rules(seed: int, store_id: str) -> ProductRules:
    """Draw one hidden profile per store independently of traffic and buying."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(field: str) -> Random:
        return Random(f"product-v1/{seed}/{store_id}/{field}")

    return ProductRules(
        trends=draw("trends").choice((False, True)),
        mix=draw("mix").choice(
            ((1, 1, 1, 1), (7, 1, 1, 1), (1, 7, 1, 1), (1, 1, 7, 1), (1, 1, 1, 7))
        ),
        response=draw("response").choice(("none", "linear", "saturating", "threshold")),
        threshold_bps=draw("threshold").choice((1000, 2000, 3000)),
    )
