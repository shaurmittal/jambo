"""Synthetic assortment. All draws are stress-test assumptions."""

from collections import defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from math import exp, log, sqrt
from random import Random

from .business import Store
from .catalog_habits import USUAL, CatalogHabits, believed_appeal
from .collections import CollectionRule, LessNew, collection_rule, collections_in_run
from .line_sheets import LineSheets, names_for, taken
from .size_runs import ALWAYS_THERE, SizeRuns, always_there, comes_in, owners_guess, size_runs

# A range drawn for the store. All four are assumptions and come from no real store.
RANGE_BASE = 1.2  # times the root of the weekly requests: 12 styles at 100, as the usual rule gives
RANGE_SPREAD = 0.4  # of the store's own factor, in the logarithm: most are 0.45 to 2.2
FEWEST_STYLES = 2  # a guard rail that few stores should touch
MOST_STYLES = 120  # likewise

# With shop_sizes. Ishnoor decided on 28 Dec 2026: 65% smaller shops with 50 to 100 styles, 35%
# mid-sized ones with 85 to 170, and exceptions on both sides. Which shops are mid-sized and how
# many exceptions there are is our assumption.
SMALLER = (50, 100)
MID_SIZED = (85, 170)
# How often a store is mid-sized, by its visits a week. As many stores are drawn from each of the
# three bands of business.py, so together it is 35%: a busy shop is more often a larger one.
MID_SIZED_SHARE = ((150, 0.15), (600, 0.35), (float("inf"), 0.55))
# Exceptions: 7 stores in 100 on each side (the founders, 28 Dec 2026). How far they go is ours.
# These two are what is drawn. A shop too quiet for its kind gets the next smaller one, and with
# those it comes to 7 and 7.
FAR_FEWER, FAR_FEWER_SHARE = (15, 50), 0.042
FAR_MORE, FAR_MORE_SHARE = (170, 300), 0.08
# No shop opens with more than this many weeks of sales only to have one of every size.
WEEKS_OF_SINGLES = 40
# With fits_sales: no more than the weeks this owner means to hold, give or take, and the least is
# for a new shop whose owner means to begin with next to nothing.
FITS_GIVE_OR_TAKE = (0.7, 1.2)
LEAST_WEEKS_OF_SINGLES = 8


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
    # The day the store hears of the item. None: it has known since before the run.
    announced: date | None = None

    @property
    def variant_id(self) -> str:
        return f"{self.store_id}/{self.style_id}/{self.color}/{self.size}"


def _buying_weights(seed: int, store: Store) -> tuple[float, ...]:
    """A persistent store-level sizing error cannot average away across many styles."""
    rng = Random(f"opening-mix-v2/{seed}/{store.store_id}")
    count = len(store.size_weights)
    center = rng.uniform(0.5, count - 1.5)
    width = rng.uniform(0.9, 2.2)
    prior = [2 ** (-(((i - center) / width) ** 2)) for i in range(count)]
    total = sum(prior)
    confidence = rng.choice((0.25, 0.5, 0.75))
    return tuple(
        confidence * actual + (1 - confidence) * guess / total
        for actual, guess in zip(store.size_weights, prior, strict=True)
    )


def _weekly_requests(seed: int, store: Store) -> float:
    # Import here because shopper uses Variant in its public signature.
    from .shopper import preferences

    return store.weekly_visits * preferences(seed, store).conversion


@dataclass(frozen=True)
class RangeDraw:
    """How a store came to its number of styles. Hidden truth, never a merchant input."""

    weekly_requests: float  # actual baseline for the private manifest, before owner error
    factor: float  # the store's own breadth. A specialist is under 1, a generalist over 1
    wanted: int  # before the limits
    styles: int  # after them
    moved: bool  # a limit changed it
    shop: str | None = None  # "smaller", "mid-sized" or "exception", with shop_sizes


def _limited(weekly: float, factor: float, wanted: int, low: int, high: int) -> RangeDraw:
    styles = max(low, min(high, wanted))
    return RangeDraw(weekly, factor, wanted, styles, styles != wanted)


