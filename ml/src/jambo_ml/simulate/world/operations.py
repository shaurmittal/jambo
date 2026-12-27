"""Store-specific eligibility for the runtime's four operational events."""

from dataclasses import dataclass
from random import Random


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


def operation_rules(seed: int, store_id: str) -> OperationRules:
    """Synthetic stress scenarios. Actual event rates stay in the shared runtime."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def enabled(event: str) -> bool:
        return Random(f"operations-v1/{seed}/{store_id}/{event}").random() < 0.8

    return OperationRules(
        returns=enabled("returns"),
        shrinkage=enabled("shrinkage"),
        receipt_errors=enabled("receipt_errors"),
        late_entries=enabled("late_entries"),
    )
