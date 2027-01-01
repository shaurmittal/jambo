"""A broken pair that somebody writes off.

One setting, writes_off, off by default. Without it a stolen pair and a broken one leave the same
trace: none, until a count finds one pair fewer. In a real shop somebody holds the broken shoe in
their hand. Many shops then take it off the stock at once and type in why.

With it each shop writes off a part of its broken pairs, always the same part. A shop that never
does is in the range. Whatever is not written off is found by a count, as before, and a stolen pair
always is. How many pairs break and how many are stolen does not change.

Every number is our assumption and none was measured. docs/world/BROKEN-PAIRS.md says more.
"""

from dataclasses import dataclass
from random import Random
from typing import Final

# Shops in which nobody ever writes off a broken pair.
NEVER: Final = 0.3
# In all others, the share of the broken pairs that somebody does.
SHARE: Final = (0.3, 0.95)
# What they type in. The only cause of a loss that a shop can see with its own eyes.
BROKEN: Final = "damage"


@dataclass(frozen=True, slots=True)
class WritesOff:
    """How often one shop writes off a broken pair. Hidden."""

    share: float

    def __post_init__(self) -> None:
        if type(self.share) not in (int, float) or not 0 <= self.share <= 1:
            raise ValueError(f"impossible way to write off: {self!r}")


def writes_off(seed: int, store_id: str) -> WritesOff:
    """One shop's draw, the same for the whole run."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    draw = Random(f"writes-off-v1/{seed}/{store_id}")
    never, share = draw.random() < NEVER, draw.uniform(*SHARE)
    return WritesOff(0.0 if never else share)


def is_written_off(rule: WritesOff, seed: int, store_id: str, loss_id: str, cause: str) -> bool:
    """Whether somebody writes off this loss when it happens.

    Each loss has a throw of its own, so one more or fewer moves no other.
    """
    if cause != BROKEN:
        return False
    return Random(f"writes-off-v1/{seed}/{store_id}/{loss_id}").random() < rule.share
