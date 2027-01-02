"""V2 visible-only purchasing. No private demand, weights, or supplier outcomes."""

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date
from fractions import Fraction
from itertools import groupby
from math import ceil, fsum, inf
from operator import itemgetter
from random import Random
from typing import Final

from .core_styles import SeasonBuy
from .habits import USUAL, HabitDraws, OwnerHabits, owner_habits
from .markdown_steps import (
    MarkdownSteps,
    Tagged,
    as_one_shoe,
    back_to_full_price,
    deeper,
    shoe_of,
)
from .merchant import Snapshot, Terms, by_hand, decide
from .nearest_box import nearest_boxes, takes_one_more
from .order_days import OrderDays, days_until, phase_of
from .owner_types import OwnerType
from .season_view import SeasonView
from .style_markdowns import StyleMarkdowns, markdowns_by_shoe
from .supply import Order
from .year_memory import Before

# No owner buys more than this many times the usual first buy of a style they believe in. A guard
# rail and an assumption, like every number of an owner here.
MOST_TIMES_USUAL = 6


@dataclass(frozen=True, slots=True)
class Buyer:
    review_days: int
    skip_probability: float
    launch_packs: int
    cash_buffer_bps: int
    keep_stocked: bool = True
    launch_buffer_days: int = 0
    adaptive: bool = False
    allowance_floor: bool = False
    flexible_launch: bool = False
    # Order the part of a refill that the money covers. Off, a refill is bought whole or not at all.
    partial_refills: bool = False
    # What is this owner's own in the rules of merchant.py.
    habits: OwnerHabits = USUAL
    # How far a first buy follows Line.belief: 0 not at all, 1 in full.
    belief_pull: float = 0.0
    # What the belief makes of a first buy on average over the range (average_times). What a store
    # sells of a size is an average too, so a buy that goes by it is told against this. 1: the
    # belief counts from the middle style, as it does for a buy of the usual packs.
    average_belief: float = 1.0
    # Size a first buy by what the store sells of the same size, and not by launch_packs. The
    # belief then works on that.
    first_buy_by_sales: bool = False
    # What the owner expects of the seasons (season_view.py). None: every month is like the last.
    # It works on refills, and on first buys that are sized by sales.
    seasons: SeasonView | None = None
    # One markdown for a style in a colour (style_markdowns.py). None: every size has its own.
    # Every Line then has to say what is marked down now.
    style_markdowns: StyleMarkdowns | None = None
    # What the owner does with a shoe that is marked down already (markdown_steps.py). None:
    # nothing. It needs style_markdowns, and Line.tag_days and Line.came_in.
    markdown_steps: MarkdownSteps | None = None
    # Units of each size in a first buy while the owner cannot tell what the store sells, instead of
    # launch_packs (usual_depth in level_shelves.py). None: launch_packs.
    first_units: Fraction | None = None
    # After a single sale, buy one back and no more (level_shelves.puts_one_back).
    one_back: bool = False
    # A buy goes to the nearest number of boxes and not always up (nearest_box.py). The number is
    # for how many of the everyday shoes this owner still rounds up. None: always up.
    nearest_box: float | None = None
    # On which evenings what is ordered (order_days.py). Every Line then needs its supplier.
    # None: each line has an evening of its own, every review_days.
    order_days: OrderDays | None = None

    def __post_init__(self) -> None:
        if (
            type(self.habits) is not OwnerHabits
            or type(self.seasons) not in (SeasonView, type(None))
            or type(self.style_markdowns) not in (StyleMarkdowns, type(None))
            or type(self.markdown_steps) not in (MarkdownSteps, type(None))
            or (self.markdown_steps is not None and self.style_markdowns is None)
            or type(self.one_back) is not bool
            or type(self.nearest_box) not in (int, float, type(None))
            or type(self.order_days) not in (OrderDays, type(None))
            or (self.nearest_box is not None and not 0 <= self.nearest_box <= 1)
            or type(self.adaptive) is not bool
            or type(self.flexible_launch) is not bool
            or type(self.partial_refills) is not bool
            or type(self.allowance_floor) is not bool
            or type(self.first_buy_by_sales) is not bool
            or type(self.first_units) not in (Fraction, type(None))
            or (self.first_units is not None and self.first_units <= 0)
            or type(self.launch_buffer_days) is not int
            or self.launch_buffer_days < 0
            or type(self.keep_stocked) is not bool
            or type(self.review_days) is not int
            or self.review_days < 1
            or type(self.launch_packs) is not int
            or self.launch_packs < 0
            or type(self.cash_buffer_bps) is not int
            or not 0 <= self.cash_buffer_bps <= 10000
            or not 0 <= self.skip_probability <= 1
            or type(self.belief_pull) not in (int, float)
            or not 0 <= self.belief_pull <= 1
            or type(self.average_belief) not in (int, float)
            or not 0 < self.average_belief < inf
        ):
            raise ValueError("invalid buyer policy")

    @property
    def orders_every_days(self) -> int:
        """How many days a refill has to last, on top of the wait for it."""
        rule = self.order_days
        return self.review_days if rule is None or not rule.on_fixed_days else rule.every_days

    def first_packs(
        self,
        belief: float | None,
        terms: Terms,
        enough: Fraction | None = None,
        *,
        one_more: bool = True,
    ) -> int:
        """The packs of each size in the first buy of a launch, and never fewer than are sold.

        The usual number, or as many as hold enough units when the owner knows how many that is.
        More or fewer of them by what the owner believes of the style. one_more is False for an
        owner who goes to the nearest number of boxes. The minimum still makes it one at least.
        """
        times = self._times(belief)
        if enough is None:
            enough = self.first_units
        elif belief is not None:
            times /= self.average_belief
        if enough is None:
            packs = round(self.launch_packs * times)
        elif one_more:
            packs = ceil(enough * Fraction(times) / terms.pack)
        else:
            packs = nearest_boxes(enough * Fraction(times), terms.pack)
        return max(packs, (terms.minimum + terms.pack - 1) // terms.pack)

    def _times(self, belief: float | None) -> float:
        """How many times the buy of the middle style this owner buys of one they believe so in."""
        if belief is None or not self.belief_pull:
            return 1
        return min(MOST_TIMES_USUAL, belief**self.belief_pull)

    def average_times(self, beliefs: Iterable[float]) -> float:
        """What a belief does to a buy on average over these styles, for average_belief.

        A belief of 1 is the middle style. A few hits lift the average far above it, for an owner
        who sees them coming. Pass the beliefs in the range that the store's sales come from.
        """
        times = [self._times(belief) for belief in beliefs]
        return fsum(times) / len(times) if times else 1.0


def buyer(
    seed: int,
    store_id: str,
    *,
    allowance_floor: bool = False,
    own_habits: bool = False,
    owner: OwnerType | None = None,
) -> Buyer:
    """Pass allowance_floor=True for the buffered run, omit for the previous runtime.

    With own_habits=True the owner has habits of their own (habits.py), and the four numbers of
    the buying routine are drawn from ranges and not from short lists. Every Snapshot must then
    look back over habits.look_back_days. With an owner's type as well (owner_types.py), those
    habits lean with it. Without own_habits a type changes nothing.
    """
    if own_habits:
        draws = HabitDraws(seed, store_id, owner)
        return Buyer(
            draws.by_ratio("review_days"),
            draws.share("skip_probability"),
            draws.by_ratio("launch_packs"),
            draws.evenly("cash_buffer_bps"),
            launch_buffer_days=14,
            adaptive=True,
            allowance_floor=allowance_floor,
            habits=owner_habits(seed, store_id, owner),
        )
    rng = Random(f"buyer-v2/{seed}/{store_id}")
    return Buyer(
        rng.choice((1, 3, 7, 14)),
        rng.choice((0, 0.1, 0.35)),
        rng.choice((1, 2, 4)),
        rng.choice((0, 1000, 3000)),
        launch_buffer_days=14,
        adaptive=True,
        allowance_floor=allowance_floor,
    )


@dataclass(frozen=True, slots=True)
class Line:
    visible: Snapshot
    terms: Terms
    # Supply only announced dates. None for an established variant.
    announced_launch: date | None = None
    # Carry across days, including after delivery, to prevent reordering a launch.
    launch_ordered: bool = False
    # How wanted the owner thinks this style and colour will be before it sells, 1 being usual
    # (believed_appeal in catalog_habits.py). It only sizes a first buy, for an owner with a
    # belief_pull. The owner's private judgement: never in a store's records. None: no opinion.
    belief: float | None = None
    # The owner has dropped this item (range_drops.py) and never orders it again. What is left is
    # still sold, counted and marked down.
    dropped: bool = False
    # What is taken off the price of this item now, in basis points. A campaign is not in it.
    marked_bps: int = 0
    # The days since that last changed, down or up. None: it never did.
    tag_days: int | None = None
    # A box brought some of it today.
    came_in: bool = False
    # The sales the owner looks back on were made out of this item's season, so they say nothing of
    # what it sells in one (core_styles.py).
    out_of_season: bool = False
    # How this item sold in its last season as the owner remembers it, 1 being usual. It goes before
    # the belief. The owner's private memory. None: the store never had a season of it.
    last_season: float | None = None
    # The most units a refill may be tonight, for a careful owner (careful_refills.py). None: no
    # limit. A first buy does not go by it.
    at_most: int | None = None
    # The buy for a season that is due tonight (core_styles.py). A first buy is then sized for that
    # season, and an item that comes back is bought again. None: none is due.
    season: SeasonBuy | None = None
    # Whom it is bought from, for an owner who orders on fixed days (order_days.py).
    supplier_id: str | None = None
    # What the size sold in the year before the days looked back on, for an owner who goes by that
    # too (year_memory.py). It only sizes a refill. None: they do not, or there is none.
    before: Before | None = None

    def __post_init__(self) -> None:
        if type(self.dropped) is not bool:
            raise ValueError("an item is dropped or it is not")
        if type(self.marked_bps) is not int or not 0 <= self.marked_bps < 10_000:
            raise ValueError("a markdown is from 0 to 9,999 basis points")
        if self.tag_days is not None and (type(self.tag_days) is not int or self.tag_days < 0):
            raise ValueError("a price tag changed some whole number of days ago")
        if self.at_most is not None and (type(self.at_most) is not int or self.at_most < 0):
            raise ValueError("a limit on a refill is a whole number from 0")
        belief = self.belief
        if belief is not None and (type(belief) not in (int, float) or not 0 < belief < inf):
            raise ValueError("a belief must be a number above 0")
        last = self.last_season
        if last is not None and (type(last) not in (int, float) or not 0 < last < inf):
            raise ValueError("what an owner remembers must be a number above 0")


def _size(line: Line) -> str:
    """The last part of store/style/colour/size."""
    return line.visible.variant_id.rpartition("/")[2]


def _known_to_sell(line: Line) -> bool:
    """For a launch, the runtime counts days_since_sale from the launch until the first sale.

    A vanished initial shipment alone is not evidence of sell-through.
    """
    launch, seen = line.announced_launch, line.visible
    return launch is None or seen.days_since_sale < (seen.as_of - launch).days


def _pace_by_size(lines: Sequence[Line]) -> dict[str, Fraction]:
    """What one item of a size sells in a day in stock, on average, by the store's own records.

    Of the items known to sell that had stock in the days the owner looks back on. All their
    sales over all their days, so an item that was there longer counts for more. It is an average
    and not the middle item, because in a quiet store the middle item of a size often sells
    nothing in four weeks. A size is left out when none of its items has been in stock for a
    week, or when none has sold: the owner cannot tell yet.

    An item out of its season says little of what a size sells, so it is asked only when no other
    item can tell.
    """
    now = _pace_of([line for line in lines if not line.out_of_season])
    return _pace_of(lines) | now if any(line.out_of_season for line in lines) else now


def _pace_of(lines: Sequence[Line]) -> dict[str, Fraction]:
    sold: Counter[str] = Counter()
    days: Counter[str] = Counter()
    a_week: set[str] = set()
    for line in lines:
        seen = line.visible
        stocked = seen.in_stock_days_28d
        if not _known_to_sell(line) or (stocked == 0 and not seen.sold_28d):
            continue
        size = _size(line)
        sold[size] += seen.sold_28d
        days[size] += seen.exposure_days
        if stocked is None or stocked >= 7:
            a_week.add(size)
    return {size: Fraction(sold[size], days[size]) for size in a_week if sold[size]}


# After this many days in stock an item's own sales count as much as what the owner thought of it
# before. OUR ASSUMPTION.
TRUSTS_AFTER: Final = 14


def how_a_season_went(
    *, sold: int, evenings: int, sizes: int, usual: float, before: float
) -> float:
    """How an item sold in a season that is over, 1 being usual, as its owner looks back on it.

    It is by the store's own records: what was sold, over the evenings on which a size was there,
    against what a size of the other items sold in the same months. So one that sold out early
    is not taken for a slow one. The less there was to see, the more the owner goes by what they
    thought before.
    """
    if min(sold, evenings) < 0 or sizes < 1 or not usual >= 0 or not 0 < before < inf:
        raise ValueError("impossible season")
    if usual == 0:
        return before
    known = sizes * TRUSTS_AFTER
    return (sold / usual + before * known) / (evenings + known)


def _for_the_season(season: SeasonBuy, pace: Fraction, day: date, policy: Buyer) -> Fraction:
    """The units of one size that this owner buys for a season, at this pace a day."""
    enough = pace * season.days * Fraction(season.depth)
    if policy.seasons is not None:
        look_back = policy.habits.look_back_days
        enough *= Fraction(policy.seasons.percent(day, look_back, season.days, season.starts), 100)
    return enough


def _bought_again(line: Line, paces: Mapping[str, Fraction], policy: Buyer) -> int | None:
    """The units to buy of an item that the store has had before, for the season that is due.

    What is there or on its way is taken off. 0: enough is there. None: the owner cannot tell yet
    what the store sells of this size, and waits.
    """
    season, pace, t = line.season, paces.get(_size(line)), line.terms
    if season is None or pace is None or line.visible.recorded < 0:
        return None
    # The owner has seen this item sell. The less they saw of it, the more they go by what the store
    # sells of the size, and by what they believe of the style.
    seen, times = line.visible, 1.0
    if line.last_season is not None:
        times = min(MOST_TIMES_USUAL, line.last_season)
    elif line.belief is not None and policy.belief_pull:
        times = policy._times(line.belief) / policy.average_belief
    sold, days = seen.sold_28d, seen.exposure_days
    if line.out_of_season or (seen.in_stock_days_28d == 0 and not sold):
        sold = days = 0
    own = (sold + pace * Fraction(times) * TRUSTS_AFTER) / (days + TRUSTS_AFTER)
    enough = _for_the_season(season, own, seen.as_of, policy)
    there = line.visible.recorded + line.visible.on_order
    if policy.nearest_box is not None:
        # Whoever has some left lets a small rest go. Whoever has none buys one box at least.
        boxes = nearest_boxes(enough - there, t.pack) if there < enough else 0
        if not boxes and there:
            return 0
        return max(boxes, ceil(Fraction(t.minimum, t.pack))) * t.pack
    missing = policy.first_packs(None, t, enough) * t.pack - there
    if missing <= 0:
        return 0
    return max(ceil(Fraction(missing, t.pack)), ceil(Fraction(t.minimum, t.pack))) * t.pack


@dataclass(frozen=True, slots=True)
class Plan:
    available_cents: int
    remaining_cents: int
    orders: tuple[Order, ...]
    deferred: tuple[str, ...]
    recounts: tuple[str, ...]
    discounts: tuple[tuple[str, int], ...]
    capped_refills: tuple[str, ...] = ()
    # Ordered tonight for fewer units than wanted, because the money did not cover all of them.
    trimmed: tuple[str, ...] = ()
    # What is still wanted of each item whose buy for a season was sized tonight, bought or not.
    season_wants: tuple[tuple[str, int], ...] = ()
    # What gets its full price back tonight. It is never in discounts too.
    full_price: tuple[str, ...] = ()

    @property
    def unfunded(self) -> tuple[str, ...]:
        """Orders rejected at allocation, refills blocked before it, then refills cut short."""
        return self.deferred + self.capped_refills + self.trimmed


def plan(
    seed: int,
    store_id: str,
    day: date,
    lines: Sequence[Line],
    policy: Buyer,
    *,
    cash_cents: int,
    due_cents: int,
    reserved_cents: int,
    sales_from: Sequence[Line] | None = None,
    looks_tonight: bool = False,
) -> Plan:
    """One daily review per store. Due and reservations must be disjoint.

    With looks_tonight the owner looks at each of these lines this evening, whatever the days on
    which they usually do: somebody else worked that out (owner_evenings.py).

    An owner with first_buy_by_sales reads what the store sells from sales_from, for a caller
    that asks about a part of the lines only. None: from lines.
    """
    if (
        not store_id
        or any(type(v) is not int for v in (cash_cents, due_cents, reserved_cents))
        or min(due_cents, reserved_cents) < 0
    ):
        raise ValueError("invalid cash inputs")
    available = (
        max(0, cash_cents - due_cents - reserved_cents) * (10000 - policy.cash_buffer_bps) // 10000
    )
    remaining = available
    candidates: list[tuple[int, int | Fraction, str, int, Terms]] = []
    capped = []
    counts = []
    discounts = []
    seen: set[str] = set()
    season_wants = {}
    steps, full_price = policy.markdown_steps, frozenset()
    paces = {}
    if policy.first_buy_by_sales or any(line.season is not None for line in lines):
        paces = _pace_by_size(lines if sales_from is None else sales_from)
    phases: dict[str | None, int] = {}
    if policy.order_days is not None and policy.order_days.on_fixed_days:
        brands = {line.supplier_id for line in lines}
        if None in brands:
            raise ValueError("an owner who orders on fixed days has to know whom from")
        phases = {brand: phase_of(policy.order_days, seed, store_id, brand) for brand in brands}

    def waits(line: Line, starts: date) -> bool:
        """Whether it goes on the brand's next order, which still comes in time for that day."""
        if line.supplier_id not in phases:
            return False
        later = days_until(policy.order_days, phases[line.supplier_id], day)
        return 0 < later <= (starts - day).days - line.terms.lead_days

    for line in lines:
        s, t = line.visible, line.terms
        vid = s.variant_id
        if s.as_of != day or not vid.startswith(store_id + "/") or vid in seen:
            raise ValueError("duplicate, wrong store or stale snapshot")
        seen.add(vid)
        launch = line.announced_launch
        if s.recorded < 0:
            counts.append(vid)
            continue
        if launch is not None and (launch - day).days > t.lead_days + policy.launch_buffer_days:
            continue
        if (
            launch is not None
            and not line.launch_ordered
            and not (s.recorded or s.on_order or s.sold_28d)
        ):
            if policy.launch_packs and not line.dropped and not waits(line, launch):
                pace, enough = paces.get(_size(line)), None
                if pace is not None and line.season is not None:
                    enough = _for_the_season(line.season, pace, day, policy)
                elif pace is not None:
                    # Until the first refill can be there: the wait this owner plans for, or the
                    # one seen when that is longer, and the days until the next review.
                    wait = (policy.habits.cover_pct * t.lead_days + 99) // 100
                    wait = max(wait, s.observed_lead_days or 0)
                    days = wait + policy.orders_every_days
                    enough = pace * days
                    if policy.seasons is not None:
                        look_back = policy.habits.look_back_days
                        percent = policy.seasons.percent(day, look_back, days, launch)
                        enough = enough * percent / 100
                more = policy.nearest_box is None or (
                    line.season is None
                    and takes_one_more(seed, vid.rpartition("/")[0], policy.nearest_box)
                )
                lots = policy.first_packs(line.belief, t, enough, one_more=more)
                # Protect launches still reachable by their announced date.
                slack = (launch - day).days - t.lead_days
                # A first buy is never called off by hand, or the launch would have nothing.
                first = lots * t.pack
                first = by_hand(seed, vid, day, first, t, policy.habits) or first
                if line.season is not None and pace is not None:
                    season_wants[vid] = first
                candidates.append((1 if slack >= 0 else 2, abs(slack), vid, first, t))
            continue
        if launch is not None and day < launch:
            continue
        again = None
        if not line.dropped and (line.season is None or not waits(line, line.season.starts)):
            again = _bought_again(line, paces, policy)
        if again == 0:
            season_wants[vid] = 0
        if again:
            again = by_hand(seed, vid, day, again, t, policy.habits) or again
            season_wants[vid] = again
            candidates.append((1, abs((line.season.starts - day).days), vid, again, t))
        established = _known_to_sell(line)
        proposal = decide(
            seed,
            s,
            t,
            review_days=policy.orders_every_days,
            skip_probability=policy.skip_probability,
            keep_stocked=policy.keep_stocked and established,
            adaptive=policy.adaptive,
            allowance_floor=policy.allowance_floor,
            habits=policy.habits,
            seasons=policy.seasons,
            marks_down=policy.style_markdowns is None,
            one_back=policy.one_back,
            at_most=line.at_most,
            before=line.before,
            phase=-day.toordinal() % policy.orders_every_days
            if looks_tonight
            else phases.get(line.supplier_id),
        )
        if line.marked_bps and steps is not None and steps.refills == "runs out":
            proposal = replace(proposal, order_units=0, over_budget=False)
        if proposal.over_budget and not line.dropped:
            capped.append(vid)
        if proposal.recount:
            counts.append(vid)
        if proposal.markdown_bps:
            discounts.append((vid, proposal.markdown_bps))
        if proposal.order_units and not line.dropped and not again:
            # Protect sellers and first buys before speculative shelf refills.
            priority = 0 if s.sold_28d else 3
            pace = Fraction(s.sold_28d, s.exposure_days)
            candidates.append((priority, -pace, vid, proposal.order_units, t))
    if policy.style_markdowns is not None:
        on_sale = [
            line for line in lines if line.announced_launch is None or line.announced_launch <= day
        ]
        tags = [Tagged(x.visible, x.marked_bps, x.tag_days, x.came_in) for x in on_sale]
        looks = {
            "review_days": 1 if looks_tonight else policy.review_days,
            "skip_probability": policy.skip_probability,
        }
        more = {}
        if steps is not None:
            full_price = back_to_full_price(tags, steps)
            tags = [tag for tag in tags if shoe_of(tag.seen.variant_id) not in full_price]
            if steps.by_shoe:
                tags = as_one_shoe(tags)
            share = policy.style_markdowns.quiet_share
            more = deeper(seed, day, tags, steps, quiet_share=share, **looks)
            # A shoe that has just got its full price back gets the time that a new one gets.
            tags = [
                replace(tag, seen=replace(tag.seen, days_since_sale=tag.quiet_days)) for tag in tags
            ]
        sizes = [(tag.seen, tag.bps) for tag in tags]
        found = markdowns_by_shoe(seed, day, sizes, policy.style_markdowns, policy.habits, **looks)
        discounts = list((dict(found) | more).items())
    caps = {line.visible.variant_id: line.visible.budget_cents for line in lines}
    orders = []
    deferred = []
    trimmed = []
    for priority, group in groupby(sorted(candidates), key=itemgetter(0)):
        # Give each first buy in this priority group a chance at one legal lot
        # before buying extra packs. Merge extras into the same PO line.
        split = policy.flexible_launch and priority in (1, 2)
        # Refills are what is not a first buy: sellers, then empty shelves.
        partial = policy.partial_refills and priority in (0, 3)
        extras = []
        for _, _, vid, target, t in group:
            units = ((t.minimum + t.pack - 1) // t.pack) * t.pack if split else target
            cost = units * t.unit_cents
            money = min(remaining, caps[vid])
            if partial and cost > money:
                packs = money // t.unit_cents // t.pack
                if t.valid(packs * t.pack):
                    units = packs * t.pack
                    cost = units * t.unit_cents
                    trimmed.append(vid)
            if cost > money:
                deferred.append(vid)
                continue
            if split and units < target:
                extras.append((len(orders), target - units, caps[vid] - cost))
            orders.append(Order(f"{day}/{vid}", vid, day, units, t))
            remaining -= cost
        for index, desired, headroom in extras:
            order = orders[index]
            terms = order.terms
            affordable = min(remaining, headroom) // terms.unit_cents
            extra = min(desired, affordable // terms.pack * terms.pack)
            if extra:
                orders[index] = replace(order, units=order.units + extra)
                remaining -= extra * terms.unit_cents
    return Plan(
        available,
        remaining,
        tuple(orders),
        tuple(deferred),
        tuple(sorted(counts)),
        tuple(sorted(discounts)),
        tuple(sorted(capped)),
        tuple(trimmed),
        season_wants=tuple(sorted(season_wants.items())),
        full_price=tuple(
            sorted(
                line.visible.variant_id
                for line in lines
                if line.marked_bps and shoe_of(line.visible.variant_id) in full_price
            )
        ),
    )