def usual_range(seed: int, store: Store, *, habits: CatalogHabits = USUAL) -> RangeDraw:
    """The range proportional to the traffic the owner expects."""
    weekly = _weekly_requests(seed, store)
    return _limited(weekly, 1.0, round(24 * weekly * habits.traffic_guess / 200), 6, 24)


def drawn_range(seed: int, store: Store, *, habits: CatalogHabits = USUAL) -> RangeDraw:
    """A range of the store's own, around a base that grows more slowly than its traffic."""
    weekly = _weekly_requests(seed, store)
    factor = Random(f"range-v1/{seed}/{store.store_id}").lognormvariate(0, RANGE_SPREAD)
    wanted = round(RANGE_BASE * sqrt(weekly * habits.traffic_guess) * factor)
    return _limited(weekly, factor, wanted, FEWEST_STYLES, MOST_STYLES)


def sized_range(
    seed: int,
    store: Store,
    *,
    habits: CatalogHabits = USUAL,
    own_sizes: bool = False,
    fits_sales: bool = False,
    place: float | None = None,
) -> RangeDraw:
    """The range of a smaller or a mid-sized shop, or of an exception.

    The stock stays the weeks the owner wants to cover, times what they expect to sell. So how
    many of a size a store holds follows from this, and a busy store holds more of each.

    With fits_sales a shop too quiet for its kind has as many styles as the stock it means to hold
    is enough for, one pair of a size. Without it that is 40 weeks of sales for everybody.

    place says where between the fewest and the most shoes of its kind a shop is, from 0 to 1
    (stocks_as_meant.py). None: it is drawn.
    """

    def draw(name: str) -> Random:
        return Random(f"shop-sizes-v1/{seed}/{store.store_id}/{name}")

    weekly = _weekly_requests(seed, store)
    # The most styles whose single units the store sells in time: _opening_depth the other way
    # round. It is part of the draw and does not cut one off, so no two quiet shops end up on it.
    of_one_color = _opening_depth(seed, store, weekly, 1, replace(habits, cover_weeks=1))
    of_one_color *= WEEKS_OF_SINGLES / habits.traffic_guess
    singles = ALWAYS_THERE[store.segment] if own_sizes else len(store.size_weights)
    if fits_sales:
        # All the colours are there on the first day (steady_start).
        weeks = max(LEAST_WEEKS_OF_SINGLES, habits.cover_weeks or WEEKS_OF_SINGLES)
        weeks *= draw("fits").uniform(*FITS_GIVE_OR_TAKE)
        most = max(FEWEST_STYLES, int(of_one_color * weeks / WEEKS_OF_SINGLES / singles))
    else:
        most = max(FEWEST_STYLES, int(1 + (of_one_color / singles - 1) * 3 / 2))
    kinds = [FAR_FEWER, SMALLER, MID_SIZED, FAR_MORE]
    share = next(share for below, share in MID_SIZED_SHARE if store.weekly_visits < below)
    kind = MID_SIZED if draw("size").random() < share else SMALLER
    exception = draw("exception").random()
    if exception < FAR_FEWER_SHARE:
        kind = FAR_FEWER
    elif exception < FAR_FEWER_SHARE + FAR_MORE_SHARE:
        kind = FAR_MORE
    while kind[0] >= most and kind != FAR_FEWER:
        kind = kinds[kinds.index(kind) - 1]
    low, high = min(kind[0], most), min(kind[1], most)
    # Half as many is as likely as twice as many.
    if place is None:
        styles = round(exp(draw("styles").uniform(log(low), log(high))))
    else:
        styles = round(exp(log(low) + place * log(high / low)))
    shop = {SMALLER: "smaller", MID_SIZED: "mid-sized"}.get(kind, "exception")
    return RangeDraw(weekly, 1.0, styles, styles, moved=False, shop=shop)


