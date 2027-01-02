"""What kind of goods a style is, when its season comes, and what its price does.

Until now a style was a number: winter boots could start in July, a warm autumn hurt nobody, and a
shop that tripled its prices kept every shopper. Here a style is for the cold, for the warmth or
for all year. The trade has one calendar. The weather of a region moves the season of all boots
together, and the owner, who ordered months before, only knows the usual date.

The factors here change how many people ask at all (choice.py, draws). A season's dates only move
shoppers between styles, as before (core_styles.py).

Every number is OUR ASSUMPTION unless a comment names a source (docs/rebuild/evidence).
"""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from functools import cached_property
from math import exp, isfinite, log
from random import Random
from statistics import median
from typing import Final, Literal

from .business import Store
from .carry_over import AgeingSeasons
from .catalog import Variant
from .core_styles import StyleSeasons, season_of, wanted_now
from .place import season_lean, warm_spell, warmth
from .winters import snow_factor

Kind = Literal["cold", "warm", "all_year"]

# The day of the year on which the season of a kind begins in the trade, and how many days shops
# lie apart. Goods for the cold are on the floor from late summer, those for the warmth in spring.
STARTS: Final[Mapping[str, tuple[int, int]]] = {"cold": (250, 18), "warm": (74, 18)}
# Weather that is warmer than usual by one spread in the weeks before a season moves the start of
# its goods by so many days: boots later, sandals sooner. Those weeks are over before the first
# goods can move, so nobody acts on weather that has not come yet.
MOVES_DAYS: Final = 9
WEEKS_BEFORE: Final = (48, 18)  # from so many days before the season to so many
# How far apart the middle warmth of such weeks lies from year to year.
WEEKS_SPREAD: Final = 0.74
# And sells so much less of the goods for the cold, or more of those for the warmth, all through.
SEASON_SWING: Final = 0.12
# It shows in full so many days after the half-year began, and is over so many after it ended.
SHOWS_AFTER: Final = 45
WEARS_OFF: Final = 90
# What one spread of a day's warmth does to the wish for them, by how much weather a shop feels.
DAY_SWING: Final = (0.05, 0.35)
# What a year on the shelf leaves of the wish for a style that goes with a season. Last year's
# boot is still a boot, and last year's fashion is not.
A_YEAR_LATER: Final = (0.35, 0.85)
# The price elasticity of one shop's own shoppers: least, most and likeliest. No study of small
# shops gives it. Independents keep about 45% of a sale (docs/rebuild/evidence, EM-001, EM-004),
# and a shop with a sensible price keeps one part in its elasticity, so the likeliest is 1 / 0.45.
ELASTICITY: Final = (1.4, 3.5, 2.2)
# A markdown is seen as a bargain, so it moves a little more than a price that is simply low. Only
# the part of the cut that ends below the usual price counts as one (asked_factor).
BARGAIN: Final = (1.0, 1.6)
# A bargain is one beside the price that people know. While a sale goes on they get used to it, and
# after so many days half of the cut is no news any more. The same holds the other way round once it
# is over. So a sale that never ends is only a lower price.
GETS_USED_TO: Final = (20.0, 60.0)
# No price brings the whole town. There is no least: any floor under the wish is money for asking
# enough, and at a hundred times the price nobody buys.
MOST: Final = 4.0
# How many times as strongly a bargain hunter minds a price (shopper_types.py), up and down. About
# one shopper in five is led by price (docs/realism-rebuild/evidence, R6-023 and R6-075). How much
# more they react no study gives.
HUNTER: Final = (1.2, 2.2)
# Of the buyers a shoe wins by a price the owner changed, the share who would have bought nothing
# in this shop. The rest are taken from the shoes beside it. One study of shop scanner records,
# not of shoes, puts what a promoted brand takes from other brands at about a third of its gain
# (docs/realism-rebuild/evidence, R6-111, abstract only). For a style that is a fifth of what its
# size has to offer this range takes 20 to 48% of the gain from the others. Our assumption.
NEW_BUYERS: Final = (0.45, 0.75)
# What the trade asks for goods that cost 1: the middle of what the shops here ask
# (catalog_habits.py, markup_middle, from 1.6 to 3.2 by ratio).
TRADE_MARKUP: Final = 2.26
# How much of what makes a shop dearer than the trade, or a shoe dearer than the rest of its shop,
# has a reason: better service, a better place, a shoe that is worth more than it cost. For that
# part it costs as much elsewhere too, and the rest is only dear. The same for cheaper. Nobody
# measured it. Our assumption is that most of it has one, for a brand names the price of most shoes.
HAS_A_REASON: Final = (0.4, 0.9)
# And one shoe costs up to so much more or less elsewhere for no reason at all.
ELSEWHERE_APART: Final = 0.08


