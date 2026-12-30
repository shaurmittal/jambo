"""An owner's own habits: how far back they look, when they mark down, how they round.

Off by default. USUAL is the one owner every store had before this file, and the rules in
merchant.py, buying.py and promotions.py give the same answers for it as they always did.

Every range here is OUR ASSUMPTION. None was measured in a store or taken from a dataset. Each
one holds the value that every store has today, and is as wide as we could make it without an
end that a shop owner would call impossible.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from math import exp, log
from random import Random
from types import MappingProxyType
from typing import Final

from .owner_types import OwnerType, stream

# The lowest and the highest value a store can draw. See ml/docs/world/OWNER-HABITS.md.
RANGES: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {
        "markdown_after_days": (20, 180),
        "full_price_share": (0, 0.5),
        "markdown_bps": (500, 7000),
        "campaign_bps": (500, 6000),
        "campaign_review_days": (14, 56),
        "look_back_days": (14, 56),
        "cover_pct": (100, 170),
        "margin_pct": (0, 260),
        "quiet_days": (14, 56),
        "quiet_gaps_pct": (120, 350),
        "quiet_least_days": (2, 7),
        "recount_rest_days": (14, 56),
        "changes_share": (0, 0.5),
        "doubt_share": (0, 0.3),
        "doubt_days": (14, 90),
        # These four are fields of buying.Buyer and not of OwnerHabits.
        "review_days": (1, 21),
        "skip_probability": (0, 0.4),
        "launch_packs": (1, 6),
        "cash_buffer_bps": (0, 4000),
    }
)
# Where a careful owner's draw goes when owners come as types (owner_types.py): 1 is higher or more
# often, -1 is lower or less often. What is not named is no matter of care and is drawn as before.
# Where a habit has a part that says whether and a part that says how much, only one of the two
# leans: the careful are then more often among those who have it, and a second lean would shift
# how much those have. OUR ASSUMPTION, like the ranges.
LEANS: Final[Mapping[str, int]] = MappingProxyType(
    {
        "markdown_after_days": -1,
        "full_price_share": -1,
        "campaign_review_days": -1,
        "cover_pct": 1,
        "margin_pct": 1,
        "quiet_days": -1,
        "quiet_gaps_pct": -1,
        "quiet_least_days": -1,
        "recount_rest_days": -1,
        # It happens when the stream's number is low, so the careful follow the rule more often.
        # How much the others change (changes_share) is drawn as before.
        "follows_the_rule": -1,
        "review_days": -1,
        "skip_probability": -1,
        "launch_packs": -1,
        "cash_buffer_bps": 1,
    }
)
# How many stores in a hundred have an owner who always orders what the rule says.
FOLLOWS_THE_RULE_PCT: Final = 25
# Tens and dozens, and their halves. One owner in five has no number of the kind.
LIKED_NUMBERS: Final = (5, 6, 10, 12)
# Of the owners with a hand of their own, how many in a hundred have items they do not believe in.
DOUBTS_PCT: Final = 50
# A store's mildest discount is at most this deep, so that not all of them start at half price.
_MILDEST_BPS: Final = 3000


def _whole_percents(limits: object) -> bool:
    return limits is None or (
        isinstance(limits, tuple)
        and len(limits) == 2
        and all(type(bps) is int and bps % 100 == 0 for bps in limits)
        and 0 < limits[0] <= limits[1] < 10_000
    )


@dataclass(frozen=True, slots=True)
class OwnerHabits:
    """What one owner always does. The defaults are what every owner does today."""

    # Days without a sale before an item is marked down.
    markdown_after_days: int = 60
    # The share of such items that keep their full price all the same.
    full_price_share: float = 0.25
    # The mildest and deepest markdown. None: today's list of 0, 15, 25 and 40%, drawn evenly.
    markdown_bps: tuple[int, int] | None = None
    # The same for a campaign. None: today's list of 15, 25 and 40%.
    campaign_bps: tuple[int, int] | None = None
    # Days between two decisions about a campaign. Drawn here, used by the runtime.
    campaign_review_days: int = 28
    # How many days of sales the owner looks back on. Snapshot.look_back_days has to agree.
    look_back_days: int = 28
    # The wait the owner reckons with, as a percentage of the wait the supplier promised.
    cover_pct: int = 130
    # The safety margin, as a percentage of the square root of the units to cover.
    margin_pct: int = 130
    # Days without a sale after which an item is always counted.
    quiet_days: int = 28
    # Before that it is counted when this much of its usual time between two sales has passed,
    # as a percentage, and at least so many days.
    quiet_gaps_pct: int = 200
    quiet_least_days: int = 3
    # Days before the same item is counted again. Drawn here, used by the runtime.
    recount_rest_days: int = 28
    # The owner's hand: the share of orders that are not what the rule says ...
    changes_share: float = 0.0
    # ... the number such an order is rounded to (1: none, it is one pack more or less) ...
    round_to: int = 1
    # ... and the share of slow items not reordered for a while, and how long that lasts.
    doubt_share: float = 0.0
    doubt_days: int = 30

    def __post_init__(self) -> None:
        at_least = {
            "markdown_after_days": 1,
            "campaign_review_days": 1,
            "look_back_days": 7,  # Snapshot.exposure_days never divides by less than a week
            "cover_pct": 100,
            "margin_pct": 0,
            "quiet_days": 1,
            "quiet_gaps_pct": 1,
            "quiet_least_days": 1,
            "recount_rest_days": 1,
            "round_to": 1,
            "doubt_days": 1,
        }
        shares = (self.full_price_share, self.changes_share, self.doubt_share)
        if (
            any(
                type(getattr(self, name)) is not int or getattr(self, name) < least
                for name, least in at_least.items()
            )
            or any(type(share) not in (int, float) or not 0 <= share <= 1 for share in shares)
            or not all(_whole_percents(x) for x in (self.markdown_bps, self.campaign_bps))
        ):
            raise ValueError("invalid owner habits")

    @property
    def follows_the_rule(self) -> bool:
        """Whether this owner always orders exactly what the rule says."""
        return not (self.changes_share or self.doubt_share)


USUAL: Final = OwnerHabits()


def percent_off(rng: Random, limits: tuple[int, int]) -> int:
    """A discount in whole percents between the two limits, both included, in basis points."""
    return 100 * rng.randint(limits[0] // 100, limits[1] // 100)


@dataclass(frozen=True, slots=True)
class HabitDraws:
    """One store's draws. Each habit has a random stream of its own, so one more habit later
    changes none of these, and none of them changes a draw made anywhere else."""

    seed: int
    store_id: str
    # The owner's type. None: no habit knows of another, as before.
    owner: OwnerType | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.store_id, str) or not self.store_id.strip():
            raise ValueError("missing store identity")

    def rng(self, name: str) -> Random:
        key = f"owner-habits-v1/{self.seed}/{self.store_id}/{name}"
        return stream(key, self.owner, LEANS.get(name, 0))

    def evenly(self, name: str) -> int:
        """A whole number, every one in the range as likely as any other."""
        low, high = RANGES[name]
        return self.rng(name).randint(int(low), int(high))

    def by_ratio(self, name: str) -> int:
        """A whole number, half as long being as likely as twice as long. For times and sizes."""
        low, high = RANGES[name]
        return min(int(high), int(exp(self.rng(name).uniform(log(low), log(high + 1)))))

    def share(self, name: str) -> float:
        """A share, to a tenth of a percent."""
        return round(self.rng(name).uniform(*RANGES[name]), 3)

    def limits(self, name: str) -> tuple[int, int]:
        """The mildest and the deepest discount a store gives."""
        low, high = (int(bps) for bps in RANGES[name])
        rng = self.rng(name)
        mildest = percent_off(rng, (low, _MILDEST_BPS))
        return mildest, percent_off(rng, (mildest, high))

    def happens(self, name: str, pct: int) -> bool:
        return self.rng(name).random() * 100 < pct


def owner_habits(seed: int, store_id: str, owner: OwnerType | None = None) -> OwnerHabits:
    """The habits of one store's owner, the same for the whole run.

    With an owner's type (owner_types.py) the habits named in LEANS lean with it.
    """
    draws = HabitDraws(seed, store_id, owner)
    by_the_rule = draws.happens("follows_the_rule", FOLLOWS_THE_RULE_PCT)
    doubts = not by_the_rule and draws.happens("doubts", DOUBTS_PCT)
    return OwnerHabits(
        markdown_after_days=draws.by_ratio("markdown_after_days"),
        full_price_share=draws.share("full_price_share"),
        markdown_bps=draws.limits("markdown_bps"),
        campaign_bps=draws.limits("campaign_bps"),
        campaign_review_days=draws.by_ratio("campaign_review_days"),
        look_back_days=draws.by_ratio("look_back_days"),
        cover_pct=draws.evenly("cover_pct"),
        margin_pct=draws.evenly("margin_pct"),
        quiet_days=draws.by_ratio("quiet_days"),
        quiet_gaps_pct=draws.by_ratio("quiet_gaps_pct"),
        quiet_least_days=draws.by_ratio("quiet_least_days"),
        recount_rest_days=draws.by_ratio("recount_rest_days"),
        changes_share=0.0 if by_the_rule else draws.share("changes_share"),
        round_to=1 if by_the_rule else draws.rng("round_to").choice((1, *LIKED_NUMBERS)),
        doubt_share=draws.share("doubt_share") if doubts else 0.0,
        doubt_days=draws.by_ratio("doubt_days"),
    )