def _opening_depth(
    seed: int,
    store: Store,
    weekly: float,
    styles: int,
    habits: CatalogHabits,
    steady_start: bool = False,
) -> float:
    """Expected units per style-colour at the chosen reference breadth."""
    weeks = habits.cover_weeks
    if weeks is None:
        weeks = Random(f"opening-cover-v2/{seed}/{store.store_id}").uniform(6, 10)
    # What the owner reckons with, which only without habits is what will come.
    weekly *= habits.traffic_guess
    # Style zero always launches, each remaining colour launches by opening with probability 2/3.
    # With a steady start all of them have. Two colours on average, without habits. Approximate the
    # anchor's protection using mean size share.
    colors = habits.colors_on_average * (styles if steady_start else 1 + (styles - 1) * 2 / 3)
    ranged = 1 - (0.15 + 0.4) / 3 * (1 - 1 / len(store.size_weights))
    return weekly * weeks / (colors * ranged * 0.88)


def _limit_opening(
    seed: int,
    store: Store,
    weekly: float,
    rows: list[Variant],
    keep: int = 0,
    meant_weeks: float | None = None,
) -> list[Variant]:
    """Limit the realized total before reallocating stock within each size.

    Every line that opens with something keeps this many units of it.

    A single exact ceiling would reveal weekly demand for every capped store.
    Vary it privately from the longest usual buying horizon to one year.

    meant_weeks is what the owner means to hold, which is their own draw and a secret too. One pair
    of every size comes to more than that in a small shop, and there the deep lines give way.
    """
    total = sum(row.opening_units for row in rows)
    if total <= (40 if meant_weeks is None else meant_weeks) * weekly:
        return rows
    weeks = meant_weeks
    if weeks is None:
        weeks = Random(f"opening-limit-v1/{seed}/{store.store_id}").uniform(40, 52)
    budget = int(weekly * weeks)
    if total <= budget:
        return rows
    kept = [min(row.opening_units, keep) for row in rows]
    spare, total = max(0, budget - sum(kept)), total - sum(kept)
    if not total:
        return rows
    shares = [
        divmod((row.opening_units - least) * spare, total)
        for row, least in zip(rows, kept, strict=True)
    ]
    remainder = spare - sum(q for q, _ in shares)
    order = sorted(range(len(rows)), key=lambda i: (-shares[i][1], rows[i].variant_id))
    extra = set(order[:remainder])
    return [
        replace(row, opening_units=kept[i] + shares[i][0] + (i in extra))
        for i, row in enumerate(rows)
    ]


def _informed_opening(
    seed: int, rows: list[Variant], habits: CatalogHabits = USUAL, shallow: bool = False
) -> tuple[Variant, ...]:
    """Reassign part of each size's stock using a noisy proxy for style appeal.

    With an eye of the owner's own, the part is as large as the eye is good, and it goes to the
    styles that the owner believes in.

    shallow is for a store with a few of each size. Rounding down would leave nearly nothing to
    move there, so what is lost by it is moved now and then instead.
    """
    # A common synthetic cause for opening stock and shoppers, never a merchant input.
    from .lifecycle import lifecycle

    eye = habits.eye

    def movable(row: Variant) -> int:
        # Leave ceil(n/2) on every stocked line, or at least one. No empty size becomes available.
        units = row.opening_units
        if shallow:
            luck = Random(f"opening-move-v1/{seed}/{row.variant_id}").random()
            return int((units - 1) * (0.5 if eye is None else eye) + luck)
        return units // 2 if eye is None else min(units - 1, int(units * eye))

    by_size: dict[int, list[int]] = defaultdict(list)
    for i, row in enumerate(rows):
        if row.opening_units:
            by_size[row.size_index].append(i)
    result = rows.copy()
    for indices in by_size.values():
        pool = sum(movable(rows[i]) for i in indices)
        if not pool:
            continue
        weights = {}
        for i in indices:
            row = rows[i]
            key = seed, row.store_id, row.style_id, row.color
            if eye is None:
                appeal = lifecycle(*key).appeal
            else:
                appeal = believed_appeal(*key, eye, spread=habits.appeal_spread)
            weights[i] = row.opening_units * round(appeal * 1_000_000)
        total = sum(weights.values())
        shares = {i: divmod(pool * w, total) for i, w in weights.items()}
        leftover = pool - sum(q for q, _ in shares.values())
        ranked = sorted(indices, key=lambda i: (-shares[i][1], rows[i].variant_id))
        for rank, i in enumerate(ranked):
            row = rows[i]
            kept = row.opening_units - movable(row)
            units = kept + shares[i][0] + (rank < leftover)
            result[i] = replace(row, opening_units=units)
    return tuple(result)