# A style in a colour.
Item = tuple[str, str]


@dataclass(frozen=True, slots=True)
class GoodsRule:
    """How one shop's shoppers take prices, weather and age. Hidden."""

    elasticity: float
    bargain: float
    weather: float
    a_year_later: float
    hunter: float = 1.0
    # At 1 no shoe takes a sale from another, which is the rule as it was first written.
    new_buyers: float = 1.0
    # After so many days of a sale half of the cut is no bargain any more. 0: it always is one.
    used_to_after: float = 0.0

    def __post_init__(self) -> None:
        numbers = (
            self.elasticity,
            self.bargain,
            self.weather,
            self.a_year_later,
            self.hunter,
            self.new_buyers,
            self.used_to_after,
        )
        if (
            any(not isfinite(number) or number < 0 for number in numbers)
            or not 0 < self.a_year_later <= 1
            or self.hunter < 1
            or not 0 < self.new_buyers <= 1
        ):
            raise ValueError(f"impossible way with goods: {self!r}")


def goods_rule(seed: int, store_id: str) -> GoodsRule:
    """One shop's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"goods-rule-v1/{seed}/{store_id}/{name}")

    return GoodsRule(
        elasticity=draw("elasticity").triangular(*ELASTICITY),
        bargain=draw("bargain").uniform(*BARGAIN),
        weather=draw("weather").uniform(*DAY_SWING),
        a_year_later=draw("a-year-later").uniform(*A_YEAR_LATER),
        hunter=draw("hunter").uniform(*HUNTER),
        new_buyers=draw("new-buyers").uniform(*NEW_BUYERS),
        used_to_after=draw("used-to").uniform(*GETS_USED_TO),
    )


def _comes_in_the_season(launch: date) -> Kind:
    return "cold" if 7 <= launch.month <= 12 else "warm"


def kind_of(
    seed: int,
    store_id: str,
    style: str,
    core: bool,
    launch: date,
    first: date,
    *,
    for_the_cold: float = 0.5,
) -> Kind:
    """What a style is for. A core style is for all year.

    A style the shop had before the run is for the cold in so many cases out of 1, by the winters
    of its place (climate.py), and else for the warmth. Without that both are as likely. One that
    comes later is of the season it comes in: nobody takes in new sandals in October.
    """
    if core:
        return "all_year"
    if launch > first:
        return _comes_in_the_season(launch)
    lot = Random(f"goods-kind-v1/{seed}/{store_id}/{style}").random()
    return "cold" if lot < for_the_cold else "warm"


def kinds_of(
    seed: int,
    store_id: str,
    core: Collection[str] | None,
    launches: Mapping[tuple[str, str], date],
    first: date,
    *,
    for_the_cold: float = 0.5,
) -> dict[str, Kind]:
    """What each style is for, by the day its first colour came. All its colours are for the same.

    core is None in a shop without seasons, where every style is for all year.
    """
    first_seen: dict[str, date] = {}
    for (style, _), day in launches.items():
        first_seen[style] = min(day, first_seen.get(style, day))
    return {
        style: kind_of(
            *(seed, store_id, style, core is None or style in core, day, first),
            for_the_cold=for_the_cold,
        )
        for style, day in first_seen.items()
    }


def usual_start(seed: int, store_id: str, item: tuple[str, str], kind: Kind, year: int) -> date:
    """The day the owner expects a season to begin. The whole trade has about the same one."""
    middle, apart = STARTS[kind]
    lot = Random(f"goods-start-v1/{seed}/{store_id}/{'/'.join(item)}")
    return date(year, 1, 1) + timedelta(days=round(lot.triangular(middle - apart, middle + apart)))


def moved_by(seed: int, region: str, kind: Kind, season: date) -> int:
    """How many days later than usual this season really begins. Everybody in the region has it."""
    first, last = WEEKS_BEFORE
    weeks = [warmth(seed, region, season - timedelta(days=back)) for back in range(last, first)]
    lean = sum(weeks) / len(weeks) / WEEKS_SPREAD
    return round(MOVES_DAYS * (lean if kind == "cold" else -lean))


def price_factor(rule: GoodsRule, price: float, usual: float, hunter: bool = False) -> float:
    """How many times as many ask at this price as at the usual one.

    Above the usual price the wish falls faster the further the price goes: the power is the
    elasticity times the ratio. The usual price is what such a shoe costs elsewhere, so a shop
    far above it sells nothing. A cent above and a cent below move the wish alike.
    """
    if price <= 0 or usual <= 0:
        raise ValueError("a price is above 0")
    ratio = price / usual
    power = rule.elasticity * (rule.hunter if hunter else 1.0)
    return min(MOST, exp(-power * max(1.0, ratio) * log(ratio)))


def asked_factor(
    rule: GoodsRule,
    tag: float,
    usual: float,
    discount_bps: int,
    known_tag: float | None = None,
    hunter: bool = False,
) -> float:
    """How many times as many ask at this tag with this much off it as at the usual price.

    What counts is the price that is asked in the end. A tag put up by a quarter and marked down
    by a fifth is the old price and sells as before: a rule that took the tag and the markdown
    apart paid for doing just that. A markdown is a bargain only for its own part of the way
    down, and only below what the shoppers took the shoe to cost: the usual price, and
    known_tag, the tag they know this shop by. A tag that was put up to be marked down is not
    one they know.
    """
    if type(discount_bps) is not int or not 0 <= discount_bps <= 10_000:
        raise ValueError("a discount is from 0 to 10,000")
    if tag <= 0 or usual <= 0:
        raise ValueError("a price is above 0")
    asked = tag * max(1 - discount_bps / 10_000, 0.01)
    factor = price_factor(rule, asked, usual, hunter)
    start = min(tag, usual, tag if known_tag is None else known_tag)
    if discount_bps and asked < start:
        power = rule.elasticity * (rule.hunter if hunter else 1.0)
        factor *= (asked / start) ** -(power * (rule.bargain - 1))
    return min(MOST, factor)


def a_day_later(
    rule: GoodsRule, used_to: Mapping[Item, float], cuts: Mapping[Item, int]
) -> dict[Item, float]:
    """What cut people are used to on the morning after this day, of each item, in basis points.

    used_to is the same of this morning, and cuts is what was off the tag today. An item that is in
    neither is at its tag and nobody expects otherwise. It has to be asked for every day of the
    calendar, also when the shop is closed.
    """
    if not rule.used_to_after:
        return {}
    keeps = 0.5 ** (1 / rule.used_to_after)
    found = {
        item: keeps * used_to.get(item, 0.0) + (1 - keeps) * cuts.get(item, 0)
        for item in {*used_to, *cuts}
    }
    # Less than a hundredth of a percent is nothing.
    return {item: off for item, off in sorted(found.items()) if off >= 1}


@dataclass(frozen=True)
class Goods:
    """The kinds of all styles of one shop, and what moves the wish for them. Hidden."""

    seed: int
    region: str
    rule: GoodsRule
    kinds: Mapping[str, Kind]
    launches: Mapping[tuple[str, str], date]
    # The day each season-bound item was first wanted, as the owner has it.
    begins: Mapping[tuple[str, str], date]
    # What each style costs the shop, and its first tag.
    costs: Mapping[str, int]
    tags: Mapping[str, int]
    # Every later tag of a style, oldest first.
    new_tags: Mapping[str, Sequence[tuple[date, int]]] = field(default_factory=dict)
    # The tags are so many times those of the shop as it was drawn. The shoppers know the others.
    price_level: float = 1.0
    prices_matter: bool = True
    # How many ask because of the prices of the opening range, all of it together. A shop as it was
    # drawn has the shoppers its prices bring, so this is taken off.
    at_first: float = 1.0
    # What is left of the wish for last year's model, item by item (carry_over.py). An item has one
    # loss by age: the larger of that and _age, and never both. None: _age alone.
    last_years: AgeingSeasons | None = None
    # What each style cost elsewhere on its first day (prices_elsewhere). None: what this shop's
    # own middle markup makes of its cost, so that no shop is dear or cheap as a whole.
    elsewhere: Mapping[str, float] | None = None
    # The styles that are there on the first day. What is usual in this shop goes by these alone,
    # so that no shoe of next year has a say today. Empty: by all of them.
    opening: frozenset[str] = frozenset()
    # A worn shoe is less range, and keeps nobody from asking for the others (worn_range.py).
    worn_range: bool = False
    # How strongly each style for the cold waits for the first snow (winters.py). None: no style.
    snow: Mapping[str, float] | None = None
    # How hard the winters are where the shop stands (climate.py). Only the snow asks.
    hard: float = 0.0

    @property
    def has_kinds(self) -> bool:
        return any(kind != "all_year" for kind in self.kinds.values())

    def wishes(self, seasons: StyleSeasons, today: date) -> dict[tuple[str, str], float]:
        """How wanted each seasonal item is today, by the season this year really has."""
        found = {}
        for item, begins in seasons.begins.items():
            if item[0] in seasons.core:
                continue
            year = season_of(begins, seasons.rule.season_days, today)[0]
            late = moved_by(self.seed, self.region, self.kinds[item[0]], year)
            found[item] = wanted_now(seasons.rule, begins, today - timedelta(days=late))
        if self.worn_range:
            for item, part in self.left(today).items():
                found[item] = found.get(item, 1.0) * part
        return found

    def left(self, today: date) -> dict[tuple[str, str], float]:
        """What is left of the wish for every item that is not new any more. The others are out.

        An item has one loss: the larger of its age and of being last year's model.
        """
        last_years = {} if self.last_years is None else self.last_years.aged(today)
        found = {}
        for item in self.launches:
            part = last_years.get(item, 1.0)
            if self.kinds[item[0]] != "all_year":
                part = min(part, self._age(item, today))
            if part < 1:
                found[item] = part
        return found

    @cached_property
    def usual_markup(self) -> float:
        """The middle tag of the shop as it was drawn, as a part of the cost."""
        return _middle_markup(self.costs, self.tags, self.opening)

    def tag(self, style: str, today: date) -> int:
        tag = self.tags[style]
        for day, cents in self.new_tags.get(style, ()):
            if day <= today:
                tag = cents
        return tag

    def usual(self, style: str, today: date) -> float:
        """What such a shoe costs elsewhere today, in cents. Hidden: the owner can only guess it.

        When its brand raises its price the shoe gets dearer everywhere, by as much as here.
        """
        if self.elsewhere is None:
            return self.usual_markup * self.costs[style]
        return self.elsewhere[style] * self.tag(style, today) / self.tags[style]

    @property
    def at_usual(self) -> float | None:
        """What priced says of any shoe at the price it has elsewhere (choice.py, at_usual).

        None where nobody knows a price from outside the shop.
        """
        return None if self.elsewhere is None else 1.0 / self.at_first

    def priced(
        self,
        today: date,
        item: tuple[str, str],
        discount_bps: int,
        hunter: bool = False,
        *,
        used_to: Mapping[Item, float] | None = None,
    ) -> float:
        """How many times as many ask for an item at today's tag with this much off it.

        A bargain hunter minds it more, dearer and cheaper. used_to says of each item what cut
        people have got used to (a_day_later): that part of a markdown is no bargain any more.
        """
        style = item[0]
        known = self.tag(style, today)
        usual = self.usual(style, today)
        # price_level is the shop asking more or less than it was drawn to: its shoppers know
        # the tags it was drawn with, so a cut that only takes a raised tag back is no bargain.
        tag = self.price_level * known
        no_news = 0.0 if used_to is None else used_to.get(item, 0.0)
        known *= 1 - no_news / 10_000
        asked = asked_factor(self.rule, tag, usual, discount_bps, known, hunter)
        return asked / self.at_first

    def plain(self, today: date, item: tuple[str, str], hunter: bool = False) -> float:
        """The same at today's tag as the shop was drawn to ask it, with nothing off.

        What priced is set beside to see what the owner changed: a markdown, or every tag moved
        by price_level. Only that change moves shoppers between the shoes of the shop.
        """
        style = item[0]
        known = self.tag(style, today)
        usual = self.usual(style, today)
        return asked_factor(self.rule, known, usual, 0, known, hunter) / self.at_first

    def draws(self, today: date) -> dict[tuple[str, str], float]:
        """For every item, how many more or fewer people ask for it today than usual.

        The weather, the season and the age. The price is not in it: that is priced, which has to
        know the markdown too. With worn_range the age is not in it either, but in wishes.
        """
        lean = warmth(self.seed, self.region, today)
        spell = warm_spell(self.seed, self.region, today)
        worn = {} if self.worn_range else self.left(today)
        found = {}
        for item in self.launches:
            style = item[0]
            factor = 1.0
            kind = self.kinds[style]
            if kind != "all_year":
                way, snow = 1 if kind == "warm" else -1, kind == "cold" and self.snow is not None
                # What kind of winter it is says the snow (winters.py). Taken from the weather and
                # the season as well, one warm December would be counted three times.
                factor *= exp(way * self.rule.weather * (spell if snow else lean))
                factor *= worn.get(item, 1.0) * (1.0 if snow else self._season(kind, today))
                if snow:
                    factor *= snow_factor(
                        *(self.seed, self.region, today, self.snow[style], self.hard)
                    )
            else:
                factor *= worn.get(item, 1.0)
            found[item] = factor
        return found

    def aged(self, today: date) -> dict[tuple[str, str], float]:
        """What age leaves of the wish, for what last_years has a say in and for nothing else.

        It is in draws already. This is for a caller with another loss of the same cause. With
        worn_range it is what is left of every item, for there every loss is counted once.
        """
        if self.worn_range:
            return self.left(today)
        if self.last_years is None:
            return {}
        found = self.last_years.aged(today)
        for item in self.last_years.keeps:
            found[item] = min(self._age(item, today), found.get(item, 1.0))
        return found

    def _season(self, kind: Kind, today: date) -> float:
        """How good this year's season is for a kind, for every shop of the region.

        It shows once the half-year has begun (place.season_lean), and wears off after it. Before
        that nobody knows what winter it will be.
        """
        half, month = ("cold-half", 10) if kind == "cold" else ("warm-half", 4)
        year = today.year if today.month >= month else today.year - 1
        ends = date(year + (kind == "cold"), 4 if kind == "cold" else 10, 1)
        shows = min(
            1.0,
            (today - date(year, month, 1)).days / SHOWS_AFTER,
            max(0.0, 1 - (today - ends).days / WEARS_OFF),
        )
        lean = season_lean(self.seed, self.region, year, half)
        return exp(SEASON_SWING * shows * (lean if kind == "warm" else -lean))

    def _age(self, item: tuple[str, str], today: date) -> float:
        """What is left of the wish for goods that go with a season, by how old they are.

        In the first season nothing is lost. After it the wish wears off, evenly by the day.
        """
        years = max(0.0, ((today - self.begins[item]).days - 180) / 365.25)
        return exp(log(self.rule.a_year_later) * min(years, 3.0))


def in_the_trades_seasons(
    seed: int,
    store_id: str,
    seasons: StyleSeasons,
    launches: Mapping[tuple[str, str], date],
    first: date,
    *,
    all_of_them: bool = False,
    for_the_cold: float = 0.5,
) -> StyleSeasons:
    """The same seasons, with those of the opening range on the calendar of the trade.

    With all_of_them so are those of what comes later: boots that arrive in November have a season
    that began in September, and not one that begins every year in November. It belongs with
    collections that come when the trade delivers (collections.py).
    """
    begins = dict(seasons.begins)
    kinds = kinds_of(seed, store_id, seasons.core, launches, first, for_the_cold=for_the_cold)
    for item, launch in launches.items():
        kind = kinds[item[0]]
        if kind == "all_year":
            continue
        if launch == first:
            begins[item] = usual_start(seed, store_id, item, kind, first.year - 1)
        # A colour that comes in the other half of the year than its style did is no reason for a
        # season of its own.
        elif launch < first or all_of_them or _comes_in_the_season(launch) != kind:
            begins[item] = _nearest_start(seed, store_id, item, kind, launch)
    return replace(seasons, begins=begins)


def _nearest_start(
    seed: int, store_id: str, item: tuple[str, str], kind: Kind, launch: date
) -> date:
    years = range(launch.year - 1, launch.year + 2)
    starts = [usual_start(seed, store_id, item, kind, year) for year in years]
    return min(starts, key=lambda start: abs(start - launch))


def _middle_markup(
    costs: Mapping[str, int], tags: Mapping[str, int], opening: Collection[str]
) -> float:
    """The middle tag as a part of the cost, of the opening range. Empty: of all styles."""
    return median(tags[style] / costs[style] for style in opening or tags)


def prices_elsewhere(
    seed: int,
    store_id: str,
    costs: Mapping[str, int],
    tags: Mapping[str, int],
    opening: Collection[str] = (),
    *,
    own_label: bool = False,
) -> dict[str, float]:
    """What each style costs elsewhere, in cents. Hidden.

    It lies between what the trade asks for goods of that cost and what this shop asks. A shop
    whose tags are far above the trade's is dearer than others for a part of that, and a shoe that
    is far above the rest of the shop is dearer than elsewhere for a part of that. What is usual in
    the shop goes by its opening range. Without one it goes by all the styles there are.

    A shop with its own label (price_levels.py) is beside nobody: there is no same shoe elsewhere.
    So all of its level has a reason, and what one shoe is above the rest still has only a part.
    """
    if not costs or set(costs) != set(tags) or min(*costs.values(), *tags.values()) <= 0:
        raise ValueError("every style needs a cost and a tag above 0")

    def draw(name: str) -> Random:
        return Random(f"goods-elsewhere-v1/{seed}/{store_id}/{name}")

    of_the_shop = 1.0 if own_label else draw("of-the-shop").uniform(*HAS_A_REASON)
    of_a_shoe = draw("of-a-shoe").uniform(*HAS_A_REASON)
    middle = _middle_markup(costs, tags, opening)
    level = TRADE_MARKUP * (middle / TRADE_MARKUP) ** of_the_shop
    found = {}
    for style, cost in costs.items():
        stands_out = tags[style] / (cost * middle)
        luck = draw(f"style/{style}").uniform(-ELSEWHERE_APART, ELSEWHERE_APART)
        found[style] = cost * level * stands_out**of_a_shoe * exp(luck)
    return found


def goods_of(
    seed: int,
    store: Store,
    rows: Sequence[Variant],
    seasons: StyleSeasons | None,
    first: date,
    new_tags: Mapping[str, Sequence[tuple[date, int]]],
    *,
    price_level: float,
    prices_matter: bool,
    appeal: Mapping[tuple[str, str], float],
    for_the_cold: float = 0.5,
    price_elsewhere: bool = False,
    own_label: bool = False,
) -> Goods:
    """The goods of one shop. Without seasons every style is for all year.

    With price_elsewhere shoppers know what a shoe costs outside this shop (prices_elsewhere).
    """
    if price_elsewhere and not prices_matter:
        raise ValueError("a price elsewhere needs shoppers who mind the price")
    launches = {(row.style_id, row.color): row.launch for row in rows}
    core = None if seasons is None else seasons.core
    kinds = kinds_of(seed, store.store_id, core, launches, first, for_the_cold=for_the_cold)
    goods = Goods(
        seed=seed,
        region=store.timezone,
        rule=goods_rule(seed, store.store_id),
        kinds=kinds,
        launches=launches,
        begins=launches if seasons is None else seasons.begins,
        costs={row.style_id: row.cost_cents for row in rows},
        tags={row.style_id: row.price_cents for row in rows},
        new_tags=new_tags,
        price_level=price_level,
        prices_matter=prices_matter,
        opening=frozenset(style for (style, _), day in launches.items() if day <= first),
    )
    if not prices_matter:
        return goods
    if price_elsewhere:
        known = prices_elsewhere(
            *(seed, store.store_id, goods.costs, goods.tags, goods.opening), own_label=own_label
        )
        goods = replace(goods, elsewhere=known)
    there = [item for item, day in launches.items() if day <= first]
    wanted = sum(appeal[item] for item in there)
    by_price = sum(
        appeal[item] * price_factor(goods.rule, goods.tags[item[0]], goods.usual(item[0], first))
        for item in there
    )
    return replace(goods, at_first=by_price / wanted) if wanted else goods
