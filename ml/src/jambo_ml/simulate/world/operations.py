"""Store-specific eligibility for the runtime's four operational events."""

from dataclasses import dataclass
from random import Random
from typing import Final

HAPPENS_IN: Final = 0.8  # of stores, each of the four
# Of stores, how many take nothing back in a run with exchanges. Each run draws a share of its own.
# OUR ASSUMPTION, around the three in ten of a founder who knows shoe shops.
FINAL_SALE: Final = (0.2, 0.4)


@dataclass(frozen=True, slots=True)
class OperationRules:
    returns: bool = True
    shrinkage: bool = True
    receipt_errors: bool = True
    late_entries: bool = True

    def __post_init__(self) -> None:
        flags = (self.returns, self.shrinkage, self.receipt_errors, self.late_entries)
        if any(type(x) is not bool for x in flags):
            raise ValueError("operation switches must be boolean")

    def allowed_by(self, controls: "OperationRules") -> "OperationRules":
        """A disabled run switch always wins over a store draw."""
        return OperationRules(
            returns=self.returns and controls.returns,
            shrinkage=self.shrinkage and controls.shrinkage,
            receipt_errors=self.receipt_errors and controls.receipt_errors,
            late_entries=self.late_entries and controls.late_entries,
        )


def operation_rules(seed: int, store_id: str, *, swaps: bool = False) -> OperationRules:
    """Synthetic stress scenarios. Actual event rates stay in the shared runtime.

    swaps is for a run with exchanges.py, where a shop that swaps no size takes nothing back at
    all. It then has more such shops: the same ones as without it, and some more.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def enabled(event: str, share: float = HAPPENS_IN) -> bool:
        return Random(f"operations-v1/{seed}/{store_id}/{event}").random() < share

    return OperationRules(
        returns=enabled("returns", 1 - final_sale(seed) if swaps else HAPPENS_IN),
        shrinkage=enabled("shrinkage"),
        receipt_errors=enabled("receipt_errors"),
        late_entries=enabled("late_entries"),
    )


def final_sale(seed: int) -> float:
    """The share of the stores of this run that take nothing back, where the others swap sizes."""
    return Random(f"operations-v1/{seed}/final-sale").uniform(*FINAL_SALE)