def stock_in_season(
    rows: Sequence[Variant], wanted: Mapping[tuple[str, str], float]
) -> tuple[Variant, ...]:
    """The same opening stock, with less of what is out of its season on the first day.

    wanted is how wanted the owner thinks each style in a colour is that day, 1 in its season.
    Within a size, units go from what is little wanted to what is wanted. Every line that opens with
    something keeps one, because no store sells out of all its old stock, and no line gets a first.
    What is not wanted at all (0) opens with nothing. That is for a shop that opens today and has no
    old stock. Nothing else gets those units: what they cost was not spent (not_spent_cents).
    """
    by_size: dict[int, list[int]] = defaultdict(list)
    result = list(rows)
    for i, row in enumerate(rows):
        if row.opening_units and not wanted[row.style_id, row.color]:
            result[i] = replace(row, opening_units=0)
        elif row.opening_units:
            by_size[row.size_index].append(i)
    for indices in by_size.values():
        pool = sum(rows[i].opening_units - 1 for i in indices)
        weights = {
            i: (rows[i].opening_units - 1)
            * round(wanted[rows[i].style_id, rows[i].color] * 1_000_000)
            for i in indices
        }
        total = sum(weights.values())
        if not total:
            continue
        shares = {i: divmod(pool * weight, total) for i, weight in weights.items()}
        leftover = pool - sum(whole for whole, _ in shares.values())
        ranked = sorted(indices, key=lambda i: (-shares[i][1], rows[i].variant_id))
        for rank, i in enumerate(ranked):
            units = 1 + shares[i][0] + (rank < leftover)
            result[i] = replace(rows[i], opening_units=units)
    return tuple(result)


def not_spent_cents(drawn: Sequence[Variant], opens_with: Sequence[Variant]) -> int:
    """What a shop that opens today still has, since it bought nothing that is out of season.

    drawn is its range before stock_in_season, and opens_with after it. It is the cost of all that
    it opens without.
    """
    return sum(
        old.opening_units * old.cost_cents
        for old, new in zip(drawn, opens_with, strict=True)
        if not new.opening_units
    )


def _style_rows(
    key: str,
    store: Store,
    start: date,
    number: int,
    labels: tuple[str, ...],
    typical: float,
    mix: tuple[float, ...],
    habits: CatalogHabits,
    arrives: date | None = None,
    announced: date | None = None,
    one_of_each: bool = False,
    steady_start: bool = False,
    comes: tuple[int, ...] | None = None,
    name: str | None = None,
) -> list[Variant]:
    """Every row of one style, drawn from its key.

    With arrives, all its colours launch on that day, after the opening, so it opens with nothing.
    The draws stay in one order for both, because a draw more or less would move every run. With
    habits of the store's own too: a habit makes something of a draw, or has a stream of its own.
    With a steady start what would launch in the first 60 days is there on the first.
    With comes, the style has only these places of labels, and mix is made to fit them.
    With name it is called that, and not by its number.
    """
    places, sure = range(len(labels)), [True] * len(labels)
    if comes is not None:
        share = sum(mix[j] for j in comes)
        sure = always_there(store.segment, [mix[j] for j in comes])
        places, labels = comes, tuple(labels[j] for j in comes)
        mix = tuple(mix[j] / share for j in comes)
    rng = Random(key)
    supplier = habits.supplier(key, f"supplier-{rng.randrange(4)}")
    cost = habits.cost(rng.randint(500, 12000))
    price = habits.list_price(key, round(cost * rng.uniform(*habits.markup)), cost)
    rows = []
    for color in habits.colors(key, rng.randint(1, 3)):
        draw = Random(f"{key}/{color}")
        offset = 0 if number == 0 else draw.choice((0, draw.randint(-180, -1), draw.randint(1, 60)))
        gaps = draw
        if steady_start and offset > 0:
            # The sizes that it lacks on the first day come from a stream of its own, since without
            # a steady start there is no such throw and the other sizes would move.
            offset, gaps = 0, Random(f"steady-start-v1/{key}/{color}")
        launch = start + timedelta(days=offset) if arrives is None else arrives
        depth = typical * draw.choice((0.4, 0.8, 1.2, 1.6))
        omit = draw.choice((0.0, 0.15, 0.4))
        anchor = draw.randrange(len(labels))
        # Independent rounding avoids wiping out tiny stores or shifting assortment draws.
        rounding = Random(f"opening-round-v2/{key}/{color}")
        for j, label in enumerate(labels):
            if j != anchor and draw.random() < omit:
                continue
            units = int(depth * mix[j] * draw.uniform(0.3, 1.7) + rounding.random())
            if one_of_each and sure[j]:
                # Who holds two of a size does not leave out the ends of the size run.
                units = max(1, units)
            if launch > start or gaps.random() < 0.12:
                units = 0
            rows.append(
                Variant(
                    store.store_id,
                    name or f"style-{number}",
                    color,
                    places[j],
                    label,
                    supplier,
                    launch,
                    cost,
                    price,
                    units,
                    announced,
                )
            )
    return rows


def _for_the_same_money(
    opening: tuple[Variant, ...], before: tuple[Variant, ...], start: date
) -> tuple[Variant, ...]:
    """A steady start for what the store's opening stock costs without one.

    Shoes in a small store hold one pair of a size and cannot get thinner. So for the same money
    its owner has fewer shoes, and not more stock: of those that would have come in the first 60
    days some are not in the range at all.
    """

    def worth(rows: tuple[Variant, ...]) -> int:
        return sum(row.opening_units * row.cost_cents for row in rows)

    late: dict[tuple[str, str], int] = {}
    for row, old in zip(opening, before, strict=True):
        if old.launch > start:
            shoe = row.style_id, row.color
            late[shoe] = late.get(shoe, 0) + row.opening_units * row.cost_cents
    over = worth(opening) - worth(before)
    gone = set()
    for shoe in reversed(late):
        if 0 < late[shoe] < 2 * over:  # without it the store is nearer to what it had
            over -= late[shoe]
            gone.add(shoe)
    return tuple(row for row in opening if (row.style_id, row.color) not in gone)


def _picked(
    seed: int,
    sheets: LineSheets | None,
    instead: Sequence[str],
    habits: CatalogHabits,
    number: int,
    shown: Callable[[str | None], list[Variant]],
) -> tuple[list[Variant], list[Variant]]:
    """What a shop takes for one place in its range, and what it passes over (line_sheets.py).

    shown gives every row of one of the shoes by its name. None is the one without line sheets.
    """
    if sheets is None:
        return shown(None), []
    rows = {name: shown(name) for name in names_for(sheets, number)}
    # By the colour that is shown first. By all of them, those with few or with many would win.
    believed = {
        name: believed_appeal(
            seed,
            sizes[0].store_id,
            name,
            sizes[0].color,
            habits.eye or 0,
            spread=habits.appeal_spread,
        )
        for name, sizes in rows.items()
    }
    mine = taken(believed, instead)
    return rows[mine], [row for name, sizes in rows.items() if name != mine for row in sizes]


def catalog(
    seed: int,
    store: Store,
    start: date,
    styles: int | None = 24,
    *,
    informed_opening: bool | None = None,
    own_range: bool = False,
    days: int | None = None,
    collections: bool = False,
    renews: CollectionRule | None = None,
    less_new: LessNew | None = None,
    habits: CatalogHabits = USUAL,
    shop_sizes: bool = False,
    steady_start: bool = False,
    when_the_trade_delivers: bool = False,
    for_the_cold: float = 0.5,
    own_sizes: bool = False,
    fits_sales: bool = False,
    place: float | None = None,
    sheets: LineSheets | None = None,
    instead: Sequence[str] = (),
    passed: list[Variant] | None = None,
) -> tuple[Variant, ...]:
    """None sizes the range to traffic, and own_range draws it for the store instead.

    With shop_sizes the draw is that of a smaller or a mid-sized shop (sized_range), and the store
    has a few of every size. It is another way to draw a range of its own, so it needs own_range.

    Informed opening redistributes units across styles.

    With collections, the styles that the store hears of in a run of this many days come after
    the opening range (collections.py), also those that launch after it. The rows of the opening
    range stay as they are without it. renews says how much comes and how often (keeps_up.py). None:
    what collection_rule draws. less_new is the time in which the store lets its range run down.

    Without steady_start a third of the opening range goes on sale within the first 60 days, in
    every store, and nothing else is new until then. With it the whole opening range is there on
    the first day, for the same money, and what is new after it comes with the store's own
    collections, also in the first 60 days.

    With when_the_trade_delivers the collections come in late winter and late summer, with smaller
    ones between, and the part for_the_cold of their styles in the second half of the year.

    With own_sizes a style is for men, women or children and comes in the sizes of that run
    (size_runs.py). The store has to be the one that with_size_runs gives.

    With fits_sales a quiet shop has no more styles than its stock is enough for (sized_range).
    place is where it stands among the shops of its kind, and needs fits_sales.

    habits are the store's own (catalog_habits.py): how dear it is, how it prices, whom it buys
    from, and how deep and how well it buys. They hold for the styles of collections too.

    With sheets there are more shoes than places, and the owner picks by their own eye
    (line_sheets.py). instead names shoes of collections that are taken whatever the owner thinks.
    What the collections show and the shop does not take is added to passed, if that is given.
    """
    if type(own_range) is not bool:
        raise ValueError("own_range must be a boolean")
    if own_range and styles is not None:
        raise ValueError("own_range draws the number of styles, so styles must be None")
    if type(shop_sizes) is not bool:
        raise ValueError("shop_sizes must be a boolean")
    if shop_sizes and not own_range:
        raise ValueError("shop_sizes needs own_range")
    if type(own_sizes) is not bool:
        raise ValueError("own_sizes must be a boolean")
    if type(steady_start) is not bool:
        raise ValueError("steady_start must be a boolean")
    if type(fits_sales) is not bool:
        raise ValueError("fits_sales must be a boolean")
    if renews is not None and not collections:
        raise ValueError("renews is about what collections bring")
    if less_new is not None and not collections:
        raise ValueError("less_new is about what collections bring")
    if fits_sales and not shop_sizes:
        raise ValueError("fits_sales needs shop_sizes")
    if place is not None and not (fits_sales and 0 <= place <= 1):
        raise ValueError("place is from 0 to 1, and needs fits_sales")
    if type(collections) is not bool:
        raise ValueError("collections must be a boolean")
    if type(habits) is not CatalogHabits:
        raise ValueError("habits must be CatalogHabits")
    if days is not None and (type(days) is not int or days < 1):
        raise ValueError("days must be a positive integer or None")
    if when_the_trade_delivers and not collections:
        raise ValueError("when_the_trade_delivers is about collections")
    if collections and days is None:
        raise ValueError("collections needs the days of the run")
    if informed_opening is None:
        informed_opening = styles is None
    if type(informed_opening) is not bool:
        raise ValueError("informed_opening must be a boolean")
    weekly = _weekly_requests(seed, store)
    adaptive = styles is None
    if styles is None:
        draw = sized_range if shop_sizes else drawn_range if own_range else usual_range
        own = (
            {"own_sizes": own_sizes, "fits_sales": fits_sales, "place": place} if shop_sizes else {}
        )
        styles = draw(seed, store, habits=habits, **own).styles
    if type(styles) is not int or styles < 1:
        raise ValueError("styles must be a positive integer or None")
    labels = (
        ("6", "7", "8", "9", "10", "11", "12")
        if store.segment == "footwear"
        else ("XS", "S", "M", "L", "XL")
    )
    runs: SizeRuns | None = size_runs(seed, store) if own_sizes else None
    if runs is not None:
        labels = runs.labels
    if len(labels) != len(store.size_weights) or (runs and runs.weights != store.size_weights):
        raise ValueError("size count mismatch")
    if runs is None:
        mix = _buying_weights(seed, store)
    else:
        mix = owners_guess(seed, store.store_id, runs)

    def comes(number: int) -> tuple[int, ...] | None:
        return None if runs is None else comes_in(seed, store.store_id, runs, number)

    def opening_range(steady: bool) -> tuple[float, tuple[Variant, ...]]:
        typical = _opening_depth(seed, store, weekly, styles if adaptive else 24, habits, steady)
        result = []
        for i in range(styles):
            key = f"catalog-v1/{seed}/{store.store_id}/{i}"

            def opens_with(name: str | None, key: str = key, i: int = i) -> list[Variant]:
                return _style_rows(
                    _key_of(key, i, name),
                    store,
                    start,
                    i,
                    labels,
                    typical,
                    mix,
                    habits,
                    one_of_each=shop_sizes,
                    steady_start=steady,
                    comes=comes(i),
                    name=name,
                )

            result.extend(_picked(seed, sheets, (), habits, i, opens_with)[0])
        if habits.cover_weeks is not None:
            meant = habits.cover_weeks * habits.traffic_guess if fits_sales else None
            result = _limit_opening(
                seed, store, weekly, result, keep=int(shop_sizes), meant_weeks=meant
            )
        if informed_opening:
            return typical, _informed_opening(seed, result, habits, shallow=shop_sizes)
        return typical, tuple(result)

    typical, opening = opening_range(False)
    if steady_start:
        before = opening
        typical, opening = opening_range(True)
        opening = _for_the_same_money(opening, before, start)
    if not collections:
        return opening
    rule = collection_rule(seed, store.store_id) if renews is None else renews
    added = []
    number = styles
    for arriving in collections_in_run(
        seed,
        store.store_id,
        rule,
        styles,
        start,
        days,
        steady_start=steady_start,
        when_the_trade_delivers=when_the_trade_delivers,
        for_the_cold=for_the_cold,
        less=less_new,
    ):
        announced = arriving.day - timedelta(days=rule.notice_days)
        for _ in range(arriving.styles):
            key = f"collections-v1/{seed}/{store.store_id}/style/{number}"

            def shows(
                name: str | None,
                key: str = key,
                number: int = number,
                arrives: date = arriving.day,
                announced: date | None = announced if announced > start else None,
            ) -> list[Variant]:
                return _style_rows(
                    _key_of(key, number, name),
                    store,
                    start,
                    number,
                    labels,
                    typical,
                    mix,
                    habits,
                    arrives=arrives,
                    announced=announced,
                    comes=comes(number),
                    name=name,
                )

            mine, others = _picked(seed, sheets, instead, habits, number, shows)
            added.extend(mine)
            if passed is not None:
                passed.extend(others)
            number += 1
    if wrong := set(instead) - {row.style_id for row in added}:
        raise ValueError(f"none of the collections shows {sorted(wrong)}")
    return opening + tuple(added)


def _key_of(key: str, number: int, name: str | None) -> str:
    """The first shoe for a place is the one without line sheets, and the others are their own."""
    return key if name in (None, f"style-{number}") else f"{key}/{name}"
