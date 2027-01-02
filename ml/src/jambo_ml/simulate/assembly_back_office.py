"""Joining the world's owner to the runtime: buying, deliveries, prices and money.

simulate/world/ decides how an owner thinks: when to reorder, when to mark something down,
which bills there are. This file is the clerk in between. It looks up what the owner can see,
asks the world's modules in the order their notes give (ml/docs/world/V2.md), remembers what
they expect the caller to remember, and hands the answers to the runtime.

The owner is only ever shown Visible: the stock record, and the sales and returns so far. The
suppliers' private schedules are kept here, in _coming, and are read on the day a delivery
comes and not before. What a rule needs that the world does not give yet is drawn here and
marked INTERIM.
"""

from collections import Counter, defaultdict, deque
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, date, datetime, timedelta
from fractions import Fraction
from functools import partial

from jambo_ml.simulate.assembly_buying_rules import CARTON_RULE, cartons_instead, refills
from jambo_ml.simulate.assembly_evenings import OnTheList, OwnersTime
from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    BookPosting,
    Delivery,
    Evening,
    Morning,
    NewPrice,
    NoneToSend,
    OwnerCancels,
    PlacedOrder,
    PlannedDelivery,
    SupplierEnds,
    TooSmall,
    Visible,
    WantsMore,
)
from jambo_ml.simulate.core.streams import stream
from jambo_ml.simulate.world.adviser import DIAGNOSIS, Advice, Listener, suggest
from jambo_ml.simulate.world.asks_for_time import (
    LANDLORD,
    AsksForTime,
    asks_for_time,
    due_now,
    more_days,
)
from jambo_ml.simulate.world.billing import (
    BillingRules,
    InvoiceMatch,
    bill_for_receipt,
    billing_rules,
    scheduled_credit,
)
from jambo_ml.simulate.world.brand_deals import Asked, BrandAccounts, UnsoldShoe, half_of
from jambo_ml.simulate.world.brand_turns import as_it_is_now, turns
from jambo_ml.simulate.world.business import Store
from jambo_ml.simulate.world.buying import (
    MOST_TIMES_USUAL,
    Buyer,
    Line,
    Plan,
    buyer,
    how_a_season_went,
    plan,
)
from jambo_ml.simulate.world.careful_refills import (
    SOLD_OUT,
    CarefulRefills,
    ItemSales,
    careful_refills,
    fast_items,
    most_to_order,
    proof_of_fast,
)
from jambo_ml.simulate.world.carry_over import first_season
from jambo_ml.simulate.world.carton_habits import carton_deliveries_by_habit
from jambo_ml.simulate.world.cartons import CartonOffer, CartonQuote, carton_offer
from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.catalog_habits import CatalogHabits, believed_appeal
from jambo_ml.simulate.world.collections import LAUNCH_DAYS
from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.core_styles import (
    LEAST_DAYS,
    CoreRule,
    SeasonBuy,
    StyleSeasons,
    in_year,
    is_out_of_season,
    is_refilled,
    season_buy,
    season_of,
    sells_all_year,
)
from jambo_ml.simulate.world.counts_are_work import (
    CountsAreWork,
    best_shoes,
    counts_are_work,
    miscounted,
)
from jambo_ml.simulate.world.credit_line import (
    NO_DEBT,
    CreditLine,
    Debt,
    after,
    credit_line,
    interest_cents,
    orders_with_cents,
    pays_back_cents,
    takes_cents,
)
from jambo_ml.simulate.world.credit_line import free_cents as lends_cents
from jambo_ml.simulate.world.cuts_hours import ALL as ALL_HOURS
from jambo_ml.simulate.world.cuts_hours import (
    Books,
    CutsHours,
    cuts_hours,
    hours_from_now_on,
    looks_tonight,
    with_hours,
)
from jambo_ml.simulate.world.ends_it import Ended, EndsIt, ends_it, ends_tonight
from jambo_ml.simulate.world.finance import Kind, Posting
from jambo_ml.simulate.world.fixed_costs import (
    COMES_FIRST,
    FixedCosts,
    bills,
    closes_down,
    out_of_pocket,
)
from jambo_ml.simulate.world.habits import USUAL, OwnerHabits
from jambo_ml.simulate.world.hears import as_sales
from jambo_ml.simulate.world.hits_again import asks_again, brand_has, gone_early, pace
from jambo_ml.simulate.world.late_orders import LatePatience, cancel_late, late_patience
from jambo_ml.simulate.world.level_shelves import (
    LevelShelves,
    clearing_cents,
    is_cleared,
    puts_one_back,
)
from jambo_ml.simulate.world.looks_back import Tonight
from jambo_ml.simulate.world.lower_rent import (
    LowerRent,
    asks_for_less,
    lower_rent,
    rent_due,
    yes_per_late,
)
from jambo_ml.simulate.world.markdown_coin import Toss, still_waits, tossed
from jambo_ml.simulate.world.markdown_steps import MarkdownSteps, Tagged, markdown_steps
from jambo_ml.simulate.world.merchant import Snapshot, Terms
from jambo_ml.simulate.world.mishaps import Mishaps, repair_bills
from jambo_ml.simulate.world.nearest_box import one_more_share
from jambo_ml.simulate.world.network import SPELL_DAYS, deliveries
from jambo_ml.simulate.world.new_openings import NewOpening, takes_a_pay, takes_home
from jambo_ml.simulate.world.order_days import OrderDays, order_days
from jambo_ml.simulate.world.other_costs import LAST_LOAN_DAY, OtherCosts, other_bills, rent_now
from jambo_ml.simulate.world.owner_evenings import owner_evenings, uses_quiet
from jambo_ml.simulate.world.owner_leaves import Leaving, last_sale
from jambo_ml.simulate.world.owner_pay import (
    LOOKS_BACK_DAYS as SPENDING_DAYS,
)
from jambo_ml.simulate.world.owner_pay import (
    OwnerPay,
    goes_home,
    more_for_a_season,
    over_cents,
    pay_tonight,
    shelves_short_cents,
    takes_nothing,
    weekly_spending,
)
from jambo_ml.simulate.world.owner_types import OwnerType
from jambo_ml.simulate.world.pay_by_books import PayPlan, pay_by_books
from jambo_ml.simulate.world.pays_first import (
    Owed,
    PaysFirst,
    lives_on,
    pays_first,
    trust_of_its_kind,
    waits_tonight,
)
from jambo_ml.simulate.world.people import owner_away
from jambo_ml.simulate.world.promotions import Campaign, Prices, campaign, prices
from jambo_ml.simulate.world.range_drops import (
    LOOKS_BACK_DAYS,
    DropRule,
    RangeItem,
    drop_rule,
    drops,
    is_review,
)
from jambo_ml.simulate.world.reasoned_sales import ReasonedSales, Shoe
from jambo_ml.simulate.world.reasoned_sales import tonight as cuts_tonight
from jambo_ml.simulate.world.rescues import (
    A_MONTH,
    HARD,
    QUICK,
    Effort,
    Rescues,
    Trouble,
    bank_says_yes,
    cleared,
    closing_sale,
    loan,
    look,
    looks_at_the_bank,
    narrowed,
    rescues,
    sale_on_everything,
    weekly_cents,
    weeks_left,
    what_to_buy,
)
from jambo_ml.simulate.world.season_ends import SeasonEnds, season_ends
from jambo_ml.simulate.world.season_orders import (
    Book,
    OrdersAhead,
    ahead_terms,
    as_many_as_they_dare,
    book_of,
    not_counted_yet,
    orders_ahead,
)
from jambo_ml.simulate.world.season_view import SeasonView
from jambo_ml.simulate.world.shared_shoppers import SharedShoppers, shared_shoppers
from jambo_ml.simulate.world.shipments import ships
from jambo_ml.simulate.world.size_runs import in_its_run
from jambo_ml.simulate.world.slow_shoes import SlowShoes, is_slow
from jambo_ml.simulate.world.smallest_order import (
    Sells,
    SmallestOrder,
    TakesMore,
    large_enough,
    takes_more,
)
from jambo_ml.simulate.world.stock_costs import StockRule, stock_bills
from jambo_ml.simulate.world.stock_counts import StockCounts, counts_tonight, stock_counts
from jambo_ml.simulate.world.style_markdowns import style_markdowns
from jambo_ml.simulate.world.supplier_credit import (
    SALES_DAYS,
    Standing,
    SupplierCredit,
    credit_cents,
    is_too_late,
    sales_of_a_week,
    standing,
    supplier_credit,
    weeks_ahead,
)
from jambo_ml.simulate.world.supplier_habits import SupplierHabits, supplier_habits
from jambo_ml.simulate.world.supplier_kinds import SupplierKind, supplier_kind
from jambo_ml.simulate.world.supplier_offers import (
    DealHabits,
    Offered,
    closeout_orders,
    closeout_sizes,
    closeout_style,
    closeouts_open,
    deal_habits,
    offer_habits,
    with_percent_off,
)
from jambo_ml.simulate.world.supplier_stock import NoneLeft, SupplierStock, none_left, refused
from jambo_ml.simulate.world.suppliers import SupplierTerms, supplier_terms
from jambo_ml.simulate.world.supply import Fulfillment, Order
from jambo_ml.simulate.world.two_sellers import (
    LooksAround,
    SecondSeller,
    has_it,
    looks_around,
    second_seller,
)
from jambo_ml.simulate.world.wins_back import WinsBack, visits_factor, win_back_bills, wins_back
from jambo_ml.simulate.world.year_memory import YEAR_DAYS, Before, YearMemory, what_it_sold_before

# --- INTERIM values: the world has no generator for these yet (see handoff-for-ishnoor.md) ---

# INTERIM: every supplier gives the store 30 days to pay, unless supplier_habits gives each one a
# number of its own. Orders in cartons have terms of their own.
NET_DAYS = 30

# INTERIM: the owner thinks about an offer once every 28 days. The world's notes leave this to
# the caller ("Review frequency belongs to the caller", ml/docs/world/PROMOTIONS.md). It is not
# the buying review: one owner in four reviews the buying every day, and following that put
# 94% of a store's sales on offer. With owner_habits each owner has a number of their own.
CAMPAIGN_REVIEW_DAYS = USUAL.campaign_review_days

# An order for a season is not paid with tonight's money, so no sum limits its size. This is more
# than any order costs.
ANY_SUM_CENTS = 10**15

# The simple buying rules read four weeks of sales, whatever the owner's own habit is.
SIMPLE_RULE_LOOK_BACK_DAYS = 28


# The manifest has the turns of a brand for this long after the first day.
TOLD_YEARS = 3

# Habits that can do nothing when another one is 0. They are drawn all the same, so the manifest
# has None for them and nobody takes them for numbers the store goes by.
_IDLE_WITHOUT: Mapping[str, tuple[str, ...]] = {
    "changes_share": ("round_to",),
    "doubt_share": ("doubt_days",),
    "late_probability": ("late_days",),
    "early_probability": ("early_days_most",),
    "split_probability": ("rest_days", "rest_never_probability"),
    "trouble_probability": ("trouble_cancel_probability",),
    "unit_error_share": ("wrong_units_most",),
    "credit_probability": ("part_credit_probability", "credit_days", "credit_spread_days"),
    "bill_error_probability": (
        "unit_error_share",
        "undercharge_share",
        "wrong_units_most",
        "wrong_price_most_bps",
        "credit_probability",
        "part_credit_probability",
        "credit_days",
        "credit_spread_days",
    ),
}
# What a simple buying rule never asks the owner. All of it is about how much to reorder.
_IDLE_UNDER_A_SIMPLE_RULE = ("cover_pct", "margin_pct", "doubt_share", "doubt_days")


def _written(habits: OwnerHabits | SupplierHabits) -> dict[str, object]:
    """Somebody's habits for the manifest, with None for what can do nothing."""
    numbers = {
        name: list(value) if isinstance(value, tuple) else value
        for name, value in asdict(habits).items()
    }
    idle = {n for name, others in _IDLE_WITHOUT.items() if numbers.get(name) == 0 for n in others}
    return numbers | dict.fromkeys(idle & numbers.keys())


def _followed(steps: MarkdownSteps, buying_rule: str) -> dict[str, object]:
    """What an owner does with a shoe on sale, for the manifest, with None for what does nothing."""
    settings = asdict(steps)
    if steps.again_after_days is None:
        settings |= {"step_bps": None, "deepest_bps": None}
    if steps.refills == "runs out" and buying_rule != "owner":
        # A simple rule refills in its own way, also what its owner would let run out.
        settings["refills"] = None
    return settings


def _hours(rule: CutsHours) -> dict[str, object]:
    """How an owner sets the hours, for the manifest, with None for what does nothing."""
    idle = ("step_bps", "least_bps") if rule.look_every_days is None else ()
    return asdict(rule) | dict.fromkeys(idle)


# The numbers of each effort. Who never tries it has them drawn all the same, and they do nothing.
_ONLY_WITH_THE_EFFORT: Mapping[Effort, tuple[str, ...]] = {
    "own pay": ("own_pay",),
    "loan": ("loan_months", "loan_payments", "loan_interest"),
    "sale": ("sale_bps", "sale_days"),
    "clear": ("clears_after_days", "clearing_bps"),
    "narrow": ("narrows_by",),
    "light season": ("season_cut",),
}


def _tries(rule: Rescues) -> dict[str, object]:
    """How an owner tries to save the shop, for the manifest, with None for what does nothing."""
    never = [effort for effort in (*QUICK, *HARD) if effort not in rule.efforts]
    idle = [name for effort in never for name in _ONLY_WITH_THE_EFFORT.get(effort, ())]
    if not rule.closes_on_purpose:
        idle += ["closing_bps", "closing_days"]
    return asdict(rule) | {"efforts": list(rule.efforts)} | dict.fromkeys(idle)


def _orders_on(rule: OrderDays) -> dict[str, object]:
    """When an owner orders, for the manifest, with None for what does nothing."""
    return asdict(rule) | ({} if rule.on_fixed_days else {"every_days": None})


def _takes_orders(book: Book) -> dict[str, object]:
    """Until when a brand takes orders, for the manifest, with None for what does nothing."""
    return asdict(book) | ({"shows_days": None} if book.closes_days is None else {})


def _counts(rule: StockCounts) -> dict[str, object]:
    """How an owner counts, for the manifest, with None for what does nothing."""
    idle = () if rule.times_a_year else ("begins", "sizes_a_morning")
    return asdict(rule) | dict.fromkeys(idle)


def _takes_out(rule: OwnerPay) -> dict[str, object]:
    """What an owner takes for themselves, for the manifest, with None for what does nothing."""
    idle = []
    if rule.kind == "as it comes" or rule.pay_cents == 0:
        idle.append("pay_day")
    if rule.kind != "into stock":
        idle.append("more_stock")
    home_on = [list(day) for day in rule.home_on]
    return asdict(rule) | {"home_on": home_on} | dict.fromkeys(idle)


def _cents(orders: Iterable[Order]) -> int:
    return sum(order.units * order.terms.unit_cents for order in orders)


def _expected(view: SeasonView) -> dict[str, float]:
    """What an owner expects of the seasons, for the manifest."""
    seasons = ("christmas", "black_friday", "boxing_week", "back_to_school", "quiet_winter")
    names = (*seasons, "christmas_days")
    return {"sight": view.sight} | {name: getattr(view.believed, name) for name in names}


def _comes_first(bill: Posting) -> bool:
    """Rent, wages, and with other_costs what the bank and the carrier want."""
    return bill.reference.startswith(COMES_FIRST)


def _who_sent(bill: Posting) -> str:
    """The supplier of a bill for goods, by its id. Any other bill is one of a kind."""
    return bill.reference.partition("/receipt/")[0]


def _waits_for_money(bill: Posting) -> str | None:
    """Whom an owner would ask for more time to pay this bill. None: nobody who can be asked."""
    if bill.reference.startswith("landlord/"):
        return LANDLORD
    supplier_id, receipt, _ = bill.reference.partition("/receipt/")
    return supplier_id if receipt else None


# A shop that is younger than this in the run has no pace of buying yet.
QUARTER_DAYS = 91


def first_campaign_day(seed: int, store_id: str, review_days: int = CAMPAIGN_REVIEW_DAYS) -> int:
    """INTERIM: how many days into a run a store first thinks about an offer.

    From 1 to the days between two such decisions. Each store has its own, so that the stores do
    not all start their offers on one day.
    """
    return stream(seed, "interim-campaign-day", store_id).randint(1, review_days)


# --- The owner ---


# Days before a season within which its goods are not cleared any more.
FAR_AHEAD = 60


@dataclass(frozen=True)
class _Proof:
    """A supplier shows that it was right about a part of a bill that the owner held back."""

    variant_id: str
    invoice: Posting
    cents: int


class StoreBooks(PurchaseLedger):
    """The world's books, in which the owner can also decide what to hold back of a bill."""

    def hold(self, reference: str, cents: int) -> None:
        """From now on this much of what is still owed for a bill is not paid."""
        if not 0 <= cents <= self.balance(reference):
            raise ValueError(f"Cannot hold back {cents} cents of {reference}")
        self._held[reference] = cents


@dataclass
class WorldBackOffice:
    """One generated store's owner. Everything it does follows from the seed, the store, the
    day and what the owner could see by then."""

    seed: int
    store_id: str
    currency: str
    first_day: date
    rows: tuple[Variant, ...]
    opening_cash: int
    # The most units of one size this store can be made to buy at a time. Suppliers split their
    # packs to stay under it. None: every supplier sells its usual pack.
    pack_limit: int | None = None
    markdowns: bool = True
    campaigns: bool = True
    stock_aware_buying: bool = True
    adaptive_buying: bool = True
    seen_wait_buying: bool = True
    wait_floor: bool = True
    buying_rule: str = "owner"
    owner_habits: bool = False
    supplier_habits: bool = False
    first_buys_by_sales: bool = False
    flexible_launch: bool = False
    partial_refills: bool = False
    sold_is_established: bool = False
    cartons: bool = False
    supplier_bills: bool = False
    pays_by_record: bool = False
    range_drops: bool = False
    # Whether this owner may cancel an order that is late. Off, every owner waits for ever.
    late_patience: bool = False
    style_markdowns: bool = False
    # Whether this owner goes on with a shoe that is on sale. It does nothing without the one above.
    markdown_steps: bool = False
    # Whether this owner may be one who refills carefully. The two simple rules know nothing of it.
    careful_refills: bool = False
    # What is core and what is seasonal here, and what the owner takes for it. None: no style is
    # either. A simple rule knows nothing of it.
    style_seasons: StyleSeasons | None = None
    # What this owner reckons a shoe sells whose season comes back, against the season before
    # (CARRY-OVER.md). It is a rule of thumb for every shoe, and never what one really does. 1: as
    # much as before.
    last_years_sells: float = 1.0
    # Whether most brands take orders for a season only until months before it (SEASON-ORDERS.md).
    # It needs style_seasons, and planned_goods_cents for the weeks before the run.
    season_orders: bool = False
    # Whether this owner goes by how fast a seasonal hit sells against their plan when they order it
    # again in its season (HITS-AGAIN.md). It needs style_seasons.
    hits_again: bool = False
    # Whether this owner knows that more shoes share the same shoppers, when they buy for a season
    # (SHARED-SHOPPERS.md). It needs style_seasons. Off: each sells as one does today.
    shared_shoppers: bool = False
    # How this owner keeps the shelves from filling up, and how many units of a size a first buy is
    # while nothing tells what sells. None: what is left of a dropped item stays until it is sold,
    # and such a first buy is the usual number of packs.
    level_shelves: LevelShelves | None = None
    first_units: Fraction | None = None
    # With stocks_as_meant: the safety margin that goes with the weeks this owner means to hold.
    # None: the one drawn with their other habits.
    spare_pct: int | None = None
    # Whether this owner may be one who buys one back after a single sale, and no more. The two
    # simple rules know nothing of it.
    one_back: bool = False
    # How careful this owner is. The habits that are their own lean with it. Hidden. None: no habit
    # of theirs knows of another. level_shelves and seasons were drawn with the same one.
    owner: OwnerType | None = None
    # The rent and the wages this store owes, and the store that owes them. None: it owes neither.
    fixed_costs: FixedCosts | None = None
    store: Store | None = None
    # What it pays the bank and the carrier, and how its rent goes up. None: nothing, and it stays.
    other_costs: OtherCosts | None = None
    # How often something breaks (world/mishaps.py). None: never.
    breaks: Mishaps | None = None
    # What a shop like it pays in rent a month, for one that owns its building.
    rent_if_rented_cents: int = 0
    # The bills of every month that are neither rent nor staff (world/overheads.py). 0: none.
    every_month_cents: int = 0
    # What this owner makes of a brand's closeouts (world/supplier_offers.py). None: there are none.
    deals: DealHabits | None = None
    # The same owner booking early, and sending back what nobody buys (world/brand_deals.py).
    booking_discount: bool = False
    brand_swaps: bool = False
    # Whether a place that a shoe left by going back to its brand counts as room for a new one.
    fills_gaps: bool = False
    # Whether the owner decides about every seasonal shoe once its season is over (season_ends.py).
    season_ends: bool = False
    # What it cost to find somebody for hours that nobody was there for, from one day to another at
    # so much of the usual hours (world/thin_floor.py). None: nobody is paid for that.
    cover: Callable[[date, date, int], int] | None = None
    # What an adviser goes by (KNOWS in world/adviser.py), if there is one. With always_follows the
    # owner does all it says, which no owner does.
    adviser: str | None = None
    always_follows: bool = False
    # How much of a sale the owner takes it for, when they hear that somebody did not get a size.
    hears_as: float = 0.0
    keeps_notebook: bool = False
    # What it costs to keep stock and to take it in. None: nothing. It needs fixed_costs.
    stock_rule: StockRule | None = None
    # When this owner marks down and why (world/reasoned_sales.py). None: as the policy proposes.
    sales_rule: ReasonedSales | None = None
    # With sale_draws: a shoe of which no pair is left has no sign in the window, whoever cut it.
    no_empty_signs: bool = False
    # Whether a coin decides which shoes get their first markdown (world/markdown_coin.py).
    markdown_coin: bool = False
    # Whether this owner may be one who pays for fewer hours after a loss. It needs fixed_costs.
    cuts_hours: bool = False
    # Whether this owner tries to save the shop when the money runs out. It needs fixed_costs.
    rescues: bool = False
    # What this owner takes out of the shop to live on. Hidden. None: nothing, ever. It needs
    # fixed_costs. And what the shop pays in a week by the owner's own plan of the first day: goods,
    # rent, wages and the loan, and then the goods alone, both in cents.
    owner_pay: OwnerPay | None = None
    planned_week_cents: float = 0.0
    planned_goods_cents: float = 0.0
    # With pay_by_books: what the owner lives on and what a month leaves by their plan. None: the
    # pay of owner_pay holds for the whole run.
    pay_plan: PayPlan | None = None
    # When this owner stops refilling an all-year shoe that hardly sells. None: no owner does.
    slow_shoes: SlowShoes | None = None
    # How much this owner goes by what a size sold in the year before the last weeks. None: no owner
    # remembers a year.
    year_memory: YearMemory | None = None
    # Whether this shop may have a card or a credit line for bills that the bank does not cover. It
    # needs owner_pay, for the limit goes by planned_week_cents.
    credit_line: bool = False
    # How a shop begins that opens on first_day, for what its owner takes out at first. None: the
    # shop exists already. It does nothing without owner_pay.
    new_opening: NewOpening | None = None
    # What the owner expects to keep in a week once the goods are paid for, in cents. With rescues
    # it says how large the effort to win shoppers back is. None without fixed_costs.
    expected_margin: float | None = None
    # Whether what this owner believes of a shoe is told against the average shoe of the range
    # (FAIR-BELIEFS.md). Off: against the middle one, as it was. It needs catalog_habits.
    fair_beliefs: bool = False
    # Whether this owner buys the nearest number of boxes and not always up (NEAREST-BOX.md).
    nearest_box: bool = False
    # Whether this owner may be one who orders from a brand on fixed evenings (ORDER-DAYS.md).
    order_days: bool = False
    # Whether what is ordered from a supplier on one evening travels together (SHIPMENTS.md). It
    # needs supplier_habits.
    one_shipment: bool = False
    # Whether each brand is established, small or badly run, and has its lateness from that
    # (SUPPLIER-KINDS.md). It needs supplier_habits and one_shipment.
    supplier_kinds: bool = False
    # Whether a brand can change for good on a day of the run (world/brand_turns.py).
    brand_turns: bool = False
    # Whether a brand's trouble begins and ends on days of its own (BAD-SPELLS.md). It needs
    # supplier_habits.
    bad_spells: bool = False
    # Whether some shoes can be had from a second seller too (TWO-SELLERS.md). It needs stock_of.
    two_sellers: bool = False
    # What each brand sends at least, by id (SMALLEST-ORDER.md). It is on the brand's price list, so
    # the owner knows it. None: every brand sends any order.
    smallest_orders: Mapping[str, SmallestOrder] | None = None
    # Whether this owner counts in a way of their own (STOCK-COUNTS.md). Off: every size that the
    # buying routine would like to have counted is counted.
    stock_counts: bool = False
    # Whether a count costs hours and can be wrong (COUNTS-ARE-WORK.md). It needs stock_counts.
    counts_are_work: bool = False
    # What an hour of the staff costs, for the counts. 0: there is no staff, and the owner counts.
    hour_cents: int = 0
    # Whether this owner has only so much time in an evening (OWNER-EVENINGS.md). Off: the owner
    # gets to everything, every evening.
    owner_evenings: bool = False
    # With quiet_hours: the minutes that a shopper takes here. None: the owner has the evening only.
    quiet_minutes_each: float | None = None
    # Whether this owner picks whom to pay when the money is short, and a brand that waits for its
    # money keeps what is ready to go (PAYS-FIRST.md). Off: the oldest bill first, and every box
    # comes. It needs expected_buying.
    pays_first: bool = False
    # Whether a supplier that has waited for months ends it (ENDS-IT.md). It needs expected_buying.
    supplier_ends_it: bool = False
    # When the owner retires or falls ill (OWNER-LEAVES.md). None: they stay.
    leaving: Leaving | None = None
    # Whether what lands is typed in only when somebody unpacks it (BOXES-WAIT.md). The owner sees
    # the box in the back room and does not order again what is in it.
    typed_in_later: bool = False
    # What the owner expected to buy in a week from each supplier when the store opened, in cents
    # and by id. The suppliers' limits go by it. None: nobody buys on credit.
    expected_buying: Mapping[str, int] | None = None
    # What the owner planned to take in a week when the run began, in cents, for the days before it
    # on which the shop was open already (STEADY-START.md). It does nothing without the one above.
    # None: on those days it took nothing.
    planned_sales_cents: float | None = None
    # For how many days after first_day a launch is still of the opening range, and no collection.
    launch_days: int = LAUNCH_DAYS
    # Whether the store ever brings in a collection. Only what the owner drops depends on it.
    renews_its_range: bool = False
    # How well this owner judges a style before it sells. Hidden, like what follows from it. None:
    # the owner has no opinion, and every first buy is the usual number of packs, or what
    # first_buys_by_sales makes of it.
    catalog_habits: CatalogHabits | None = None
    # Whether owners of this run may see seasons coming, and what this one expects. Hidden. None:
    # this one sees none.
    season_view: bool = False
    seasons: SeasonView | None = None
    # How often each supplier has none left, by id. Hidden: the owner only knows what a supplier has
    # answered. None: a supplier always has everything.
    stock_of: Mapping[str, SupplierStock] | None = None
    # How wanted each item truly is, by which a brand sells out of a seasonal one in its season
    # (HITS-AGAIN.md). Hidden: no decision of the owner may read it. It needs style_seasons and
    # stock_of. None: a brand has as much of a seasonal shoe as of any other.
    wanted_truly: Mapping[tuple[str, str], float] | None = None
    # Whether the shoes come in runs of their own (size_runs.py), and a size has its place in one.
    size_runs: bool = False
    # The variants the store hears of during the run, with the day its records list them. The
    # owner knows nothing of one before that day, and all of rows counts as known without this.
    listed_later: Mapping[str, date] = field(default_factory=dict)
    # What costs something else from a day on, by variant, with its new amounts (PRICE-RISES.md).
    # As private as _coming: the owner learns of one on the morning of its day.
    new_prices: Mapping[str, tuple[NewPrice, ...]] = field(default_factory=dict)

    policy: Buyer = field(init=False)
    # The range by variant as it was drawn, and then with the costs and the prices of today, twice.
    # rows never changes: an owner who starts over begins with it.
    _as_drawn: dict[str, Variant] = field(init=False)
    _rows_today: tuple[Variant, ...] = field(init=False)
    _row: dict[str, Variant] = field(init=False)
    # The full price that the tag goes by, of what gets a new price during the run and is on sale.
    _full_price: dict[str, int] = field(init=False, default_factory=dict)
    # What each pair that was sold cost on the day of its sale, by the sale, until it is back.
    _cost_of_sale: dict[str, int] = field(init=False, default_factory=dict)
    # What each supplier is like, by id. None: like every other one. The owner may not know this.
    # With supplier_kinds these are the habits that fit its kind.
    habits_of: dict[str, SupplierHabits | None] = field(init=False)
    # The kind of each brand, by id. Hidden too. Empty: brands are of no kind.
    _kinds: dict[str, SupplierKind] = field(init=False, default_factory=dict)
    suppliers: dict[str, SupplierTerms] = field(init=False)  # what each one agreed to, by id
    terms: dict[str, Terms] = field(init=False)  # by variant
    # By variant: the supplier's carton for its style and colour. Empty when there are no cartons.
    carton_offers: dict[str, CartonOffer] = field(init=False)
    book: StoreBooks = field(init=False)
    # What the owner thinks of each style and colour before it sells. Empty without an opinion.
    _beliefs: dict[tuple[str, str], float] = field(init=False)
    # How often each supplier's bills go wrong, by id. Empty when every bill is right. The owner may
    # not know this.
    billing: dict[str, BillingRules] = field(init=False)
    # Deliveries on their way, by the day they really come. Nothing may read ahead in this.
    _coming: dict[date, list[tuple[Order, Fulfillment]]] = field(init=False, default_factory=dict)
    # How long the owner waits for a late order. None without late_patience.
    _patience: LatePatience | None = field(init=False)
    # Of tonight's orders, those the owner will cancel. As private as _coming.
    _cuts: list[OwnerCancels] = field(init=False, default_factory=list)
    # With two_sellers: what brings this owner to a second seller, who sells each shoe besides its
    # brand, what of tonight's list goes there by variant, and who got each such order.
    _around: LooksAround | None = field(init=False, default=None)
    _seconds: dict[tuple[str, str], SecondSeller | None] = field(init=False, default_factory=dict)
    _elsewhere: dict[str, SecondSeller] = field(init=False, default_factory=dict)
    _sold_by: dict[str, str] = field(init=False, default_factory=dict)
    # Credits the suppliers will give, by the day they come. As private as _coming.
    _credits: dict[date, list[Posting]] = field(init=False, default_factory=dict)
    # With owner_evenings: what this owner has time for. None: for everything. And the
    # suppliers with a bill that is due tonight and that they do not get to.
    _time: OwnersTime | None = field(init=False, default=None)
    _not_tonight: frozenset[str] = field(init=False, default=frozenset())
    # With typed_in_later: the boxes that nobody has opened, by delivery id, with what each brought.
    _unopened: dict[str, tuple[str, int]] = field(init=False, default_factory=dict)
    # The units typed in for each delivery whose bill still has to be looked at, by its id.
    _typed: dict[str, int] = field(init=False, default_factory=dict)
    # With pays_by_record: this morning's bills, until the evening shows what was typed in ...
    _to_compare: list[tuple[str, str, Posting, InvoiceMatch]] = field(
        init=False, default_factory=list
    )
    # ... what suppliers will prove to be right, by the day they do. As private as _coming ...
    _proofs: dict[date, list[_Proof]] = field(init=False, default_factory=dict)
    # ... and the bills of which a part was paid while the rest was held back.
    _part_paid: set[str] = field(init=False, default_factory=set)
    # The evening a supplier proved to be right about a bill of which the store had paid the rest.
    # Until then what is left was in dispute, and a supplier does not hold that against a store.
    _settled_on: dict[str, date] = field(init=False, default_factory=dict)
    # With stock_of: what the supplier will say to orders it cannot fill, by order. As private as
    # _coming ...
    _answers: dict[str, NoneLeft] = field(init=False, default_factory=dict)
    # ... and what the owner has read in the records of those that were answered: from which day
    # there is more of a variant, and the items (a style in a colour) that are not made any more.
    _more_from: dict[str, date] = field(init=False, default_factory=dict)
    _not_made: set[tuple[str, str]] = field(init=False, default_factory=set)
    # The size indexes in which each item comes, the smallest first. Some sizes of the store's run
    # can be missing.
    _sizes_of: dict[tuple[str, str], list[int]] = field(init=False, default_factory=dict)
    # Units that have come in so far, by order.
    _received: Counter[str] = field(init=False, default_factory=Counter)
    # By supplier: how many orders something has come of so far, and the days all of those
    # waited for their first box, added up.
    _orders_seen: Counter[str] = field(init=False, default_factory=Counter)
    _days_waited: Counter[str] = field(init=False, default_factory=Counter)
    # The order that was the first buy of a variant launching during the run, by variant.
    _first_buy: dict[str, str] = field(init=False, default_factory=dict)
    # How this owner refills carefully. None: they do not.
    _careful: CarefulRefills | None = field(init=False)
    # What this owner takes for a fast mover. None: the owner does not ask.
    _proof: CarefulRefills | None = field(init=False)
    # With it: the units ordered as refills so far and not cancelled, by variant.
    _refilled: Counter[str] = field(init=False, default_factory=Counter)
    # With style_seasons: how this owner goes about core styles, which ones they take for core, and
    # the first day of one season of every other item.
    _core_rule: CoreRule | None = field(init=False, default=None)
    _last_season: dict[tuple[str, str], float] = field(init=False, default_factory=dict)
    # Of all sizes that are not out of season, so far: units sold, and evenings on which one was
    # there. And the same two of each item in its season, with what the store had before it.
    _in_season: tuple[int, int] = field(init=False, default=(0, 0))
    _season_so_far: dict[tuple[str, str], list[int]] = field(init=False, default_factory=dict)
    # The days and the units sold of the last season of each item that the owner saw end.
    _season_seen: dict[tuple[str, str], tuple[int, int]] = field(init=False, default_factory=dict)
    # Of each style well out of its season: units sold at the full price, evenings on which a size
    # was there times how the item sells in its season, and what the store had sold before.
    _still_sells: dict[str, tuple[int, float, int, int]] = field(init=False, default_factory=dict)
    _core: frozenset[str] = field(init=False, default=frozenset())
    _seasons_begin: dict[tuple[str, str], date] = field(init=False, default_factory=dict)
    # The season each variant was last bought for. And what is due tonight.
    _season_bought: dict[str, date] = field(init=False, default_factory=dict)
    # Every order that was placed for a season, less those of which nothing came. It has them as
    # soon as they are placed, also when they are only a part of what was wanted.
    _season_orders: dict[str, tuple[date, frozenset[str]]] = field(init=False, default_factory=dict)
    _season_due: dict[str, date] = field(init=False, default_factory=dict)
    # With season_orders: until when each brand takes orders, which its shops know, and how this
    # owner goes about it. The second is hidden. None: they order nothing ahead.
    _books: dict[str, Book] = field(init=False, default_factory=dict)
    _ahead_rule: OrdersAhead | None = field(init=False, default=None)
    # The orders that went out ahead, with the units still to come and the first day of their
    # season, until nothing is to come. And every variant and season that has one, also once it is
    # there. An order that was called off as a whole is in neither.
    _ahead: dict[str, tuple[Order, int, date]] = field(init=False, default_factory=dict)
    _bought_ahead: set[tuple[str, date]] = field(init=False, default_factory=set)
    # Of those orders, what is too far away for the owner to count tonight, by variant and in cents.
    _far_units: Counter[str] = field(init=False, default_factory=Counter)
    _far_cents: int = field(init=False, default=0)
    # With slow_shoes: the items that the owner does not refill tonight.
    _slow: frozenset[tuple[str, str]] = field(init=False, default=frozenset())
    # With year_memory: each evening of the year before the days looked back on, with what was there
    # and what was sold that day. Then how often each size is in them, and its sales in them.
    _year: deque[tuple[date, frozenset[str], Counter[str]]] = field(
        init=False, default_factory=deque
    )
    _year_there: Counter[str] = field(init=False, default_factory=Counter)
    _year_sold: Counter[str] = field(init=False, default_factory=Counter)
    # The units that tonight's buys for a season were meant to have.
    _season_wants: dict[str, int] = field(init=False, default_factory=dict)
    # When the books were last brought up to date. Sales entered from then on are not in them.
    _booked_until: datetime = field(init=False, default=datetime.min.replace(tzinfo=UTC))
    # Bills as they were posted, oldest first, with rent and wages before everything else.
    _unpaid: list[Posting] = field(init=False, default_factory=list)
    # What the owner could still put in of their own when the store cannot pay its rent or wages.
    # The owner knows it, and no record of the store does.
    _own_money: int = field(init=False, default=0)
    # With credit_line: the shop's line and how its owner uses it, which is hidden, and what is open
    # on it. None: it has none.
    _line_of_credit: CreditLine | None = field(init=False, default=None)
    _debt: Debt = field(init=False, default=NO_DEBT)
    # With expected_buying: how many weeks of coming sales the owner spends ahead, and how far each
    # supplier trusts the store. The owner does not know the second.
    _weeks_ahead: float = field(init=False, default=0.0)
    _credit_rules: dict[str, SupplierCredit] = field(init=False, default_factory=dict)
    # The last evening on which a supplier had waited too long for its money, by id.
    _last_late: dict[str, date] = field(init=False, default_factory=dict)
    # With pays_first: how this owner picks (None: the oldest bill first), the brands that are paid
    # on their day, the bills that wait tonight, and who keeps their boxes until they are paid.
    _picks: PaysFirst | None = field(init=False, default=None)
    _lives_on: frozenset[str] = field(init=False, default=frozenset())
    _kept_for_later: frozenset[str] = field(init=False, default=frozenset())
    _keeps_boxes: frozenset[str] = field(init=False, default=frozenset())
    # With supplier_ends_it: when each supplier has had enough and what it does then, which ones
    # have ended it, the bills that each court is about, tonight's, and whether a court closes the
    # shop.
    _ends_rules: dict[str, EndsIt] = field(init=False, default_factory=dict)
    _ended: dict[str, Ended] = field(init=False, default_factory=dict)
    _claimed: dict[str, frozenset[str]] = field(init=False, default_factory=dict)
    _ended_tonight: list[SupplierEnds] = field(init=False, default_factory=list)
    _court_closes: bool = field(init=False, default=False)
    # How each supplier treats the store tonight, by id. Only what is not "credit".
    _standing: dict[str, Standing] = field(init=False, default_factory=dict)
    # What the owner may spend tonight on top of the cash.
    _credit: int = field(init=False, default=0)
    # Sales less refunds by the evening they were booked, in cents.
    _takings: Counter[date] = field(init=False, default_factory=Counter)
    # With other_costs: what was sold, and what came in at cost, since the last bill for it, in
    # cents. And how many times the loan was billed.
    _sold_unbilled: int = field(init=False, default=0)
    _goods_unbilled: int = field(init=False, default=0)
    # The same for what it costs to take goods in: the shipments, and the units in them.
    _shipments: set[tuple[date, str]] = field(init=False, default_factory=set)
    _came_in: int = field(init=False, default=0)
    _listener: Listener | None = field(init=False, default=None)
    _advice_tonight: tuple[Advice, ...] = field(init=False, default=())
    # Of the sizes that the owner orders otherwise tonight on the adviser's word: how many units
    # they would have ordered, and how many they do.
    _changed_tonight: dict[str, tuple[int, int]] = field(init=False, default_factory=dict)
    # The days on which the owner heard that somebody did not get this size.
    _heard: dict[str, list[date]] = field(init=False, default_factory=lambda: defaultdict(list))
    # The days on which somebody did not get this size, whoever knew of it. Hidden truth, filled in
    # only for the adviser of a diagnosis (tell_the_adviser), and read nowhere but in its list.
    _missed: dict[str, list[date]] = field(init=False, default_factory=lambda: defaultdict(list))
    # What tonight's line of a variant has on top of its sales for what the owner heard.
    _heard_as_sales: dict[str, int] = field(init=False, default_factory=dict)
    _loan_bills: int = field(init=False, default=0)
    # With cuts_hours: how this owner sets the hours of the staff, and the hours that are paid from
    # now on, of the usual ones. The first is hidden, and only the wage bills show the second.
    _hours_rule: CutsHours | None = field(init=False, default=None)
    _hours_bps: int = field(init=False, default=ALL_HOURS)
    # What the books say from the first day on, in cents: sales less refunds and less what the
    # goods had cost, all bills but those for goods, and the part of them for the staff. They are
    # never set back: whoever reads them keeps what they said at their own last look.
    _earned: int = field(init=False, default=0)
    _owed: int = field(init=False, default=0)
    _owed_to_staff: int = field(init=False, default=0)
    # What they said when the owner last looked to set the hours (cuts_hours). None: never yet.
    _hours_looked: Books | None = field(init=False, default=None)
    # With rescues: how this owner tries to save the shop, how bad they think it is with what they
    # have begun, and what the books said at their own last look. All three are hidden.
    _rescue_rule: Rescues | None = field(init=False, default=None)
    _trouble: Trouble = field(init=False, default_factory=Trouble)
    # Whether it closes because the owner leaves, and not for want of money.
    _leaves: bool = field(init=False, default=False)
    _trouble_looked: Books | None = field(init=False, default=None)
    # The loan they got: the evening it came in, what is due each month, and how many payments are
    # left. And its line in tonight's books.
    _new_loan: tuple[date, int] | None = field(init=False, default=None)
    _new_loan_left: int = field(init=False, default=0)
    _lent: list[BookPosting] = field(init=False, default_factory=list)
    # What they began and stopped tonight.
    _rescue_steps: list[tuple[str, str]] = field(init=False, default_factory=list)
    # What the shop paid each evening, in cents, without what the owner took.
    _paid_out: Counter[date] = field(init=False, default_factory=Counter)
    # What the goods had cost whose sale came into the records that evening, in cents. What was
    # brought back later still counts, as everywhere where the owner asks how much sells.
    _goods_sold: Counter[date] = field(init=False, default_factory=Counter)
    # With owner_pay: what is in the bank tonight beyond what this owner likes to have there, once
    # they have taken theirs, and the lines of what they took.
    _over: int = field(init=False, default=0)
    # What the books said on each of the evenings that such an owner still looks back to.
    _books_on: dict[date, Books] = field(init=False, default_factory=dict)
    _taken: list[BookPosting] = field(init=False, default_factory=list)
    # How those who are owed money answer an owner who asks for more time, for an owner with
    # rescues who has that on their list. Hidden.
    _time_rule: AsksForTime | None = field(init=False, default=None)
    # The new day of each bill that was put off, by its reference. The bill itself never changes:
    # it stays in the books as it was written, and _due says when it has to be paid.
    _put_off: dict[str, date] = field(init=False, default_factory=dict)
    # Of the landlord and each supplier, the bills that were not paid on their day, each with that
    # day. And the last evening on which the owner asked them for time, whatever they said.
    _paid_late: dict[str, set[tuple[str, date]]] = field(init=False, default_factory=dict)
    _asked_for_time: dict[str, date] = field(init=False, default_factory=dict)
    # The days that the landlord gave while nothing was owed. They are for the next rent.
    _rent_waits: int | None = field(init=False, default=None)
    # The last lower rent that the landlord agreed to, also once it is over. And the last evening on
    # which the owner asked for one.
    _lower_rent: LowerRent | None = field(init=False, default=None)
    _asked_for_less: date | None = field(init=False, default=None)
    # The same for winning shoppers back: what it costs and how many come for it, which the owner
    # does not know. And each time the owner did it, by _win_back.
    _win_rule: WinsBack | None = field(init=False, default=None)
    _won_back: list[tuple[date, date | None]] = field(init=False, default_factory=list)
    # What went into the books today. A bill is posted in the morning and handed over at night.
    _posted: list[Posting] = field(init=False, default_factory=list)
    _marked_down: dict[str, int] = field(init=False, default_factory=dict)
    # With markdown_coin: the coin of each shoe, by style and colour, and those of this evening.
    _coins: dict[tuple[str, str], Toss] = field(init=False, default_factory=dict)
    _coins_tonight: list[Toss] = field(init=False, default_factory=list)
    # With markdown_steps: the evening on which the owner last changed the markdown of a variant,
    # up or down. The new price is there from the next morning on.
    _tag_changed: dict[str, date] = field(init=False, default_factory=dict)
    _drop_rule: DropRule | None = field(init=False)  # None without range_drops
    # The evening each item was dropped from the range, by style and colour. It never comes back.
    _dropped: dict[tuple[str, str], date] = field(init=False, default_factory=dict)
    # With fills_gaps: the places of shoes that went back to a brand and that nothing new has taken.
    _empty_places: int = field(init=False, default=0)
    _ends_rule: SeasonEnds | None = field(init=False, default=None)
    # With season_ends: the last day of the season after which the owner last looked at an item.
    _season_looked: dict[tuple[str, str], date] = field(init=False, default_factory=dict)
    # Of those, the items whose leftovers were cleared out, and the variants that go tomorrow.
    _cleared: set[tuple[str, str]] = field(init=False, default_factory=set)
    _to_clear: tuple[str, ...] = field(init=False, default=())
    _campaigns: list[Campaign] = field(init=False, default_factory=list)
    _cut_since: dict[str, date] = field(init=False, default_factory=dict)
    _most_units: dict[tuple[str, str], int] = field(init=False, default_factory=dict)
    _to_count: tuple[str, ...] = field(init=False, default=())
    # With counts_are_work: what a count takes and how often it is wrong, and what the staff are
    # owed for the hours since the last payday, in cents.
    _count_work: CountsAreWork | None = field(init=False, default=None)
    _count_cents: float = field(init=False, default=0.0)
    # With stock_counts: this owner's way to count. Hidden. None: everything that is due.
    _counts_rule: StockCounts | None = field(init=False, default=None)
    # With smallest_orders: how much more than they need this owner takes to get an order through.
    # Hidden. None: no brand asks for that.
    _takes_more: TakesMore | None = field(init=False, default=None)
    # With pay_by_books: the owner with the pay that the books allowed on the last evening.
    _pays: OwnerPay | None = field(init=False, default=None)
    # The evening each variant was last put down for a count.
    _count_asked: dict[str, date] = field(init=False, default_factory=dict)
    _first_campaign_day: int = field(init=False)
    # The evenings the owner looks back on (28 without owner_habits), each with the variants that
    # had something on the record then. It is written down once and never changed, also when the
    # record turns out to have been wrong.
    _in_stock: deque[tuple[date, frozenset[str]]] = field(init=False)
    # With shared_shoppers: how far this owner allows for it, and tonight's answers by the day a
    # season begins.
    _shares: SharedShoppers | None = field(init=False, default=None)
    _parts: tuple[date, dict[date, float]] = field(init=False, default=(date.min, {}))
    # The same for the evenings of this owner's days of proof.
    _had_stock: deque[tuple[date, frozenset[str]]] = field(init=False)
    # What sells fast tonight, and the sizes of it that were there since it began to.
    _fast: dict[tuple[str, str], frozenset[str]] = field(init=False, default_factory=dict)
    # With hits_again: the seasonal items that are gone in every size tonight, before they could
    # prove that they sell fast. The season for which this owner last wanted more of each item,
    # which holds for all of it. And what they decided tonight, with the pace.
    _gone_early: frozenset[tuple[str, str]] = field(init=False, default=frozenset())
    _wants_more: dict[tuple[str, str], date] = field(init=False, default_factory=dict)
    _yes_tonight: list[WantsMore] = field(init=False, default_factory=list)
    # The closeouts this owner has made up their mind about, and those of tonight.
    _offers_seen: set[str] = field(init=False, default_factory=set)
    _offers_tonight: list[Offered] = field(init=False, default_factory=list)
    # With booking_discount or brand_swaps: this shop's account with its brands, what it asked them
    # tonight, and what went back this morning. By item: the boxes that came, and the variants of
    # which some came from a closeout.
    _accounts: BrandAccounts | None = field(init=False, default=None)
    _asked_brands: list[Asked] = field(init=False, default_factory=list)
    _went_back: set[str] = field(init=False, default_factory=set)
    _boxes: dict[tuple[str, str], list[tuple[date, int]]] = field(init=False, default_factory=dict)
    _bought_of: dict[str, list[tuple[date, int]]] = field(init=False, default_factory=dict)
    _from_closeouts: set[tuple[str, str]] = field(init=False, default_factory=set)
    _from_others: set[tuple[str, str]] = field(init=False, default_factory=set)  # two_sellers

    def __post_init__(self) -> None:
        self.policy = buyer(
            self.seed,
            self.store_id,
            allowance_floor=self.wait_floor,
            own_habits=self.owner_habits,
            owner=self.owner,
        )
        if self.spare_pct is not None:
            habits = replace(self.policy.habits, margin_pct=self.spare_pct)
            self.policy = replace(self.policy, habits=habits)
        if self.buying_rule != "owner":
            four_weeks = replace(self.policy.habits, look_back_days=SIMPLE_RULE_LOOK_BACK_DAYS)
            self.policy = replace(self.policy, habits=four_weeks)
        if not self.adaptive_buying:
            # The same owner with the same habits, who orders by the older rule.
            self.policy = replace(self.policy, adaptive=False)
        self.policy = replace(
            self.policy,
            flexible_launch=self.flexible_launch,
            partial_refills=self.partial_refills,
            seasons=self.seasons,
            first_buy_by_sales=self.first_buys_by_sales,
            first_units=self.first_units,
            one_back=self.one_back
            and self.buying_rule == "owner"
            and puts_one_back(self.seed, self.store_id),
            nearest_box=one_more_share(self.seed, self.store_id) if self.nearest_box else None,
            # Also under a simple rule: it refills on its own days, but the first buys stay the
            # owner's.
            order_days=order_days(self.seed, self.store_id, self.policy.review_days)
            if self.order_days
            else None,
        )
        if self.style_markdowns and self.markdowns:
            # An owner who marks nothing down has no way of doing it, and orders as ever.
            by_shoe = style_markdowns(self.seed, self.store_id)
            self.policy = replace(self.policy, style_markdowns=by_shoe)
            if self.markdown_steps:
                then = markdown_steps(self.seed, self.store_id)
                self.policy = replace(self.policy, markdown_steps=then)
        self._patience = (
            late_patience(self.seed, self.store_id, self.owner) if self.late_patience else None
        )
        self._careful = None
        if self.careful_refills and self.buying_rule == "owner":
            self._careful = careful_refills(self.seed, self.store_id)
        self._proof = self._careful
        if self.style_seasons is not None and self.buying_rule == "owner":
            known = self.style_seasons
            self._core_rule, self._core = known.rule, known.called_core
            self._proof = proof_of_fast(self.seed, self.store_id)
            self._seasons_begin = {
                item: day for item, day in known.begins.items() if item[0] not in self._core
            }
        if self.season_orders:
            if self.style_seasons is None:
                raise ValueError("Who orders for a season needs to know what is seasonal")
            self._books = {
                name: book_of(self.seed, name)
                for name in sorted({row.supplier_id for row in self.rows})
            }
            if self._core_rule is not None:
                self._ahead_rule = orders_ahead(self.seed, self.store_id)
        if self.booking_discount or self.brand_swaps:
            self._accounts = BrandAccounts(
                self.seed,
                self.store_id,
                deal_habits(self.seed, self.store_id),
                {row.supplier_id: offer_habits(self.seed, row.supplier_id) for row in self.rows},
                sends_back=self.brand_swaps,
                books_early=self.booking_discount,
            )
        if self.shared_shoppers:
            if self.style_seasons is None:
                raise ValueError("Who shares the shoppers of a season needs to know the seasons")
            if self._core_rule is not None:
                self._shares = shared_shoppers(self.seed, self.store_id)
        if self.hits_again and self.style_seasons is None:
            raise ValueError("Who orders a hit again needs to know what is seasonal")
        if self.wanted_truly is not None and None in (self.style_seasons, self.stock_of):
            raise ValueError("A brand that sells out needs to know what is seasonal and its stock")
        for row in sorted(self.rows, key=lambda row: row.size_index):
            self._sizes_of.setdefault((row.style_id, row.color), []).append(row.size_index)
        self._drop_rule = (
            drop_rule(self.seed, self.store_id, self.owner) if self.range_drops else None
        )
        if self.season_ends:
            self._ends_rule = season_ends(self.seed, self.store_id)
        if self.level_shelves is not None:
            if self._drop_rule is None:
                raise ValueError("Only an owner who drops items has leftovers to clear out")
            self._drop_rule = replace(self._drop_rule, per_arrival=self.level_shelves.per_arrival)
        if self.fixed_costs is not None:
            if self.store is None:
                raise ValueError("Rent and wages need the store that owes them")
            self._own_money = self.fixed_costs.own_money_cents
        if self.other_costs is not None and self.fixed_costs is None:
            raise ValueError("Other costs go with rent and wages: a store closes over them")
        if self.cuts_hours:
            if self.fixed_costs is None:
                raise ValueError("Who cuts the hours of the staff needs the wages to cut")
            self._hours_rule = cuts_hours(self.seed, self.store_id)
        if self.rescues:
            if self.fixed_costs is None:
                raise ValueError("Who saves a shop from its bills needs the bills")
            self._rescue_rule = rescues(self.seed, self.store_id, self.owner)
            if "ask for time" in self._rescue_rule.efforts:
                self._time_rule = asks_for_time(self.seed, self.store_id)
            if "win back" in self._rescue_rule.efforts:
                self._win_rule = wins_back(self.seed, self.store_id, self.expected_margin)
        if self.stock_counts:
            self._counts_rule = stock_counts(self.seed, self.store_id)
        if self.counts_are_work:
            if self._counts_rule is None:
                raise ValueError("What a count takes needs somebody who counts")
            self._count_work = counts_are_work(self.seed, self.store_id)
        if self.smallest_orders is not None:
            self._takes_more = takes_more(self.seed, self.store_id)
        if self.owner_pay is not None and self.fixed_costs is None:
            raise ValueError("What an owner may take home needs the bills that come first")
        if self.credit_line:
            if self.owner_pay is None:
                raise ValueError("A credit line needs the plan of what the shop pays in a month")
            self._line_of_credit = credit_line(
                self.seed,
                self.store_id,
                self.planned_week_cents * A_MONTH / 7,
                is_new=self.new_opening is not None,
            )
        self._beliefs = self._judge_the_styles()
        self._last_season = self._remember_last_season()
        if self.expected_buying is not None:
            self._weeks_ahead = weeks_ahead(self.seed, self.store_id)
            self._credit_rules = {
                name: supplier_credit(self.seed, name)
                for name in sorted({row.supplier_id for row in self.rows})
            }
        self.book = StoreBooks(self.store_id, self.currency, self.opening_cash)
        self._rows_today = self.rows
        self._as_drawn = self._row = {row.variant_id: row for row in self.rows}
        # The sales and the days in stock are counted over the same days, tonight included
        # (ml/docs/world/BUYING.md).
        self._in_stock = deque(maxlen=self.policy.habits.look_back_days)
        self._had_stock = deque(maxlen=None if self._proof is None else self._proof.proof_days)
        self._first_campaign_day = first_campaign_day(
            self.seed, self.store_id, self.policy.habits.campaign_review_days
        )
        self.habits_of = {
            name: supplier_habits(self.seed, name) if self.supplier_habits else None
            for name in sorted({row.supplier_id for row in self.rows})
        }
        if self.bad_spells and not self.supplier_habits:
            raise ValueError("A brand's bad spells go by its habits")
        if self.two_sellers:
            if self.stock_of is None:
                raise ValueError("Who asks a second seller goes by what the brand has")
            self._around = looks_around(self.seed, self.store_id)
        if self.supplier_kinds:
            if not (self.supplier_habits and self.one_shipment):
                raise ValueError("A kind of brand is about its habits and its boxes")
            # Before anything below reads the habits.
            self._kinds = {
                name: supplier_kind(self.seed, name, habits)
                for name, habits in self.habits_of.items()
            }
            self.habits_of = {name: kind.habits for name, kind in self._kinds.items()}
        elif self.brand_turns:
            raise ValueError("A turn is about what kind a brand is. It needs supplier_kinds")
        if self.pays_first:
            if self.expected_buying is None:
                raise ValueError("Who waits for their money needs the trust of the suppliers")
            self._picks = pays_first(self.seed, self.store_id)
            if self._picks is not None:
                self._lives_on = lives_on(self._picks, self.expected_buying)
            self._credit_rules |= {
                name: trust_of_its_kind(self.seed, name, self._credit_rules[name], kind.kind)
                for name, kind in self._kinds.items()
            }
        if self.supplier_ends_it:
            if self.expected_buying is None or self.fixed_costs is None:
                raise ValueError("Who ends it needs the trust of the suppliers, and rent or wages")
            kinds = {name: kind.kind for name, kind in self._kinds.items()}
            self._ends_rules = {
                name: ends_it(self.seed, name, kinds.get(name, "small"))
                for name in self._credit_rules
            }
        self.suppliers = {
            name: supplier_terms(
                self.seed,
                name,
                pack_limit=self.pack_limit,
                # The world's trials put a function of their own here that knows no habits.
                **({} if habits is None else {"habits": habits}),
            )
            for name, habits in self.habits_of.items()
        }
        self._ask_what_it_costs()
        self.billing = (
            {
                name: billing_rules(self.seed, name, habits=habits)
                for name, habits in self.habits_of.items()
            }
            if self.supplier_bills
            else {}
        )
        if self.owner_evenings:
            rule = owner_evenings(self.seed, self.store_id)
            quiet = None
            if self.quiet_minutes_each is not None:
                quiet = (uses_quiet(self.seed, self.store_id), self.quiet_minutes_each)
            self._time = OwnersTime(
                rule, self.seed, self.store_id, self.policy, self.first_day, quiet
            )

    def _judge_the_styles(self) -> dict[tuple[str, str], float]:
        """The belief behind the first buys, the same one that shaped the opening stock.

        An owner with a poor eye stays close to the usual packs, so the eye is the pull as well.
        """
        habits = self.catalog_habits
        if habits is None or habits.eye is None:
            return {}
        self.policy = replace(self.policy, belief_pull=habits.eye)
        beliefs = {
            (style, color): believed_appeal(
                self.seed, self.store_id, style, color, habits.eye, spread=habits.appeal_spread
            )
            for style, color in sorted({(row.style_id, row.color) for row in self.rows})
        }
        if self.fair_beliefs:
            # Over the range that the store's sales come from on the first day, the same one that
            # a last season is told against (_remember_last_season).
            there = sorted(
                {(row.style_id, row.color) for row in self.rows if row.launch <= self.first_day}
            )
            average = self.policy.average_times(beliefs[item] for item in there)
            self.policy = replace(self.policy, average_belief=average)
        return beliefs

    def _believed_times(self, item: tuple[str, str]) -> float:
        """How many times the usual buy the owner made of a shoe they have no season of to remember.

        It is where the memory of its first season starts from. That memory is laid beside what an
        average shoe sold, so with fair_beliefs it is told against the average belief, as the buy
        was. An owner without an opinion of the shoe took it for an average one.
        """
        believed = self._beliefs.get(item, 1.0) ** self.policy.belief_pull
        if item not in self._beliefs or self.policy.average_belief == 1.0:
            return believed
        return min(MOST_TIMES_USUAL, believed) / self.policy.average_belief

    def _remember_last_season(self) -> dict[tuple[str, str], float]:
        """How the seasonal items that the store has had before sold in their last season."""
        rule, habits = self._core_rule, self.catalog_habits
        if rule is None:
            return {}
        own_eye = 0.0 if habits is None or habits.eye is None else habits.eye
        known = {} if habits is None else {"spread": habits.appeal_spread}
        eye = max(rule.remembers, own_eye)
        had = {(row.style_id, row.color) for row in self.rows if self._had_a_season(rule, row)}
        # An appeal of 1 is the middle one, and a few hits lift the average far above it. What the
        # store sells of a size is an average, so the memory is told against the average as well.
        range_then = {
            (row.style_id, row.color) for row in self.rows if row.launch <= self.first_day
        }
        seen = {
            item: min(
                MOST_TIMES_USUAL, believed_appeal(self.seed, self.store_id, *item, eye, **known)
            )
            for item in sorted(range_then | had)
        }
        usual = sum(seen.values()) / len(seen) if seen else 1.0
        return {item: seen[item] / usual for item in sorted(had)}

    def _had_a_season(self, rule: CoreRule, row: Variant) -> bool:
        """Whether a season of this item was over in this store before the run began."""
        begins = self._seasons_begin.get((row.style_id, row.color))
        if begins is None or row.launch >= self.first_day:
            # What is on sale from the first day is the range the store always had.
            return begins is not None and row.launch == self.first_day
        # Its first season began when it went on sale. Is that over, the next one is still to come.
        return season_of(begins, rule.season_days, self.first_day)[0] > self.first_day

    def _todays_prices(self, today: date) -> Prices:
        """The price on every tag this morning, and the discount in it.

        A shoe that is sold at less, for a markdown or for an offer of a few days, keeps the full
        price it had, and the discount is a share of that. It gets the price of the new list when
        it is back at its full price. One that was dropped never does (PRICE-RISES.md).
        """
        published = prices(
            self.store_id, today, self._known(today), self._campaigns, accepted=self._marked_down
        )
        behind = []
        for name in self.new_prices:
            if name not in published.cents:
                continue  # it is not on sale yet
            row = self._row[name]
            stays = name in published.discounts or (row.style_id, row.color) in self._dropped
            full_cents = self._full_price.get(name, row.price_cents) if stays else row.price_cents
            self._full_price[name] = full_cents
            if full_cents != row.price_cents:
                behind.append(replace(row, price_cents=full_cents))
        if not behind:
            return published
        names = {row.variant_id for row in behind}
        marked = {name: bps for name, bps in self._marked_down.items() if name in names}
        tags = prices(self.store_id, today, behind, self._campaigns, accepted=marked)
        return replace(published, cents={**published.cents, **tags.cents})

    def _ask_what_it_costs(self) -> None:
        """Get every supplier's terms, by the piece and in cartons, at the costs of today.

        An order that is out has terms of its own, so nothing here changes what it costs.
        """
        self.terms = {
            row.variant_id: self.suppliers[row.supplier_id].at_cost(row.cost_cents)
            for row in self._rows_today
        }
        self.carton_offers = self._ask_for_cartons() if self.cartons else {}

    def _ask_for_cartons(self) -> dict[str, CartonOffer]:
        """What the suppliers sell in cartons: one for each style and colour, with all its sizes."""
        runs: dict[tuple[str, str], list[Variant]] = {}
        for row in self._rows_today:
            runs.setdefault((row.style_id, row.color), []).append(row)
        # A supplier promises its cartons as soon as anything else.
        offers = [
            replace(offer, lead_days=self.suppliers[offer.supplier_id].lead_days)
            for offer in (carton_offer(self.seed, run) for run in runs.values())
        ]
        return {variant_id: offer for offer in offers for variant_id, _ in offer.contents}

    def fresh(self) -> "WorldBackOffice":
        """The same owner on the first day: opening cash in the bank and empty books."""
        return replace(self)

    def settings(self) -> dict[str, object]:
        """What the world gave this owner to start with, for the run manifest."""
        settings: dict[str, object] = {
            "wait_floor": self.policy.allowance_floor,
            "opening_cash_cents": self.opening_cash,
            "opening_pack_limit": self.pack_limit,
            "supplier_terms": {name: asdict(terms) for name, terms in self.suppliers.items()},
        }
        for name in (
            "first_buys_by_sales",
            "flexible_launch",
            "partial_refills",
            "sold_is_established",
        ):
            if getattr(self, name):
                settings[name] = True
        if self.cartons:
            # A supplier has the same terms for all its cartons in one store.
            by_supplier = {offer.supplier_id: offer for offer in self.carton_offers.values()}
            settings["carton_terms"] = {
                name: {
                    "minimum_cartons": offer.minimum_cartons,
                    "tiers": [list(tier) for tier in offer.tiers],
                    "net_days": offer.net_days,
                }
                for name, offer in sorted(by_supplier.items())
            }
        if self.supplier_bills:
            settings["billing_rules"] = {name: asdict(r) for name, r in self.billing.items()}
        if self.owner_habits:
            # What this owner really goes by, so the look back is 28 days under a simple rule. The
            # four numbers of the buying routine are drawn with the habits and belong to them.
            habits = _written(self.policy.habits)
            if self.buying_rule != "owner":
                habits |= dict.fromkeys(_IDLE_UNDER_A_SIMPLE_RULE)
            for name in ("review_days", "skip_probability", "launch_packs", "cash_buffer_bps"):
                habits[name] = getattr(self.policy, name)
            settings["owner_habits"] = habits
        if self.owner is not None:
            settings["owner_types"] = asdict(self.owner)
        if self.season_view:
            # A simple buying rule follows no season, whatever its owner expects. Its first buys do
            # when they are sized by sales, because those ask the owner.
            follows = self.buying_rule == "owner" or self.first_buys_by_sales
            view = self.seasons if follows else None
            settings["season_view"] = None if view is None else _expected(view)
        drawn = {name: _written(habits) for name, habits in self.habits_of.items() if habits}
        if drawn:
            settings["supplier_habits"] = drawn
        if self.bad_spells:
            # The days themselves are for nobody: they follow from the seed.
            settings["bad_spells"] = {"days": list(SPELL_DAYS)}
        if self._around is not None:
            shoes = {(row.style_id, row.color): row for row in self.rows}
            sellers = [one for row in shoes.values() if (one := self._second_of(row)) is not None]
            settings["two_sellers"] = {
                "owner": asdict(self._around),
                "shoes": len(sellers),
                "of": len(shoes),
                "lead_days": {one.supplier_id: one.lead_days for one in sellers},
            }
        if self.one_shipment:
            settings["one_shipment"] = {
                name: {"apart": rule.apart, "no_box_on": list(rule.no_box_on)}
                for name in self.habits_of
                for rule in [ships(self.seed, name)]
            }
        if self._kinds:
            # The rest of a kind is in the numbers of supplier_habits above.
            settings["supplier_kinds"] = {
                name: {"kind": kind.kind, "short_boxes": kind.short_boxes}
                for name, kind in self._kinds.items()
            }
        if self.brand_turns:
            # All that it can meet in TOLD_YEARS, for it is not told here how long the run is.
            until = self.first_day + timedelta(days=365 * TOLD_YEARS)
            settings["brand_turns"] = {
                name: [
                    {"day": turn.day.isoformat(), "times": turn.times}
                    for turn in turns(self.seed, name, self.first_day, until)
                ]
                for name in self._kinds
            }
        if self._drop_rule is not None:
            settings["range_drops"] = asdict(self._drop_rule)
        if self._ends_rule is not None:
            settings["season_ends"] = asdict(self._ends_rule)
        if self._patience is not None:
            settings["late_patience"] = asdict(self._patience)
        if self.careful_refills:
            settings["careful_refills"] = None if self._careful is None else asdict(self._careful)
        if self.level_shelves is not None:
            depth = None if self.first_units is None else float(self.first_units)
            settings["level_shelves"] = asdict(self.level_shelves) | {"first_units": depth}
        if self.one_back:
            # None under a simple rule, which refills in its own way whatever its owner would do.
            follows = self.buying_rule == "owner"
            settings["one_back"] = self.policy.one_back if follows else None
        if self.policy.style_markdowns is not None:
            settings["style_markdowns"] = asdict(self.policy.style_markdowns)
        if self.policy.markdown_steps is not None:
            settings["markdown_steps"] = _followed(self.policy.markdown_steps, self.buying_rule)
        if self.fixed_costs is not None:
            settings["fixed_costs"] = asdict(self.fixed_costs)
        if self.other_costs is not None:
            settings["other_costs"] = asdict(self.other_costs)
        if self._hours_rule is not None:
            settings["cuts_hours"] = _hours(self._hours_rule)
        if self._rescue_rule is not None:
            settings["rescues"] = _tries(self._rescue_rule)
        if self.owner_pay is not None:
            settings["owner_pay"] = _takes_out(self.owner_pay)
        if self.credit_line:
            # None for a shop that has none.
            line = self._line_of_credit
            settings["credit_line"] = None if line is None else asdict(line)
        if self._time_rule is not None:
            settings["asks_for_time"] = asdict(self._time_rule)
            if self.fixed_costs.rent_cents:
                gives_way = yes_per_late(self.seed, self.store_id)
                settings["lower_rent"] = {"yes_per_late": gives_way}
        if self._win_rule is not None:
            settings["wins_back"] = asdict(self._win_rule)
        if self.fair_beliefs:
            # It follows from what the styles really are, so it is as hidden as they are.
            settings["fair_beliefs"] = {"average_belief": self.policy.average_belief}
        if self.nearest_box:
            settings["nearest_box"] = {"one_more_share": self.policy.nearest_box}
        if self.order_days:
            settings["order_days"] = _orders_on(self.policy.order_days)
        if self.season_orders:
            rule = self._ahead_rule
            settings["season_orders"] = {
                "books": {name: _takes_orders(book) for name, book in self._books.items()},
                "orders_ahead": None if rule is None else asdict(rule),
            }
        if self._time is not None:
            settings["owner_evenings"] = asdict(self._time.rule)
            if self._time.quiet is not None:
                share, minutes_each = self._time.quiet
                settings["quiet_hours"] = {"uses": share, "minutes_each": minutes_each}
        if self._counts_rule is not None:
            settings["stock_counts"] = _counts(self._counts_rule)
        if self.shared_shoppers:
            settings["shared_shoppers"] = None if self._shares is None else asdict(self._shares)
        if self._count_work is not None:
            settings["counts_are_work"] = asdict(self._count_work)
        if self._takes_more is not None:
            settings["smallest_order"] = {
                "brands": {name: asdict(rule) for name, rule in self.smallest_orders.items()},
                "takes_more": asdict(self._takes_more),
            }
        if self.expected_buying is not None:
            settings["supplier_credit"] = {
                "weeks_ahead": self._weeks_ahead,
                "expected_buying_cents": dict(self.expected_buying),
                "rules": {name: asdict(rule) for name, rule in self._credit_rules.items()},
            }
        if self.supplier_ends_it:
            settings["supplier_ends_it"] = {
                name: asdict(rule) for name, rule in sorted(self._ends_rules.items())
            }
        if self.pays_first:
            settings["pays_first"] = {
                "rule": None if self._picks is None else asdict(self._picks),
                "lives_on": sorted(self._lives_on),
            }
        return settings

    def interim_settings(self) -> dict[str, object]:
        """Every INTERIM value and rule this owner goes by, for the run manifest."""
        settings: dict[str, object] = {
            "net_days": {name: self._net_days(name) for name in self.habits_of}
            if self.supplier_habits
            else NET_DAYS,
            "payment_rule": ("rent and wages first, then " if self.fixed_costs else "")
            + ("the undisputed part " if self.supplier_bills else "")
            + "in full, from the due day on, once cash covers it, oldest first",
            "markdown_rule": "every proposal is accepted, from the next morning until the "
            "recorded units reach 0"
            + (" or the policy takes it back" if self.policy.markdown_steps else ""),
            "campaign_review_days": self.policy.habits.campaign_review_days,
            "first_campaign_day": self._first_campaign_day,
            "recount_rest_days": self.policy.habits.recount_rest_days,
        }
        if self.cartons:
            settings["carton_rule"] = CARTON_RULE
        if self.supplier_bills and self.supplier_habits:
            settings["low_bill_rule"] = (
                "a bill that is too low is paid as it is, and nobody asks for the rest"
            )
        if self.supplier_bills and self.pays_by_record:
            settings["wrong_record_rule"] = (
                "a bill is compared with the units typed into the stock record. What it asks above "
                "them is held back, and what the supplier was right about is paid after its usual "
                "wait for a credit. The item is counted on the morning after that"
            )
        if self.rescues:
            settings["loan_rule"] = (
                "every bill that is late is paid with a new loan on the evening it comes in. The "
                f"loan is billed on the same day of each month, or on day {LAST_LOAN_DAY} when it "
                "came later in the month"
            )
        return settings

    def _net_days(self, supplier_id: str) -> int:
        """How many days this supplier gives the store to pay. For cartons see their own terms."""
        habits = self.habits_of[supplier_id]
        return NET_DAYS if habits is None else habits.net_days

    def _known(self, today: date) -> Sequence[Variant]:
        """The variants the owner has heard of by today. Nothing else may reach a decision."""
        if not self.listed_later:
            return self._rows_today
        return [
            row
            for row in self._rows_today
            if self.listed_later.get(row.variant_id, date.min) <= today
        ]

    def _on_the_list_of(self, row: Variant, day: date) -> Variant:
        """A row of the range, as it was drawn, with its cost and its price of this day."""
        for new in reversed(self.new_prices.get(row.variant_id, ())):
            if new.day <= day:
                return replace(row, cost_cents=new.cost_cents, price_cents=new.list_price_cents)
        return row

    def _read_the_new_lists(self, today: date) -> None:
        """From this morning on buy at the costs of the lists that are good from today.

        What the tags say is another matter: see _todays_prices.
        """
        if not any(new.day == today for lines in self.new_prices.values() for new in lines):
            return
        self._rows_today = tuple(self._on_the_list_of(row, today) for row in self.rows)
        self._row = {row.variant_id: row for row in self._rows_today}
        self._ask_what_it_costs()

    # --- Before opening ---

    def morning(self, day: BusinessDay, visible: Visible) -> Morning:
        today = day.day
        arrived = tuple(
            self._settle(order, event, today)
            for order, event in self._without_what_is_kept(self._coming.pop(today, ()), today)
        )
        self._read_the_new_lists(today)
        self._maybe_start_a_campaign(today)
        published = self._todays_prices(today)
        recounts, self._to_count = self._to_count, ()
        work = self._count_work
        wrong = {} if work is None else miscounted(work, self.seed, self.store_id, today, recounts)
        clearings, self._to_clear = self._to_clear, ()
        return Morning(
            price_cents=dict(published.cents),
            discount_bps=dict(published.discounts),
            deliveries=arrived,
            recounts=recounts,
            miscounts=wrong,
            clearings=clearings,
            more_visits=self._come_for_it(today),
            hours_bps=self._hours_bps,
        )

    def _without_what_is_kept(
        self, coming: Sequence[tuple[Order, Fulfillment]], today: date
    ) -> list[tuple[Order, Fulfillment]]:
        """What really comes this morning. The boxes of a brand that waits for its money do not.

        INTERIM: it is asked again every morning, so they land on the morning after the bill is
        paid. Whatever else would happen to the same order waits with them, a cancellation too.
        """
        comes, kept, orders = [], [], set()
        for order, event in coming:
            keeps = self._seller_of(order) in self._keeps_boxes
            if (event.received and keeps) or order.order_id in orders:
                orders.add(order.order_id)
                kept.append((order, replace(event, due=today + timedelta(days=1))))
            else:
                comes.append((order, event))
        if kept:
            # Before what is due tomorrow anyway: the events of one order keep their order.
            tomorrow = today + timedelta(days=1)
            self._coming[tomorrow] = kept + self._coming.get(tomorrow, [])
        return comes

    def _settle(self, order: Order, event: Fulfillment, today: date) -> Delivery:
        """Book one delivery in. Settling posts the bill for what came, so nothing else may."""
        order_id, variant_id = order.order_id, order.variant_id
        supplier_id, of_the_brand = self._seller_of(order), order_id not in self._sold_by
        if self.supplier_bills and of_the_brand:
            invoice = self._settle_with_a_bill(supplier_id, order, event, today)
        else:
            invoice = self.book.settle(order_id, event, day=today)
        if invoice is not None:
            self._posted.append(invoice)
            self._unpaid.append(invoice)
            if of_the_brand:
                self._note_for_the_brands(order, event, invoice, today)
        ahead = self._ahead.pop(order_id, None)
        if event.received > 0 and self._received[order_id] == 0 and ahead is None:
            # The first box of this order. A later one says nothing new about the wait, and one
            # that was ordered months ahead says nothing about how long a box takes.
            self._orders_seen[supplier_id] += 1
            self._days_waited[supplier_id] += (today - order.placed).days
        self._received[order_id] += event.received
        if self.typed_in_later and event.received:
            self._unopened[event.event_id] = variant_id, event.received
        self._goods_unbilled += event.received * order.terms.unit_cents
        if event.received:
            self._shipments.add((today, supplier_id))
            self._came_in += event.received
        if self._first_buy.get(variant_id) == order_id and event.cancelled:
            # The supplier's last word on this order. If nothing of it ever came, the launch
            # still needs a first buy.
            if self._received[order_id] == 0:
                del self._first_buy[variant_id]
        elif event.cancelled:
            self._refilled[variant_id] -= event.cancelled
        if ahead is not None:
            _, units, starts = ahead
            if left := units - event.received - event.cancelled:
                self._ahead[order_id] = order, left, starts
            elif self._received[order_id] == 0:
                self._bought_ahead.discard((variant_id, starts))
        season = None if ahead is not None else self._season_bought.get(variant_id)
        placed_for, orders = self._season_orders.get(variant_id, (None, frozenset()))
        if event.cancelled and season is not None:
            # Some of it never comes, so the season still needs that. When enough was there without
            # an order for the season, it counted on this one.
            if placed_for != season or order_id in orders:
                del self._season_bought[variant_id]
        if event.cancelled and self._received[order_id] == 0 and order_id in orders:
            self._season_orders[variant_id] = placed_for, orders - {order_id}
        said = self._answers.pop(order_id, None)
        answer = None if said is None else NoneToSend(said.back)
        return Delivery(
            event.event_id, order_id, variant_id, event.received, event.cancelled, answer
        )

    def _note_for_the_brands(
        self, order: Order, event: Fulfillment, invoice: Posting, today: date
    ) -> None:
        """Remember this box for what may go back, and how its bill is to be paid."""
        if self._accounts is None:
            return
        row, cents = self._row[order.variant_id], event.received * order.terms.unit_cents
        self._boxes.setdefault((row.style_id, row.color), []).append((today, event.received))
        self._bought_of.setdefault(row.supplier_id, []).append((today, cents))
        days = self._accounts.bill(
            invoice.reference,
            row.supplier_id,
            order.order_id,
            order.placed,
            cents,
            standing=self._standing.get(row.supplier_id, "credit"),
        )
        if days is not None:
            self._put_off[invoice.reference] = today + timedelta(days=days)

    def _take_off_the_credits(self, today: date) -> None:
        """What the brands take off the bills, for booking early and for what went back.

        Once the owner is done comparing a bill with the box. What they dispute stays disputed: no
        credit for something else may pay for it.
        """
        if self._accounts is None:
            return
        open_still = {one[2].reference for one in self._to_compare}
        for bill in self._unpaid:
            name = bill.reference
            if name in open_still:
                continue
            cents = self._accounts.credit(name, self.book.payable_cents(name), today)
            if cents:
                held = self.book.held_cents(name)
                self._post(f"deal/{name}", "credit", name, cents, today)
                self.book.hold(name, held)

    def _settle_with_a_bill(
        self, supplier_id: str, order: Order, event: Fulfillment, today: date
    ) -> Posting | None:
        """Book a delivery in with the bill its supplier sent, which can be wrong.

        The books hold back what is too much. Whether and when the supplier gives a credit for it,
        and for how much of it, is settled here and kept in _credits until that day.

        INTERIM: a bill that is too low, which only supplier_habits makes, is owed and paid as it
        is. The owner says nothing, and the supplier never comes back for the difference.
        """
        rules, habits = self.billing[supplier_id], self.habits_of[supplier_id]
        bill = bill_for_receipt(self.seed, supplier_id, order, event, rules=rules, habits=habits)
        invoice = self.book.settle(order.order_id, event, day=today, bill=bill)
        if invoice is not None:
            match = self.book.invoice_match(invoice.reference)
            if self.pays_by_record:
                # What came is not typed in yet, and nobody but the simulator knows the number.
                self._to_compare.append((supplier_id, order.variant_id, invoice, match))
                return invoice
            credit = scheduled_credit(self.seed, invoice, match, rules=rules, habits=habits)
            if credit is not None:
                self._credits.setdefault(credit.day, []).append(credit)
        return invoice

    def _compare_with_the_record(self, today: date, visible: Visible) -> None:
        """Lay this morning's bills beside what was typed in, and hold back what is too much.

        The owner sees the bill, the price agreed and the units on the record, and nothing else.
        Who is right is settled here too, as the suppliers know what they sent. What they will do
        about it is kept until the day they do it.

        INTERIM: a supplier who was right says so after the days it usually takes for a credit, and
        one who was wrong never gives back more than the owner asked for. An owner who sees nothing
        wrong asks for nothing.

        A box that nobody has unpacked (boxes_wait) is not on the record yet, so its bill waits. So
        does one that the owner has no time for (owner_evenings). Once a bill is paid nobody looks
        at it again.
        """
        if not self.pays_by_record:
            return
        self._typed |= {row.delivery_id: row.received_units for row in visible.receipts_on(today)}
        typed, unpaid = self._typed, {bill.reference for bill in self._unpaid}
        waiting = [one for one in self._to_compare if one[2].reference in unpaid]
        ready = [one for one in waiting if one[3].bill.receipt_id in typed]
        if self._time is not None:
            whose = self._time.checks_now([one[0] for one in ready])
            ready = [one for one in ready if one[0] in whose]
        done = {one[2].reference for one in ready}
        for supplier_id, variant_id, invoice, match in ready:
            on_record = replace(match, received=typed[match.bill.receipt_id])
            held = max(0, on_record.difference_cents)
            self.book.hold(invoice.reference, held)
            if not held:
                continue
            rules, habits = self.billing[supplier_id], self.habits_of[supplier_id]
            credit = scheduled_credit(self.seed, invoice, match, rules=rules, habits=habits)
            if credit is not None:
                credit = replace(credit, cents=min(credit.cents, held))
                self._credits.setdefault(credit.day, []).append(credit)
            if (owed := held - max(0, match.difference_cents)) > 0:
                day = today + timedelta(days=rules.credit_days)
                self._proofs.setdefault(day, []).append(_Proof(variant_id, invoice, owed))
        self._to_compare = [one for one in waiting if one[2].reference not in done]
        still = {one[3].bill.receipt_id for one in self._to_compare}
        self._typed = {name: units for name, units in typed.items() if name in still}

    def _hear_from_suppliers(self, today: date) -> tuple[str, ...]:
        """Take back what was held back for no reason. Answers with the items to count for it."""
        proofs = self._proofs.pop(today, [])
        for proof in proofs:
            reference = proof.invoice.reference
            self.book.hold(reference, self.book.held_cents(reference) - proof.cents)
            if proof.invoice not in self._unpaid:
                # All that was not in dispute is paid, so the supplier waits from tonight on. When
                # it is not paid, the bill stays as late as it was.
                self._settled_on[reference] = today
                self._unpaid.append(proof.invoice)
                self._unpaid.sort(key=lambda bill: (not _comes_first(bill), bill.day))
        return tuple(proof.variant_id for proof in proofs)

    def _maybe_start_a_campaign(self, today: date) -> None:
        """INTERIM: now and then the owner may put something on offer, from this morning on.

        Usually every 28 days, and with owner_habits on a beat of the owner's own.

        The day is drawn here and not the evening before, because a campaign starts on the day
        it is drawn for. Drawn after the close, a one-day campaign would never be seen.
        """
        self._campaigns = [offer for offer in self._campaigns if offer.stop > today]
        days_in = (today - self.first_day).days - self._first_campaign_day
        habits = self.policy.habits
        if self._time is not None and owner_away(self.seed, self.store_id, today) is not None:
            return
        if self.sales_rule is not None:
            sale = self.sales_rule.storewide_today(today) if self.campaigns else None
            if sale is not None:
                self._campaigns.append(
                    Campaign(self.store_id, today, today, sale[0], sale[1], None, None)
                )
            return
        if self.campaigns and days_in >= 0 and days_in % habits.campaign_review_days == 0:
            offer = campaign(self.seed, self.store_id, today, self._known(today), habits=habits)
            if offer is not None:
                self._campaigns.append(offer)

    # --- After the close ---

    def _share_out_the_evening(self, today: date, visible: Visible) -> None:
        """With owner_evenings: how much of tonight goes to what, by what there is to do."""
        if self._time is None:
            return
        self._time.sit_down(
            today,
            visible,
            [self._on_the_list(row, today, visible) for row in self._known(today)],
            to_check=[one[0] for one in self._to_compare],
            bills=self._to_pay_by_hand(today),
        )

    def _to_pay_by_hand(self, today: date) -> list[tuple[str, date]]:
        """The bills that are due and that somebody has to sit down for: whom each is from, and its
        day. Rent, wages and the bank are paid without that."""
        return [
            (_who_sent(bill), self._due(bill))
            for bill in self._unpaid
            if not _comes_first(bill)
            and self._due(bill) <= today
            and self.book.payable_cents(bill.reference)
        ]

    def _on_the_list(self, row: Variant, today: date, visible: Visible) -> OnTheList:
        """What the owner has in mind of one size before they look at it."""
        name = row.variant_id
        sells = not self._is_given_up(row)
        to_come = row.launch > today
        buys = self._season_buy_due(row, today) is not None
        if to_come and name not in self._first_buy:
            out_by = self.terms[name].lead_days + self.policy.launch_buffer_days
            buys = buys or row.launch - timedelta(days=out_by) <= today
        there = visible.recorded_units(name) > 0 or self._on_order(name) > 0
        return OnTheList(
            name,
            row.supplier_id,
            visible.units_sold(name, self._look_back_from(today), today),
            is_carried=(sells or there) and not to_come,
            buy_is_due=sells and buys,
        )

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        today = day.day
        # Not only today's sales: one keyed in late is posted on the evening it is in the records.
        for sale in visible.sales_entered_since(self._booked_until):
            self._post(f"sale/{sale.event_id}", "sale", sale.event_id, sale.paid_cents, today)
            # One line on the till is one unit. It takes off what the shoe cost on the list of the
            # day it was sold, whatever this pair was bought for.
            drawn = self._as_drawn[sale.variant_id]
            cost_cents = self._on_the_list_of(drawn, sale.day).cost_cents
            self._cost_of_sale[sale.event_id] = cost_cents
            self._earned += sale.paid_cents - cost_cents
            self._goods_sold[today] += cost_cents
        self._booked_until = day.closes_at
        self._see_what_was_opened(today, visible)
        # The refund names the sale it undoes. The books refuse one for more than was paid. The
        # money is already with the shopper, so it leaves the bank even when that goes below 0.
        for back in visible.returns_on(today):
            self._post(f"refund/{back.event_id}", "refund", back.sale_id, back.refund_cents, today)
            self._earned -= back.refund_cents
            if back.restocked:
                self._earned += self._cost_of_sale.pop(back.sale_id)
                self._refilled[back.variant_id] += 1
        self._share_out_the_evening(today, visible)
        self._compare_with_the_record(today, visible)
        for credit in self._credits.pop(today, ()):
            self.book.post(credit)
            self._posted.append(credit)
        self._take_off_the_credits(today)
        record_was_wrong = self._hear_from_suppliers(today)
        self._see_what_went_back(today, visible)
        clearings = self._sell_the_leftovers(today, visible)
        self._owe_rent_and_wages(today, visible)
        self._court_takes(today)
        self._pay_bills(today)
        self._see_who_ends_it(today)
        self._pay_the_line_back(today)
        self._look_at_trouble(today, visible)
        self._pay_the_owner(today, visible)
        closes = self._closes_for_good(today)
        self._ask_who_gives_credit(today)
        # An owner who closes tonight orders nothing any more.
        orders, planned, deferred, too_small = (
            ([], [], (), ()) if closes else self._review(today, visible)
        )
        if record_was_wrong and not closes:
            # What leaves the store in the morning is not counted: the record goes to 0 anyway.
            count = tuple(v for v in record_was_wrong if v not in self._to_clear)
            self._to_count = tuple(dict.fromkeys(self._to_count + count))
            self._count_asked |= dict.fromkeys(count, today)
        posted, self._posted = self._posted, []
        cuts, self._cuts = self._cuts, []
        steps, self._rescue_steps = self._rescue_steps, []
        wants_more, self._yes_tonight = self._yes_tonight, []
        lent, self._lent = self._lent, []
        offers, self._offers_tonight = self._offers_tonight, []
        taken, self._taken = self._taken, []
        asked, self._asked_brands = self._asked_brands, []
        ended, self._ended_tonight = self._ended_tonight, []
        coins, self._coins_tonight = self._coins_tonight, []
        return Evening(
            cash_cents=self.book.cash_cents,
            payable_cents=self.book.due_through(date.max),
            orders=tuple(orders),
            postings=tuple(BookPosting(p.kind, p.reference, p.cents, p.due) for p in posted)
            + clearings
            + tuple(lent)
            + tuple(taken),
            planned=tuple(planned),
            cancels=tuple(cuts),
            deferred=deferred,
            too_small=too_small,
            dropped=tuple(item for item, evening in self._dropped.items() if evening == today),
            rescue_steps=tuple(steps),
            wants_more=tuple(wants_more),
            advice=self._advice_tonight,
            offers=tuple(offers),
            brand_deals=tuple(asked),
            time_spent=None if self._time is None else self._time.spent(),
            coins=tuple(coins),
            closes_for_good=closes,
            ended_by=tuple(ended),
        )

    def _post(self, event_id: str, kind: Kind, reference: str, cents: int, today: date) -> None:
        posting = Posting(event_id, self.store_id, self.currency, today, kind, reference, cents)
        self.book.post(posting)
        self._posted.append(posting)
        if kind in ("sale", "refund"):
            self._takings[today] += cents if kind == "sale" else -cents
        if kind == "sale":
            self._sold_unbilled += cents
        if kind == "payment":
            self._paid_out[today] += cents

    def _see_what_went_back(self, today: date, visible: Visible) -> None:
        """Tell the brands' accounts how many pairs really left for them this morning."""
        if self._accounts is not None:
            self._went_back = {
                gone.variant_id
                for gone in visible.cleared_on(today)
                if self._accounts.left(today, gone.variant_id, gone.units)
            }

    def _sell_the_leftovers(self, today: date, visible: Visible) -> tuple[BookPosting, ...]:
        """Book the money for what was cleared out this morning, as a line of a kind of its own.

        The world's books have no such kind. To them it is money that came in, like a sale, and
        the store's records never call it one: a forecast would take it for shoppers.
        """
        if self.level_shelves is None:
            return ()
        lines = []
        for gone in visible.cleared_on(today):
            if gone.variant_id in self._went_back:
                continue
            cost_cents = self._row[gone.variant_id].cost_cents
            cents = clearing_cents(self.level_shelves, cost_cents, gone.units)
            if cents == 0:
                continue
            name = f"clearing/{gone.variant_id}/{today}"
            self.book.post(Posting(name, self.store_id, self.currency, today, "sale", name, cents))
            lines.append(BookPosting("clearing", name, cents))
        return tuple(lines)

    def _owe_rent_and_wages(self, today: date, visible: Visible) -> None:
        """Post the rent and the wages that fall due today, ahead of what suppliers are owed.

        And whatever else a store owes for being there. Of that, only what cannot wait goes ahead
        of the suppliers: a bill for winning shoppers back does not.
        """
        if self.fixed_costs is None:
            return
        for bill in (
            *bills(self.seed, self.store, self._costs_billed(today), today),
            *self._others(today),
            *self._for_the_stock(today, visible),
            *self._repairs(today),
            *self._every_month(today),
            *self._covers(today),
            *self._counted(today),
            *self._back_to_the_bank(today),
            *self._interest(today),
            *self._efforts(today),
        ):
            self.book.post(bill)
            self._posted.append(bill)
            self._unpaid.append(bill)
            if self._rent_waits is not None and _waits_for_money(bill) == LANDLORD:
                self._put_off[bill.reference] = due_now(bill.due, today, self._rent_waits)
                self._rent_waits = None
            self._owed += bill.cents
            if bill.reference.startswith("staff/"):
                self._owed_to_staff += bill.cents
        # Python keeps the order of what compares as equal, so the oldest still goes first.
        self._unpaid.sort(key=lambda bill: not _comes_first(bill))
        self._look_at_the_books(today)

    def _look_at_the_books(self, today: date) -> None:
        """Set the hours of the staff by what the store earned and owed since the last look.

        The owner has the store's own books and nothing else: sales as they were keyed in, refunds
        and bills. Today's bills are posted by now, so the new hours count from tomorrow on.
        """
        rule = self._hours_rule
        if rule is None or not looks_tonight(rule, self.first_day, today):
            return
        self._hours_bps = hours_from_now_on(
            rule, self._hours_bps, self.books_since(self._hours_looked)
        )
        self._hours_looked = self.books_so_far()

    def books_so_far(self) -> Books:
        """What the store's own books say of all the days until now, this evening's lines included.

        Only what an owner can add up from the till and the bills. A rule that looks every so often
        keeps this, and asks books_since with it the next time.
        """
        return Books(self._earned, self._owed, self._owed_to_staff)

    def books_since(self, then: Books | None) -> Books:
        """What the books say of the days since they said then. None: since the first day.

        Every rule has a last look of its own, so two that look on other days read the same books
        and take nothing from each other.
        """
        now = self.books_so_far()
        if then is None:
            return now
        return Books(
            now.earned_cents - then.earned_cents,
            now.owed_cents - then.owed_cents,
            now.wages_cents - then.wages_cents,
        )

    def _costs_now(self, today: date) -> FixedCosts:
        """Rent and wages as they are by now, with every rise of the rent and the hours paid for."""
        costs = self.fixed_costs
        if self.other_costs is not None:
            rent = rent_now(self.other_costs, costs.rent_cents, self.first_day, today)
            costs = replace(costs, rent_cents=rent)
        return with_hours(costs, self._hours_bps)

    def _costs_billed(self, today: date) -> FixedCosts:
        """The same, with the rent that the landlord wants today when they agreed to take less.

        INTERIM: only the bill goes by it. An owner who works out how long the money lasts, what to
        keep back or what to borrow is careful, and still reckons with the old rent.
        """
        costs = self._costs_now(today)
        return replace(costs, rent_cents=rent_due(costs.rent_cents, today, self._lower_rent))

    def _others(self, today: date) -> list[Posting]:
        """What the bank and the carrier want today."""
        if self.other_costs is None:
            return []
        due = other_bills(
            self.other_costs,
            today,
            sales_cents=self._sold_unbilled,
            goods_cents=self._goods_unbilled,
            payments_made=self._loan_bills,
        )
        if today.day == 1:
            self._sold_unbilled = self._goods_unbilled = 0
        self._loan_bills += any(name == "bank/loan" for name, _ in due)
        return self._bills_of_today(due, today)

    def _repairs(self, today: date) -> list[Posting]:
        """What broke today and has to be paid at once. On most days nothing."""
        if self.breaks is None:
            return []
        # Who owns the building pays for what breaks in it too.
        rent = self.fixed_costs.rent_cents or self.rent_if_rented_cents
        due = repair_bills(self.breaks, self.seed, self.store_id, today, rent_cents=rent)
        return self._bills_of_today(due, today)

    def _every_month(self, today: date) -> list[Posting]:
        """Energy, insurance and the like, on the first of each month."""
        if self.every_month_cents == 0 or today.day != 1:
            return []
        return self._bills_of_today([("premises/overheads", self.every_month_cents)], today)

    def _covers(self, today: date) -> list[Posting]:
        """On a payday, what whoever stood in since the last one is owed."""
        costs = self.fixed_costs
        if self.cover is None or (today.toordinal() + costs.payday_phase) % costs.pay_every:
            return []
        since = max(self.first_day, today - timedelta(days=costs.pay_every - 1))
        cents = self.cover(since, today, self._hours_bps)
        return self._bills_of_today([("staff/cover", cents)] if cents else [], today)

    def _counted(self, today: date) -> list[Posting]:
        """On a payday, what the staff are owed for the hours of the counts since the last one."""
        costs = self.fixed_costs
        if (today.toordinal() + costs.payday_phase) % costs.pay_every:
            return []
        cents, self._count_cents = round(self._count_cents), 0.0
        return self._bills_of_today([("staff/count", cents)] if cents else [], today)

    def _for_the_stock(self, today: date, visible: Visible) -> list[Posting]:
        """What keeping the stock and taking it in cost, by what the record says is there."""
        if self.stock_rule is None or today.day != 1:
            return []
        there = {name: max(0, visible.recorded_units(name)) for name in self._as_drawn}
        due = stock_bills(
            self.stock_rule,
            today,
            units=sum(there.values()),
            at_cost=sum(n * self._as_drawn[name].cost_cents for name, n in there.items()),
            shipments=len(self._shipments),
            came_in=self._came_in,
        )
        self._shipments, self._came_in = set(), 0
        return self._bills_of_today(due, today)

    def _efforts(self, today: date) -> list[Posting]:
        """What it costs today that the owner tries to win shoppers back. On most days nothing."""
        rule, tries = self._win_rule, self._won_back
        due = [bill for began, ended in tries for bill in win_back_bills(rule, today, began, ended)]
        return self._bills_of_today(due, today)

    def _bills_of_today(self, due: Iterable[tuple[str, int]], today: date) -> list[Posting]:
        """Bills that are due on the day they come, by who sends them."""
        return [
            Posting(
                f"{name}/{today}",
                self.store_id,
                self.currency,
                today,
                "invoice",
                f"{name}/{today}",
                cents,
                today,
            )
            for name, cents in due
        ]

    def _due(self, bill: Posting) -> date:
        """The day this bill has to be paid by now.

        That is the day on the bill, or a later one: when a dispute about it was settled, or when
        whoever waits for the money gave the owner more time.
        """
        reference = bill.reference
        return max(
            bill.due,
            self._settled_on.get(reference, bill.due),
            self._put_off.get(reference, bill.due),
        )

    def _note_what_is_late(self, today: date) -> None:
        """Those who are owed money remember every bill that was not paid on its day.

        Asked before tonight's payments, so a bill that is paid a day late is here too. One that
        falls due tonight is not late yet, and one that was put off is late once the new day is
        over.
        """
        if self._time_rule is None:
            return
        for bill in self._unpaid:
            who, due = _waits_for_money(bill), self._due(bill)
            if who is not None and due < today:
                self._paid_late.setdefault(who, set()).add((bill.reference, due))

    def _late_cents(self, today: date) -> int:
        """All bills that should have been paid by tonight and are not."""
        return sum(
            self.book.payable_cents(bill.reference)
            for bill in self._unpaid
            if self._due(bill) <= today
        )

    # --- A card or a credit line ---

    def _interest(self, today: date) -> list[Posting]:
        """The interest on what is open, once a month. A bill that comes first, as for a loan."""
        rule = self._line_of_credit
        cents = 0 if rule is None else interest_cents(rule, self._debt, today)
        return self._bills_of_today([("bank/line", cents)] if cents else [], today)

    def _paid_with_the_line(self, today: date) -> frozenset[str]:
        """Take what the bank lacks for tonight's bills. Says which bills it is for.

        The owner goes through the bills as _pay_bills does, and moves the money for all of them at
        once and before any is paid, so the bank never pays with what it does not have. In the
        books it is money that a bank lends, as for a loan.
        """
        rule = self._line_of_credit
        if rule is None:
            return frozenset()
        cash_cents, debt, helped = self.book.cash_cents, self._debt, set()
        for bill in self._unpaid:
            cents = self.book.payable_cents(bill.reference)
            if (
                self._due(bill) > today
                or _who_sent(bill) in self._not_tonight
                or bill.reference in self._kept_for_later
            ):
                continue
            taken = takes_cents(rule, debt, today, bill_cents=cents, cash_cents=cash_cents)
            if taken:
                debt = after(debt, today, taken_cents=taken)
                helped.add(bill.reference)
            if taken or cents <= max(0, cash_cents):
                cash_cents += taken - cents
        self._move_from_the_line(debt.open_cents - self._debt.open_cents, today)
        self._debt = debt
        return frozenset(helped)

    def _move_from_the_line(self, cents: int, today: date) -> None:
        """Book the transfer. The store's records have one line for all of an evening.

        When a loan came in tonight the bills are gone through once more, and the line may be used
        again. The world's books take that as a line of its own, for no line in them ever changes.
        """
        if cents == 0:
            return
        name, before = f"bank/line-taken/{today}", 0
        for line in self._lent:
            if line.reference == name:
                before = line.cents
        event = f"{name}/more" if before else name
        self.book.post(Posting(event, self.store_id, self.currency, today, "sale", event, cents))
        self._lent = [line for line in self._lent if line.reference != name]
        self._lent.append(BookPosting("loan", name, before + cents))

    def _pay_the_line_back(self, today: date) -> None:
        """Pay back what the bank has tonight over what is late and the owner's cushion.

        In the books it is a bill that is paid at once, for no other line lets money go back to a
        bank. It is no cost of the shop: what was bought with it was one already. So it is not in
        books_so_far, and not in what the shop pays in a week. The interest is in both.
        """
        rule = self._line_of_credit
        if rule is None:
            return
        cents = pays_back_cents(
            rule,
            self._debt,
            cash_cents=self.book.cash_cents,
            late_cents=self._late_cents(today),
            a_week_cents=self.planned_week_cents,
        )
        if cents == 0:
            return
        self._debt = after(self._debt, today, paid_back_cents=cents)
        name = f"bank/line-back/{today}"
        about = self.store_id, self.currency, today
        for line in (
            Posting(name, *about, "invoice", name, cents, today),
            Posting(f"payment/{name}", *about, "payment", name, cents),
        ):
            self.book.post(line)
            self._posted.append(line)

    # --- What an owner in trouble can do ---

    def _look_at_trouble(self, today: date, visible: Visible) -> None:
        """Whether the shop runs out of money, and what the owner begins tonight to save it.

        The owner has the store's own records and nothing else: the bank balance, the bills, and
        what was earned and owed since they last looked. Asked after tonight's payments.
        """
        self._see_whether_the_owner_leaves(today)
        rule = self._rescue_rule
        if rule is None or not looks_at_the_bank(rule, self.first_day, today):
            return
        late_cents = self._late_cents(today)
        weeks = weeks_left(
            cash_cents=self.book.cash_cents,
            late_cents=late_cents,
            a_week_cents=weekly_cents(self._costs_now(today), self._monthly_cents()),
        )
        books = self.books_since(self._trouble_looked)
        self._trouble_looked = self.books_so_far()
        was = self._trouble
        self._trouble, begins = look(
            rule,
            was,
            today,
            weeks=weeks,
            left_cents=books.earned_cents - books.owed_cents,
            cannot=self._would_do_nothing(today, visible),
        )
        for effort in begins:
            self._begin(effort, today, late=late_cents > 0)
        self._ask_for_less_rent(today)
        self._rescue_steps += [(effort, "begins") for effort in begins]
        self._rescue_steps += [(effort, "ends") for effort in sorted(was.on - self._trouble.on)]
        # Nothing begins or ends but in a look, so this is the only time to say so.
        self._win_back(*self._trouble.since("win back"))

    def _see_whether_the_owner_leaves(self, today: date) -> None:
        """The evening on which an owner settles that they stop, whatever the bank says.

        Nothing is bought after it, as for who closes for want of money. Who closes for that
        already goes on with it.
        """
        gone = self.leaving
        if gone is None or today < gone.tells or self._trouble.closes is not None:
            return
        self._rescue_steps += [(effort, "ends") for effort in sorted(self._trouble.on)]
        self._rescue_steps.append((gone.why, "begins"))
        self._trouble = replace(self._trouble, on=frozenset(), closes=gone.closes)
        self._leaves = True
        sale = last_sale(gone, self.store_id)
        if sale is not None and self.campaigns:
            self._campaigns.append(sale)

    def _would_do_nothing(self, today: date, visible: Visible) -> frozenset[Effort]:
        """What the owner passes over tonight, for in this shop it would change nothing.

        Who began such a thing would wait weeks for it to help, and may not try it again for half
        a year. Passed over, it is still on their list for a later look.
        """
        idle: set[Effort] = set()
        pays = self._pays or self.owner_pay
        if pays is None or pays.pay_cents == 0:
            idle.add("own pay")  # nobody has a pay to cut
        if not self._whom_to_ask(today):
            idle.add("ask for time")
        if not self.campaigns:
            idle.add("sale")
        if not self.markdowns:
            idle.add("clear")
        rule = self._rescue_rule
        if self._a_loan(today)[0] == 0:
            idle.add("loan")  # a shop without rent and wages has nothing to borrow for
        if "narrow" in rule.efforts:
            # By the range as it is now. What the range look drops later tonight is not known yet.
            items = self._range_items(today, visible, self._on_sale(today))
            if not narrowed(rule, items):
                idle.add("narrow")
        return frozenset(idle)

    def _monthly_cents(self) -> int:
        """What falls due each month beside the rent: to a bank, and for energy and the like."""
        return self._to_the_bank_cents() + self.every_month_cents

    def _to_the_bank_cents(self) -> int:
        """What the store pays back to a bank in a month, as long as something is left to pay."""
        others = self.other_costs
        cents = 0
        if others is not None and self._loan_bills < others.loan_payments:
            cents = others.loan_cents
        if self._new_loan is not None and self._new_loan_left:
            cents += self._new_loan[1]
        return cents

    def _begin(self, effort: Effort, today: date, *, late: bool) -> None:
        """Do what is done on the evening on which an effort begins. late: some bill is late.

        A run without campaigns has no offers of any kind, so there an owner has no way to hold a
        sale.
        """
        match effort:
            case "loan":
                self._ask_the_bank(today, late=late)
            case "sale" if self.campaigns:
                sale = sale_on_everything(self._rescue_rule, self.store_id, today)
                self._campaigns.append(sale)
            case "close" if self.campaigns:
                # _closes_for_good asks for the day of the end.
                self._campaigns.append(closing_sale(self._rescue_rule, self.store_id, today))
            case "ask for time":
                self._ask_for_time(today)
            # The others are asked for tonight and on the evenings after it: "own pay" in
            # _pay_the_owner, "win back" at the end of the look, and the rest in the review:
            # "narrow" in _make_the_range_smaller, "freeze" and "light season" in
            # _what_they_still_buy and _is_refilled_now, and "clear" in _sell_off.

    def _ask_the_bank(self, today: date, *, late: bool) -> None:
        """Ask for a loan. The money is there tonight, and what is late is paid with it.

        In the books it is a line of a kind of its own, as for what was cleared out: to the world's
        books it is money that came in, and the store's records never call it a sale.

        INTERIM: the bills are paid tonight and not tomorrow. Else a landlord whose patience ends
        tonight would close a shop that has the money for the rent.
        """
        rule = self._rescue_rule
        lent, monthly_cents = self._a_loan(today)
        if lent == 0 or not bank_says_yes(self.seed, self.store_id, today, late=late):
            return
        name = f"bank/new-loan/{today}"
        self.book.post(Posting(name, self.store_id, self.currency, today, "sale", name, lent))
        self._lent.append(BookPosting("loan", name, lent))
        self._new_loan, self._new_loan_left = (today, monthly_cents), rule.loan_payments
        self._pay_bills(today)

    def _a_loan(self, today: date) -> tuple[int, int]:
        """What a bank would lend this shop tonight, and what would be due each month for it."""
        a_month = weekly_cents(self._costs_now(today)) / 7 * A_MONTH
        return loan(self._rescue_rule, a_month)

    def _back_to_the_bank(self, today: date) -> list[Posting]:
        """The bill for this month of the loan that the owner got. It comes first, like rent.

        INTERIM: it is due on the day of the month on which the money came, or on the last day that
        every month has.
        """
        if self._new_loan is None or self._new_loan_left == 0:
            return []
        since, cents = self._new_loan
        if today == since or today.day != min(since.day, LAST_LOAN_DAY):
            return []
        self._new_loan_left -= 1
        name = f"bank/new-loan/{today}"
        return [Posting(name, self.store_id, self.currency, today, "invoice", name, cents, today)]

    def _pay_the_owner(self, today: date, visible: Visible) -> None:
        """What the owner takes out of the shop tonight, once all bills that can be paid are paid.

        They have the bank balance, the bills, the orders and the stock, all from the store's own
        records. What they take is no cost of the shop, so the books that say how it does never
        have it (books_so_far). An owner who tries to save the shop, or who closes it, takes home
        nothing but the pay. And most take neither while those books show a loss. Who has just
        opened the shop waits some months for their first pay, and a year for what is over.
        """
        rule = self.owner_pay
        if rule is None:
            return
        # By the day a bill has to be paid by now: one that was put off is not late.
        unpaid = [
            (self._due(bill), self.book.payable_cents(bill.reference)) for bill in self._unpaid
        ]
        late_cents = sum(cents for due, cents in unpaid if due <= today)
        # What is open on a credit line is owed as well, and never late.
        owed_cents = sum(cents for _, cents in unpaid) + self._debt.open_cents
        a_week = weekly_cents(self._costs_now(today), self._monthly_cents())
        days = min((today - self.first_day).days + 1, SPENDING_DAYS)
        left_cents = self._left_lately_cents(today)
        in_a_loss = takes_nothing(rule, days, left_cents)
        if self.pay_plan is not None:
            rule = self._pays = pay_by_books(self.pay_plan, rule, days, left_cents)
        pay = pay_tonight(
            rule,
            self.seed,
            self.store_id,
            today,
            cash_cents=self.book.cash_cents,
            late_cents=late_cents,
            owed_cents=owed_cents,
            a_month_cents=a_week * A_MONTH / 7,
            share=self._rescue_rule.own_pay if "own pay" in self._trouble.on else 1.0,
        )
        if in_a_loss or not takes_a_pay(self.new_opening, self.first_day, today):
            pay = 0
        self._take_out("pay", pay, today)
        paid_out = sum(self._paid_out[today - timedelta(days=ago)] for ago in range(days))
        self._over = over_cents(
            rule,
            cash_cents=self.book.cash_cents,
            late_cents=late_cents,
            owed_cents=owed_cents,
            on_order_cents=self.book.reserved_cents,
            a_week_cents=weekly_spending(paid_out, days, planned_cents=self.planned_week_cents),
            shelves_cents=self._shelves_short_cents(today, visible, days),
        )
        if self._trouble.acting or self._trouble.closes is not None:
            self._over = 0
        may_go = not in_a_loss and takes_home(self.new_opening, self.first_day, today)
        if may_go and goes_home(rule, today):
            self._take_out("home", self._over, today)
            self._over = 0

    def _left_lately_cents(self, today: date) -> int:
        """What the last SPENDING_DAYS days left by the store's own books, or as many as there were.

        It is what the shop earned less what it owed for rent, wages and the like, tonight's lines
        included. To be asked once an evening: it also keeps what the books say tonight.
        """
        self._books_on[today] = self.books_so_far()
        # Before that many days have passed there is no such evening, and all days count.
        books = self.books_since(self._books_on.pop(today - timedelta(days=SPENDING_DAYS), None))
        return books.earned_cents - books.owed_cents

    def _goods_a_week(self, today: date, days: int) -> float:
        """What the goods cost that the shop sells in a week, by the sales of so many days."""
        sold = sum(self._goods_sold[today - timedelta(days=ago)] for ago in range(days))
        return weekly_spending(sold, days, planned_cents=self.planned_goods_cents)

    def _shelves_short_cents(self, today: date, visible: Visible, days: int) -> int:
        """What it would still cost to fill the shelves, by the sales of so many days."""
        stock = sum(
            (max(0, visible.recorded_units(name)) + self._on_order(name)) * row.cost_cents
            for name, row in self._row.items()
            if row.launch <= today
        )
        return shelves_short_cents(
            goods_cents=self._goods_a_week(today, days),
            stock_cents=stock,
        )

    def _take_out(self, what: str, cents: int, today: date) -> None:
        """Book what the owner takes, as a line of a kind of its own.

        The world's books have no such kind. To them it is a bill that is paid at once, and the
        store's records never call it one: it would look like a cost of the shop.
        """
        if cents == 0:
            return
        name = f"owner/{what}/{today}"
        about = self.store_id, self.currency, today
        self.book.post(Posting(name, *about, "invoice", name, cents, today))
        self.book.post(Posting(f"payment/{name}", *about, "payment", name, cents))
        self._taken.append(BookPosting("owner", name, cents))

    def _win_back(self, began: date | None, ended: date | None) -> None:
        """Note the last effort to win shoppers back: its first day, and the first day without it.

        began is None when there never was one, and ended while it goes on. Both are as
        rescues.Trouble.since says them, and saying the same twice changes nothing. An older effort
        is not forgotten: it can still bring people when the next one begins.
        """
        if began is None:
            return
        if self._won_back and self._won_back[-1][0] == began:
            self._won_back[-1] = began, ended
            return
        if self._won_back and (self._won_back[-1][1] is None or began < self._won_back[-1][1]):
            raise ValueError(f"{self.store_id} wins back again on {began}, before it had stopped")
        self._won_back.append((began, ended))

    def _come_for_it(self, today: date) -> float:
        """How many more people come today because of it, as a share of the usual visits.

        A second try can begin while the first still fades. They are the same people, so the two
        are not added up: the one that brings more of them counts.
        """
        rule, tries = self._win_rule, self._won_back
        factors = (visits_factor(rule, today, began, ended) for began, ended in tries)
        return max(factors, default=1.0) - 1

    def _whom_to_ask(self, today: date) -> list[str]:
        """Everybody who should have had their money by tonight, and always the landlord.

        The one who waits longest comes first. Nobody: an owner who pays no rent and owes no
        supplier anything that is due.
        """
        waits: dict[str, date] = {}
        for bill in self._unpaid:
            who, due = _waits_for_money(bill), self._due(bill)
            if who is not None and due <= today:
                waits[who] = min(due, waits.get(who, due))
        if self.fixed_costs.rent_cents:  # else the owner has the building, and there is no landlord
            waits.setdefault(LANDLORD, date.max)
        return sorted(waits, key=lambda name: (waits[name], name))

    def _ask_for_time(self, today: date) -> None:
        """Ask everybody whom this owner can ask for more time.

        A yes is for all of their bills that are not paid yet, also those that are not due, and for
        the next rent when the landlord is owed nothing. The owner has no more money to order with
        after it: what is owed is kept back for its day, whichever that is.
        """
        for who in self._whom_to_ask(today):
            days = more_days(
                self.seed,
                self.store_id,
                self._time_rule,
                who,
                today,
                late=[due for _, due in self._paid_late.get(who, ())],
                last_asked=self._asked_for_time.get(who),
            )
            self._asked_for_time[who] = today
            if days is None:
                continue
            theirs = [bill for bill in self._unpaid if _waits_for_money(bill) == who]
            for bill in theirs:
                self._put_off[bill.reference] = due_now(self._due(bill), today, days)
            if not theirs:
                self._rent_waits = days

    def _ask_for_less_rent(self, today: date) -> None:
        """Ask the landlord for a lower rent, at a look in the trouble in which they asked for time.

        INTERIM: asking for time is over in one evening, so it counts as going on until the trouble
        is over. An owner who has said that they will close asks for nothing any more.

        A yes is for the bills from tomorrow on. A no leaves what was agreed before as it is.
        """
        trouble = self._trouble
        asked_for_time = trouble.acting and any(
            effort == "ask for time" and day >= trouble.acting_since
            for effort, day in trouble.begun
        )
        if not asked_for_time or trouble.closes is not None or not self.fixed_costs.rent_cents:
            return
        known = {
            "late": [due for _, due in self._paid_late.get(LANDLORD, ())],
            "last_asked": self._asked_for_less,
            "was": self._lower_rent,
        }
        if not asks_for_less(today, **known):
            return
        agreed = lower_rent(self.seed, self.store_id, today, **known)
        self._asked_for_less = today
        if agreed is not None:
            self._lower_rent = agreed

    def _closes_for_good(self, today: date) -> bool:
        """Whether the landlord or the staff have waited long enough. Asked after the payments.

        Or whether a court asked for money tonight that the shop does not have, or the owner said
        they would close on purpose tonight.
        """
        if self.fixed_costs is None:
            return False
        if self.rescues and self._trouble.closes == today:
            why = self.leaving.why if self.leaving is not None and self._leaves else "close"
            self._rescue_steps.append((why, "ends"))
            return True
        if self._court_closes:
            return True
        late = [self._due(bill) for bill in self._unpaid if _comes_first(bill)]
        return closes_down(self.fixed_costs, today, min(late, default=None))

    def _late_with(self, supplier_id: str, today: date) -> list[Posting]:
        """The bills of this supplier that are past their day and of which there is some to pay."""
        return [
            bill
            for bill in self._unpaid
            if not _comes_first(bill)
            and _who_sent(bill) == supplier_id
            and self._due(bill) < today
            and self.book.payable_cents(bill.reference)
        ]

    def _chased_by(self) -> frozenset[str]:
        """Whose collector or court is after the owner."""
        return frozenset(name for name, ended in self._ended.items() if ended.chases)

    def _see_who_ends_it(self, today: date) -> None:
        """Which suppliers have had enough tonight, after the payments."""
        for name, rule in self._ends_rules.items():
            if name in self._ended:
                continue
            late = self._late_with(name, today)
            ended = ends_tonight(
                rule,
                today,
                oldest_due=min(map(self._due, late), default=None),
                late_cents=(cents := sum(self.book.payable_cents(b.reference) for b in late)),
            )
            if ended is not None:
                self._ended[name] = ended
                self._claimed[name] = frozenset(bill.reference for bill in late)
                self._ended_tonight.append(SupplierEnds(name, ended.does, cents, ended.court_day))

    def _court_takes(self, today: date) -> None:
        """What a court has given a supplier leaves the bank before anything else tonight.

        A shop that does not have it closes for good, and what there is stays for whoever sorts it
        out. INTERIM: nobody settles for a part of it, and the owner's own money is for the rent
        and the wages only, as everywhere.
        """
        for name, ended in self._ended.items():
            if ended.court_day != today:
                continue
            claimed = [b for b in self._unpaid if b.reference in self._claimed[name]]
            for bill in claimed:
                cents = self.book.payable_cents(bill.reference)
                if cents <= max(0, self.book.cash_cents):
                    if cents:
                        key = f"payment/{bill.reference}"
                        if bill.reference in self._part_paid:
                            key += "/rest"
                        self._post(key, "payment", bill.reference, cents, today)
                        if self.pays_by_record and self.book.held_cents(bill.reference):
                            self._part_paid.add(bill.reference)
                else:
                    self._court_closes = True
                    return
                self._unpaid.remove(bill)

    def _ask_who_gives_credit(self, today: date) -> None:
        """How each supplier treats the store tonight, once the bills are paid.

        And so how much the owner may spend before it is in: some weeks of what the store has taken
        lately, as far as the suppliers that still give credit allow.

        An owner with a credit line counts on their part of it too, less what is open on it. That
        can be below 0.
        """
        rule = self._line_of_credit
        self._credit = 0 if rule is None else orders_with_cents(rule, self._debt, today)
        if not self._credit_rules:
            return
        oldest: dict[str, date] = {}
        for bill in self._unpaid:
            if not _comes_first(bill):
                supplier_id = bill.reference.partition("/receipt/")[0]
                due = self._due(bill)
                oldest[supplier_id] = min(due, oldest.get(supplier_id, due))
        self._standing, keeps = {}, set()
        for name, rule in self._credit_rules.items():
            due = oldest.get(name)
            now = standing(rule, today, oldest_due=due, last_late=self._last_late.get(name))
            if name in self._ended:
                # It never gives credit again, and sends nothing while anything is past its day.
                now = "stopped" if self._late_with(name, today) else "cash"
            if now != "credit":
                self._standing[name] = now
            if is_too_late(rule, today, due):
                self._last_late[name] = today
                keeps.add(name)
        if self.pays_first:
            self._keeps_boxes = frozenset(keeps)

        a_week = self._takes_in_a_week(today)
        limits = [
            int(self._credit_rules[name].limit_weeks * cents)
            for name, cents in self.expected_buying.items()
            if name not in self._standing and self._net_days(name) > 0
        ]
        self._credit += credit_cents(self._weeks_ahead, a_week, limits)

    def _takes_in_a_week(self, today: date) -> float:
        """What the shop takes in a week by its sales of late."""
        taken = sum(self._takings[today - timedelta(days=n)] for n in range(SALES_DAYS))
        if self.planned_sales_cents is None:
            return taken / 4
        days = min(SALES_DAYS, (today - self.first_day).days + 1)
        return sales_of_a_week(taken, days, planned_cents=self.planned_sales_cents)

    def _who_can_wait(self, today: date) -> frozenset[str]:
        """The bills that this owner keeps for later tonight, and the others in their order.

        What comes first stays first. Then come the brands the shop lives on, with whoever keeps
        boxes of the shop, and then the others, the oldest first. Without rent and wages in the run
        there is nothing that the owner keeps money for but the brands.
        """
        rule = self._picks
        if rule is None:
            return frozenset()
        on_time = self._lives_on | self._keeps_boxes | self._chased_by()
        self._unpaid.sort(key=lambda bill: (not _comes_first(bill), _who_sent(bill) not in on_time))
        owed, first = [], Counter()
        for bill in self._unpaid:
            due, cents = self._due(bill), self.book.payable_cents(bill.reference)
            if _comes_first(bill):
                first[max(due, today)] += cents
            elif cents:
                owed.append(Owed(bill.reference, _who_sent(bill), cents, due))
        # The rent and the wages to come are on a day that the owner knows. INTERIM: what falls due
        # each month besides is spread over the month, as the sales are over the week.
        ahead = 0 if self.fixed_costs is None else rule.looks_ahead_days
        costs = self._costs_billed(today) if ahead else None
        for n in range(1, ahead + 1):
            day = today + timedelta(days=n)
            first[day] += sum(bill.cents for bill in bills(self.seed, self.store, costs, day))
        line = self._line_of_credit
        lends = 0 if line is None else lends_cents(line, self._debt, today)
        return waits_tonight(
            rule,
            today,
            owed,
            on_time=on_time,
            has_cents=self.book.cash_cents + lends,
            a_day_cents=self._takes_in_a_week(today) / 7 - self._monthly_cents() / A_MONTH,
            comes_first=first,
        )

    def _pay_bills(self, today: date) -> None:
        """INTERIM: pay each bill in full from its due day on, once the cash covers it.

        What the store disputes is not paid. It stays owed until the supplier gives a credit, and
        so does what a credit leaves out. A bill that is too low has nothing to dispute.
        The oldest bill goes first. One the store cannot pay tonight waits, and a smaller one
        after it may still be paid.

        With a credit line the owner takes what the cash lacks for a bill, all of it or nothing.

        Rent and wages are the exception. When the cash does not cover one on the day it falls due,
        nor a line, the owner pays it with money of their own, if they still have that much.
        """
        self._note_what_is_late(today)
        self._not_tonight = frozenset()
        if self._time is not None:
            self._not_tonight = self._time.not_tonight(self._to_pay_by_hand(today), today)
        self._kept_for_later = self._who_can_wait(today)
        by_line = self._paid_with_the_line(today)
        waiting = []
        for bill in self._unpaid:
            if _who_sent(bill) in self._not_tonight or bill.reference in self._kept_for_later:
                waiting.append(bill)
                continue
            cents = self.book.payable_cents(bill.reference)
            # A bill of which nothing is left to pay is no debt, also when the bank is below 0.
            covered = cents <= max(0, self.book.cash_cents)
            if self._due(bill) <= today and (covered or bill.reference in by_line):
                key = f"payment/{bill.reference}"
                if bill.reference in self._part_paid:
                    key += "/rest"
                if cents:  # 0 only with pays_by_record, for a box that nobody typed in
                    self._post(key, "payment", bill.reference, cents, today)
                    if self.pays_by_record and self.book.held_cents(bill.reference):
                        self._part_paid.add(bill.reference)
            elif _comes_first(bill) and self._due(bill) == today and cents <= self._own_money:
                self._own_money -= cents
                # On the day it is paid. The day on the bill can be weeks back when a landlord
                # gave time, and the books take no line before their last one.
                help_out = replace(out_of_pocket(bill), day=today)
                self.book.post(help_out)
                self._posted.append(help_out)
            else:
                waiting.append(bill)
        self._unpaid = waiting

    def _review(
        self, today: date, visible: Visible
    ) -> tuple[
        list[PlacedOrder],
        list[PlannedDelivery],
        tuple[str, ...],
        tuple[tuple[str, TooSmall], ...],
    ]:
        """Ask the buying policy what to do, and do it.

        The third of the four answers is what the policy wanted to order and the free money did
        not cover, or with partial_refills not all of. The last is what there was money for and was
        too small an order for the brand (smallest_orders). Nothing more is done about either: a
        variant still wanted tomorrow is asked for again.
        """
        self._advice_tonight = ()
        self._changed_tonight = {}
        self._elsewhere = {}
        self._see_what_became_of_advice(today, visible)
        self._read_the_answers(today, visible)
        for variant_id in visible.heard_on(today):
            self._heard[variant_id].append(today)
        self._note_what_is_in_stock(today, visible)
        # INTERIM: a markdown ends when the system says the last unit is gone.
        self._mark_down(
            {v: bps for v, bps in self._marked_down.items() if visible.recorded_units(v) > 0}, today
        )
        self._end_the_seasons(today, visible)
        self._look_at_the_range(today, visible)
        self._make_the_range_smaller(today, visible)
        fast = frozenset(item for item in self._fast if item not in self._dropped)
        came_in = self._typed_in(today, visible)
        self._note_what_is_far(today)
        self._slow = self._too_slow(today, visible)
        lines = [self._line(row, today, visible, fast, came_in) for row in self._known(today)]
        ahead = self._order_ahead(today, lines)
        if ahead:
            # What went out for a season is in the books by now. Nothing else is ordered of it
            # tonight: a shop has one line for a size on one evening.
            self._note_what_is_far(today)
            names = {order.variant_id for order, _ in ahead}
            lines = [
                replace(
                    self._line(self._row[line.visible.variant_id], today, visible, fast, came_in),
                    dropped=True,
                )
                if line.visible.variant_id in names
                else line
                for line in lines
            ]
        if self.owner_pay is not None:
            lines = [more_for_a_season(self.owner_pay, line, self._over) for line in lines]
        if self.rescues:
            lines = self._what_they_still_buy(lines)
        # Without owner_evenings the owner looks at everything there is.
        if self._time is None:
            looked, tonight = lines, self._decide(today, lines)
        else:
            looked = [line for line in lines if self._time.looks_at(line)]
            tonight = self._decide(today, looked, everything=lines)
        if self.adviser:
            tonight = self._take_advice(today, visible, looked, tonight)
        # No brand is asked about what goes to a second seller, who sends any order.
        others = [order for order in tonight.orders if order.variant_id in self._elsewhere]
        if others:
            tonight = replace(tonight, orders=tuple(o for o in tonight.orders if o not in others))
        decided, too_small = self._as_large_as_the_brands_want(today, looked, tonight, fast, lines)
        self._to_clear = self._leftovers(today, visible)
        ordered = {order.variant_id for order in decided.orders}
        ordered |= {order.variant_id for order in others}
        ordered |= {order.variant_id for order, _ in ahead}
        self._to_clear += self._send_back(today, visible, ordered)
        self._to_count = tuple(
            v
            for v in decided.recounts
            if v not in self._to_clear and self._count_is_due(v, today, visible)
        )
        if self._counts_rule is not None:
            self._to_count = self._in_their_own_way(self._counts_rule, today, visible, lines)
        elif self._time is not None:
            self._to_count = self._to_count[: self._time.counts_now(len(self._to_count))]
        self._count_asked |= dict.fromkeys(self._to_count, today)
        marked = {v: bps for v, bps in self._marked_down.items() if v not in decided.full_price}
        if self.markdowns:
            # INTERIM: the owner accepts every markdown the policy proposes.
            proposed = dict(decided.discounts)
            if self.sales_rule is not None:
                proposed = self._with_a_reason(self.sales_rule, lines, today)
            if self.markdown_coin:
                waits = still_waits(self._coins.values(), today)
                proposed = {v: bps for v, bps in proposed.items() if self._shoe(v) not in waits}
            if self._time is not None:
                proposed = self._time.tags_now(proposed)
            if self.markdown_coin:
                proposed = self._toss(proposed, marked, today)
            if any(effort == "clear" for effort, _ in self._trouble.begun):
                # But not one that would take a tag back up: what this owner cleared is cheaper
                # than that, and stays so when the clearing ends.
                proposed = {v: max(bps, marked.get(v, 0)) for v, bps in proposed.items()}
            marked |= proposed
            if "clear" in self._trouble.on:
                marked |= self._sell_off(today, lines, marked)
        # A season begins at the full price, whatever was left of the last one.
        marked = {
            v: bps
            for v, bps in marked.items()
            if self._season_start(self._row[v], today + timedelta(1)) != today + timedelta(1)
        }
        if self.no_empty_signs:
            there = {
                (self._row[x.visible.variant_id].style_id, self._row[x.visible.variant_id].color)
                for x in lines
                if x.visible.recorded > 0
            }
            marked = {
                v: bps
                for v, bps in marked.items()
                if (self._row[v].style_id, self._row[v].color) in there
            }
        self._mark_down(marked, today)
        if not self.cartons:
            placed = [self._place(order) for order in decided.orders]
            deferred = decided.deferred + decided.trimmed
            free_cents = decided.remaining_cents
        else:
            gone = frozenset(v for v, day in self._more_from.items() if day > today)
            gone |= {order.variant_id for order, _ in ahead}
            gone |= {order.variant_id for order in others}
            choice = cartons_instead(decided, self.carton_offers, gone)
            placed = [self._place(order) for order in choice.orders]
            free_cents = choice.free_cents
            for quote in choice.quotes:
                placed.extend(self._place_cartons(quote, today, free_cents))
                free_cents -= quote.total_cents
            deferred = choice.deferred
            # A carton brings some of it after all.
            coming = {name for quote in choice.quotes for name in quote.quantities}
            too_small = tuple(waits for waits in too_small if waits[0] not in coming)
        placed = ahead + placed + [self._place_elsewhere(order) for order in others]
        leftovers = self._look_at_closeouts(today, visible, placed, free_cents)
        placed += leftovers
        # What a brand sells off brings some of it after all, and wants no smallest order.
        taken = {order.variant_id for order, _ in leftovers}
        too_small = tuple(waits for waits in too_small if waits[0] not in taken)
        orders = [order for order, _ in placed]
        self._remember_the_advice(today, visible, orders)
        planned = [event for _, schedule in placed for event in schedule]
        return orders, planned, deferred, too_small

    def _shoe(self, variant_id: str) -> tuple[str, str]:
        row = self._row[variant_id]
        return row.style_id, row.color

    def _toss(
        self, proposed: dict[str, int], marked: Mapping[str, int], today: date
    ) -> dict[str, int]:
        """The markdowns of tonight without those of shoes whose coin says to wait."""
        known = self._coins.keys() | {self._shoe(v) for v, bps in marked.items() if bps}
        shoe_of = {v: self._shoe(v) for v in proposed}
        self._coins_tonight = tossed(self.seed, self.store_id, today, proposed, shoe_of, known)
        self._coins |= {(toss.style_id, toss.color): toss for toss in self._coins_tonight}
        waits = still_waits(self._coins_tonight, today)
        return {v: bps for v, bps in proposed.items() if shoe_of[v] not in waits}

    def _with_a_reason(
        self, rule: ReasonedSales, lines: Sequence[Line], today: date
    ) -> dict[str, int]:
        """The markdowns of an owner who clears a season before it ends.

        The owner has watched this shop since first_day and no longer. So a first cut waits for
        what it goes by to be there. A shoe in season is too many by the pace of the days the owner
        looks back on, and until the run has that many days there is no such pace: on the first
        evening one day of sales read as four weeks, and every shoe near its season's end was cut.
        A shoe out of season is a leftover only when a season of it has ended since first_day. What
        the shop opens with for a season to come was bought for it, and is not what is left of one.
        And a classic is dead by the days it did not sell while the owner watched: the days from a
        launch before first_day to first_day were never run, so nobody knows that nothing sold.
        """
        sizes: dict[tuple[str, str], list[Line]] = defaultdict(list)
        for line in lines:
            row = self._row[line.visible.variant_id]
            sizes[row.style_id, row.color].append(line)
        looks_back = self.policy.habits.look_back_days
        watched = (today - self.first_day).days + 1
        knows_a_pace = watched >= looks_back
        shoes = []
        for item, own in sizes.items():
            there = [line for line in own if line.visible.recorded > 0]
            if not there:
                continue
            units = sum(line.visible.recorded for line in there)
            most = self._most_units[item] = max(units, self._most_units.get(item, 0))
            now_bps = max(self._marked_down.get(x.visible.variant_id, 0) for x in there)
            ends, off = None, False
            begins = self._seasons_begin.get(item)
            if self._core_rule is not None and begins is not None:
                length = self._core_rule.season_days
                start, ends = season_of(begins, length, today)
                off = start > today
                if off and (start - today).days <= FAR_AHEAD:
                    continue  # it is nearly time for it again
                if not now_bps:
                    if off:
                        last_ended = in_year(begins, start.year - 1) + timedelta(days=length - 1)
                        if last_ended < self.first_day:
                            continue  # the shop opened with it, for the season that comes
                    elif not knows_a_pace:
                        continue
            shoes.append(
                Shoe(
                    names=tuple(line.visible.variant_id for line in there),
                    units=units,
                    sold_28d=sum(line.visible.sold_28d for line in own),
                    quiet_days=min(watched, *(line.visible.days_since_sale for line in own)),
                    ends=ends,
                    off_season=off,
                    now_bps=now_bps,
                    days=looks_back,
                    most=most,
                )
            )
        return cuts_tonight(rule, shoes, self._cut_since, today)

    def _send_back(self, today: date, visible: Visible, ordered: set[str]) -> tuple[str, ...]:
        """Ask the brands to take back what nobody buys. What they agree to leaves in the morning.

        The shoe is out of the range then, as if the owner had dropped it. Nobody sends back what
        is still coming, what is not on sale yet, or what they got in a closeout. Nor a shoe that
        came from a second seller too: no brand pays for a pair that it did not sell.
        """
        if self._accounts is None or not self.brand_swaps or self._trouble.closes is not None:
            return ()
        own: dict[tuple[str, str], list[Variant]] = defaultdict(list)
        for row in self._known(today):
            own[row.style_id, row.color].append(row)
        shoes = []
        for item, rows in own.items():
            there = [row for row in rows if visible.recorded_units(row.variant_id) > 0]
            if (
                not there
                or item in self._dropped
                or item in self._from_closeouts
                or item in self._from_others
                or any(
                    row.launch > today
                    or row.variant_id in ordered
                    or self._on_order(row.variant_id)
                    for row in rows
                )
            ):
                continue
            boxes = tuple(self._boxes.get(item, ()))
            sold = [visible.last_sale_day(row.variant_id) for row in rows]
            since = [day for day in sold if day is not None]
            since += [self.first_day, max(row.launch for row in rows)]
            since += [day for day, _ in boxes[-1:]]
            shoes.append(
                UnsoldShoe(
                    item="/".join(item),
                    supplier_id=rows[0].supplier_id,
                    sizes=tuple(
                        (
                            row.variant_id,
                            visible.recorded_units(row.variant_id),
                            self._as_drawn[row.variant_id].cost_cents,
                        )
                        for row in there
                    ),
                    quiet_days=(today - max(since)).days,
                    boxes=boxes,
                )
            )
        # A year of buying at the pace of this run: the brand has known the shop for longer.
        begin = today - timedelta(days=363)
        days = max(QUARTER_DAYS, min(364, (today - self.first_day).days + 1))
        bought = {
            name: sum(cents for day, cents in came if day >= begin) * 364 // days
            for name, came in self._bought_of.items()
        }
        asked = self._accounts.ask(today, shoes, bought_a_year=bought, standing=self._standing)
        self._asked_brands += asked
        back = tuple(one.variant_id for one in asked if one.agreed)
        for name in back:
            item = self._row[name].style_id, self._row[name].color
            self._empty_places += self.fills_gaps and item not in self._dropped
            self._dropped.setdefault(item, today)
        return back

    def _look_at_closeouts(
        self,
        today: date,
        visible: Visible,
        placed: Sequence[tuple[PlacedOrder, list[PlannedDelivery]]],
        free_cents: int,
    ) -> list[tuple[PlacedOrder, list[PlannedDelivery]]]:
        """Take what this owner wants of a shoe that a brand wants to be rid of.

        It is one of the brand's shoes in this shop whose season is over. The owner sees an offer
        once, decides that evening, and pays with what the usual orders left. What a size sells a
        week is what their own records say, as far as they go back and a year at most.
        """
        if self.deals is None:
            return []
        tonight = {order.variant_id for order, _ in placed}
        taken = []
        for name in sorted(self.suppliers):
            for offer in closeouts_open(self.seed, name, offer_habits(self.seed, name), today):
                if offer.offer_id in self._offers_seen:
                    continue
                self._offers_seen.add(offer.offer_id)
                sizes = self._could_be_a_closeout(name, today)
                style = closeout_style(self.seed, offer, sorted(sizes))
                if style is None:
                    continue
                rows = {row.variant_id: row for row in sizes[style]}
                left = closeout_sizes(self.seed, self.store_id, offer, tuple(rows))
                since = max(self.first_day, today - timedelta(days=364))
                weeks = ((today - since).days + 1) / 7
                costs = {v: self._on_the_list_of(rows[v], today).cost_cents for v in left}
                stops = self._trouble.closes is not None or any(
                    map(self._is_given_up, rows.values())
                )
                wanted = closeout_orders(
                    self.deals,
                    offer,
                    today,
                    {} if stops else {v: n for v, n in left.items() if v not in tonight},
                    {v: visible.units_sold(v, since, today) / weeks for v in left},
                    {v: visible.recorded_units(v) + self._on_its_way(v) for v in left},
                    costs,
                    max(0, free_cents),
                    standing=self._standing.get(name, "credit"),
                )
                for v, deal in wanted.items():
                    order = Order(f"{today}/{v}", v, today, deal.units, deal.terms)
                    taken.append(self._place(order, has_it=True))
                    self._from_closeouts.add((rows[v].style_id, rows[v].color))
                    free_cents -= deal.units * deal.terms.unit_cents
                    tonight.add(v)
                self._offers_tonight += [
                    Offered(
                        offer_id=offer.offer_id,
                        supplier_id=name,
                        variant_id=v,
                        units_left=units,
                        unit_cost_cents=with_percent_off(costs[v], offer.percent_off),
                        until=offer.until,
                        ordered=wanted[v].units if v in wanted else 0,
                    )
                    for v, units in left.items()
                ]
        return taken

    def _could_be_a_closeout(self, supplier_id: str, today: date) -> dict[str, list[Variant]]:
        """This brand's shoes in the shop whose season is over, each with its sizes, small first."""
        found: dict[str, list[Variant]] = defaultdict(list)
        for row in sorted(self._known(today), key=lambda row: row.size_index):
            item = row.style_id, row.color
            if (
                row.supplier_id != supplier_id
                or row.launch > today
                or item in self._dropped
                or item not in self._seasons_begin
            ):
                continue
            begins, length = self._seasons_begin[item], self._core_rule.season_days
            if season_of(begins, length, today)[0] > today:
                found[f"{row.style_id}/{row.color}"].append(row)
        return found

    def _order_ahead(
        self, today: date, lines: Sequence[Line]
    ) -> list[tuple[PlacedOrder, list[PlannedDelivery]]]:
        """Send in tonight's orders for a season that is months away (SEASON-ORDERS.md).

        The owner sizes them as they size a buy near the season, with what they know tonight. They
        wait for no fixed evening and for no money: the brand's date decides, and the bill comes
        with the box. With smallest_orders a brand wants its sum and its pairs here too, and an
        owner who is a little short takes more. What they do not dare to order, or is too small,
        goes the usual way near the season.
        """
        if self._ahead_rule is None:
            return []
        wanted = [found for line in lines if (found := self._line_ahead(line, today)) is not None]
        if not wanted:
            return []
        policy = replace(
            self.policy,
            order_days=None,
            cash_buffer_bps=0,
            # Tonight's usual plan says what is marked down.
            style_markdowns=None,
            markdown_steps=None,
        )
        asked = plan(
            self.seed,
            self.store_id,
            today,
            wanted,
            policy,
            cash_cents=ANY_SUM_CENTS,
            due_cents=0,
            reserved_cents=0,
            sales_from=lines,
        )
        days = min((today - self.first_day).days + 1, SPENDING_DAYS)
        sent = as_many_as_they_dare(
            self._ahead_rule,
            sorted(asked.orders, key=lambda order: (-order.units, order.order_id)),
            sum(units * order.terms.unit_cents for order, units, _ in self._ahead.values()),
            self._goods_a_week(today, days),
        )
        if self.smallest_orders is not None:
            # There is no list of what to fill it up with: it can only be more of the same. What is
            # too small is in no book, so the owner can still buy it for that season.
            sent, _ = large_enough(
                today,
                sent,
                {line.visible.variant_id: line.supplier_id for line in wanted},
                self.smallest_orders,
                new=self._new_to_the_brands(lines),
                sells=[],
                more=self._takes_more,
                free_cents=ANY_SUM_CENTS,
            )
        starts = {line.visible.variant_id: line.season.starts for line in wanted}
        if self._accounts is not None:
            sent = self._as_bookings(sent, starts)
        return [self._place_ahead(order, starts[order.variant_id]) for order in sent]

    def _as_bookings(self, sent: Sequence[Order], starts: Mapping[str, date]) -> list[Order]:
        """Tonight's orders ahead, with what this owner adds to earn a brand's next discount."""
        booked: dict[tuple[str, str], list[Order]] = defaultdict(list)
        for order in sent:
            name = self._row[order.variant_id].supplier_id
            booked[name, half_of(starts[order.variant_id])].append(order)
        return [
            order
            for (name, _), orders in booked.items()
            for order in self._accounts.fill_up(
                name,
                starts[orders[0].variant_id],
                orders,
                standing=self._standing.get(name, "credit"),
            )
        ]

    def _line_ahead(self, line: Line, today: date) -> Line | None:
        """Tonight's line for the next season of a shoe, if its order goes out ahead tonight."""
        name = line.visible.variant_id
        row = self._row[name]
        # What is made for a season is made by the brand, whoever else is asked tonight.
        line = replace(line, terms=self.terms[name], supplier_id=row.supplier_id)
        starts = self._next_season(row, today)
        if starts is None or self._is_given_up(row) or (name, starts) in self._bought_ahead:
            return None
        terms = ahead_terms(
            self._books[row.supplier_id],
            self._ahead_rule,
            line.terms,
            starts,
            today,
            early_days=self.policy.launch_buffer_days,
            first_evening=today == self.first_day,
        )
        if terms is None:
            return None
        visible = replace(line.visible, budget_cents=ANY_SUM_CENTS)
        if self._season_start(row, today) <= today:
            # What is there or on its way is sold in the season that is on.
            visible = replace(visible, recorded=0, on_order=0)
        rule = self._core_rule
        ahead = replace(
            line,
            visible=visible,
            terms=terms,
            season=SeasonBuy(
                starts, rule.season_days, rule.depth * self._reckons_with(row, starts)
            ),
            at_most=0,  # no refill is ordered months ahead
            dropped=False,  # who waits for the supplier's next lot does not wait with this
        )
        if self.owner_pay is not None:
            ahead = more_for_a_season(self.owner_pay, ahead, self._over)
        if self.rescues:
            closing = self._trouble.closes is not None
            ahead = what_to_buy(self._rescue_rule, self._trouble.on, ahead, closing=closing)
        return None if ahead.season is None else ahead

    def _next_season(self, row: Variant, today: date) -> date | None:
        """The first day of this item's first season that is still to come. None: it has none."""
        starts = self._season_start(row, today)
        if starts is None or starts > today:
            return starts
        begins, length = self._seasons_begin[row.style_id, row.color], self._core_rule.season_days
        return season_of(begins, length, starts + timedelta(days=length))[0]

    def _place_ahead(self, order: Order, starts: date) -> tuple[PlacedOrder, list[PlannedDelivery]]:
        """Accept one order for the season that begins on this day."""
        self._ahead[order.order_id] = order, order.units, starts
        self._bought_ahead.add((order.variant_id, starts))
        if self._accounts is not None:
            name, cents = self._row[order.variant_id].supplier_id, _cents([order])
            self._accounts.book(order.order_id, name, starts, cents)
        return self._place(order)

    def _note_what_is_far(self, today: date) -> None:
        """Work out how much of the orders for a season this owner does not count tonight."""
        self._far_units, self._far_cents = Counter(), 0
        for order, units, _ in self._ahead.values():
            cents = not_counted_yet(self._ahead_rule, [(order, units)], today)
            self._far_cents += cents
            self._far_units[order.variant_id] += cents // order.terms.unit_cents

    def _see_what_was_opened(self, today: date, visible: Visible) -> None:
        """Forget the boxes that were typed in today, and those that left as they were."""
        if not self._unopened:
            return
        typed = {row.delivery_id for row in visible.receipts_on(today)}
        cleared = {gone.variant_id for gone in visible.cleared_on(today)}
        self._unopened = {
            box: (variant_id, units)
            for box, (variant_id, units) in self._unopened.items()
            if box not in typed and variant_id not in cleared
        }

    def _on_order(self, variant_id: str) -> int:
        """The units that are bought and on no record: on order, or in a box nobody has opened."""
        there = sum(units for name, units in self._unopened.values() if name == variant_id)
        return self.book.on_order(variant_id) + there

    def _on_its_way(self, variant_id: str) -> int:
        """The units on order, but for those of a season that is far away."""
        return self._on_order(variant_id) - self._far_units[variant_id]

    def _what_they_still_buy(self, lines: Sequence[Line]) -> list[Line]:
        """Tonight's lines for an owner whose efforts are on: some of it they do not buy now."""
        on, closing = self._trouble.on, self._trouble.closes is not None
        still = []
        for line in lines:
            now = what_to_buy(self._rescue_rule, on, line, closing=closing)
            if now.season is None:
                # Whatever is ordered of it tonight is no buy for the season that is due.
                self._season_due.pop(line.visible.variant_id, None)
            still.append(now)
        return still

    def _sell_off(
        self, today: date, lines: Sequence[Line], marked: Mapping[str, int]
    ) -> dict[str, int]:
        """What an owner who clears old stock marks down further than it is marked already."""
        on_sale = [line for line in lines if self._row[line.visible.variant_id].launch <= today]
        return cleared(
            self._rescue_rule,
            [
                Tagged(
                    line.visible,
                    marked.get(line.visible.variant_id, 0),
                    line.tag_days,
                    line.came_in,
                )
                for line in on_sale
            ],
        )

    def _read_the_answers(self, today: date, visible: Visible) -> None:
        """Note what suppliers said today about orders they could not fill.

        It is read from the store's own records and not from _answers, so nothing the owner does can
        go by more than what the records show.
        """
        if self.stock_of is None:
            return
        for row in visible.answers_on(today):
            if row.more_from_day is None:
                item = self._row[row.variant_id]
                self._not_made.add((item.style_id, item.color))
            else:
                # The answer to an older order can come after that to a newer one.
                known = self._more_from.get(row.variant_id, row.more_from_day)
                self._more_from[row.variant_id] = max(known, row.more_from_day)

    def _is_given_up(self, row: Variant) -> bool:
        """Whether the owner orders no more of this shoe: it is dropped, or not to be had again."""
        item = row.style_id, row.color
        stopped = self._standing.get(row.supplier_id) == "stopped"
        return item in self._dropped or item in self._not_made or stopped

    def _mark_down(self, marked: dict[str, int], today: date) -> None:
        """From tomorrow morning on these are the markdowns, and nothing else is marked down."""
        was, self._marked_down = self._marked_down, marked
        if self.policy.markdown_steps is not None:
            changed = [v for v in was | marked if was.get(v, 0) != marked.get(v, 0)]
            self._tag_changed |= dict.fromkeys(changed, today)

    def _typed_in(self, today: date, visible: Visible) -> frozenset[str]:
        """The variants of which somebody typed in new units today. Only some owners ask.

        What really came can be something else, and the owner does not know that. There is a review
        every evening, so today is all the time since the last one.
        """
        if self.policy.markdown_steps is None:
            return frozenset()
        return frozenset(r.variant_id for r in visible.receipts_on(today) if r.received_units > 0)

    def _note_what_sells_fast(self, today: date, visible: Visible) -> None:
        """Keep what sells fast, and what did until it sold out, for as long as it is sold out."""
        there = self._had_stock[-1][1]
        sizes: dict[tuple[str, str], set[str]] = defaultdict(set)
        begins = max(today - timedelta(days=self._proof.proof_days - 1), self.first_day)
        for row in self._known(today):
            if any(row.variant_id in had for day, had in self._had_stock if day >= begins):
                sizes[row.style_id, row.color].add(row.variant_id)
        # While it is fast, a size that sold out stays one of its sizes.
        fast = {
            item: self._fast.get(item, frozenset()) | sizes[item]
            for item in self._what_sells_fast(today, visible)
        }
        gone = {
            item: names
            for item, names in self._fast.items()
            if item not in fast and names and len(names - there) >= SOLD_OUT * len(names)
        }
        self._fast = gone | fast

    def _what_sells_fast(self, today: date, visible: Visible) -> frozenset[tuple[str, str]]:
        """The items that have shown this owner that they sell fast."""
        rule = self._proof
        if rule is None:
            return frozenset()
        begins = today - timedelta(days=rule.proof_days - 1)
        halfway = today - timedelta(days=rule.later_days - 1)
        if begins < self.first_day:
            return frozenset()  # nobody has seen that many days yet
        launch: dict[tuple[str, str], date] = {}
        earlier: Counter[tuple[str, str]] = Counter()
        later: Counter[tuple[str, str]] = Counter()
        sizes: Counter[tuple[str, str]] = Counter()
        stocked: Counter[tuple[str, str]] = Counter()  # evenings on which a size was there
        for row in self._known(today):
            item = row.style_id, row.color
            launch[item] = max(row.launch, launch.get(item, row.launch))
            earlier[item] += visible.units_sold(row.variant_id, begins, halfway - timedelta(days=1))
            later[item] += visible.units_sold(row.variant_id, halfway, today)
            had = [day for day, names in self._had_stock if row.variant_id in names]
            if had and had[0] < halfway:
                # A size that was not there in the first half did not sell out in the second.
                sizes[item] += 1
                stocked[item] += sum(day >= halfway for day in had)
        return fast_items(
            rule,
            [
                ItemSales(
                    *item,
                    earlier[item],
                    later[item],
                    1 - stocked[item] / (sizes[item] * rule.later_days) if sizes[item] else 0.0,
                )
                for item, day in launch.items()
                if day <= begins and item not in self._dropped
            ],
        )

    def _think_of_the_hits(self, today: date, visible: Visible) -> None:
        """Decide of which seasonal items this owner wants more in the season that is on.

        They are asked about what sells fast, and about what is gone in every size. The owner has
        the store's own records and nothing else: what was sold since the season began, what is
        there, and what is on its way for it. What was on the shelf on the run's first day counts
        as bought for the days of the season that were left. An item is asked about until it is
        yes. That holds for the rest of the season: after the first refill the pace says nothing
        any more, since more was there. INTERIM: once a box would come too late to be ordered at
        all, nobody is asked.
        """
        rule = self._core_rule
        if not self.hits_again or rule is None:
            return
        rows: dict[tuple[str, str], list[Variant]] = defaultdict(list)
        for row in self._known(today):
            item = row.style_id, row.color
            if row.launch <= today and item in self._seasons_begin and item not in self._dropped:
                rows[item].append(row)
        gone = set()
        for item, sizes in sorted(rows.items()):
            start, end = season_of(self._seasons_begin[item], rule.season_days, today)
            if start > today:
                continue
            names = [row.variant_id for row in sizes]
            begins = max(start, self.first_day, *(row.launch for row in sizes))
            sold = sum(visible.units_sold(name, begins, today) for name in names)
            there = sum(max(0, visible.recorded_units(name)) for name in names)
            coming = sum(self._on_its_way_for(name, start) for name in names)
            if gone_early(sold=sold, left=there + coming):
                gone.add(item)
            elif item not in self._fast:
                continue
            days_left = self._days_a_box_would_have(sizes, end, today)
            if self._wants_more.get(item) == start or days_left < LEAST_DAYS:
                continue
            last = today
            if sold and not there:
                last = max(day for name in names if (day := visible.last_sale_day(name)))
            times = pace(
                sold=sold,
                meant=sold + there + coming,
                days=(last - begins).days + 1,
                season_days=(end - begins).days + 1,
                depth=rule.depth,
            )
            if asks_again(
                self.seed,
                self.store_id,
                item,
                start,
                rule.refilled_share,
                times,
                days_left=days_left,
            ):
                self._wants_more[item] = start
                self._yes_tonight.append(WantsMore(*item, times, sold, start))
        self._gone_early = frozenset(gone)

    def _on_its_way_for(self, variant_id: str, starts: date) -> int:
        """The units on order, but for those that were ordered ahead for another season."""
        others = sum(
            units
            for order, units, season in self._ahead.values()
            if order.variant_id == variant_id and season != starts
        )
        return self._on_order(variant_id) - others

    def _days_a_box_would_have(self, sizes: Sequence[Variant], end: date, today: date) -> int:
        """The days of the season that are left once a box that is ordered tonight is there."""
        comes = today + timedelta(days=min(self.terms[r.variant_id].lead_days for r in sizes))
        return (end - comes).days + 1

    def _end_the_seasons(self, today: date, visible: Visible) -> None:
        """Drop the seasonal shoes that did not sell well, some weeks after their season.

        Only of a season that ended while the owner watched. What is bought for the next one, or
        still coming, stays.
        """
        if self._ends_rule is None or self._core_rule is None:
            return
        length = self._core_rule.season_days
        over: dict[tuple[str, str], tuple[date, date]] = {}
        for item in self._on_sale(today):
            begins = self._seasons_begin.get(item)
            if begins is None:
                continue
            coming = season_of(begins, length, today)[0]
            if coming <= today:
                continue  # it is on
            began = in_year(begins, coming.year - 1)
            ended = began + timedelta(days=length - 1)
            if (
                ended >= self.first_day
                and (today - ended).days >= self._ends_rule.after_days
                and self._season_looked.get(item) != ended
            ):
                over[item] = began, ended
        sold: Counter[tuple[str, str]] = Counter()
        left: Counter[tuple[str, str]] = Counter()
        bought: set[tuple[str, str]] = set()
        for row in self._known(today):
            item = row.style_id, row.color
            if item not in over:
                continue
            since = max(self.first_day, over[item][0], row.launch)
            if since <= today:
                sold[item] += visible.units_sold(row.variant_id, since, today)
            left[item] += max(0, visible.recorded_units(row.variant_id))
            ahead = (row.variant_id, self._next_season(row, today)) in self._bought_ahead
            if ahead or self._on_order(row.variant_id):
                bought.add(item)
        for item, (_, ended) in over.items():
            self._season_looked[item] = ended
            if item not in bought and not self._ends_rule.stays(sold[item], left[item]):
                self._dropped[item] = today
                self._empty_places += 1

    def _look_at_the_range(self, today: date, visible: Visible) -> None:
        """Drop some of what sells least, on an evening when this owner looks at the range."""
        if self._drop_rule is None:
            return
        launch = self._on_sale(today)
        arrived = None
        if self.renews_its_range:
            # What launches before that is the opening range and no collection.
            started = (today - self.first_day).days > self.launch_days
            arrived = sum(day == today for day in launch.values()) if started else 0
        if not is_review(self._drop_rule, today, arrived=arrived):
            return
        items = self._range_items(today, visible, launch)
        rule, room = self._drop_rule, 0
        if arrived:
            # Who makes no room for what comes in has none to count either.
            room = min(self._empty_places, round(rule.per_arrival * arrived))
            self._empty_places -= room
        gone = drops(*(self.seed, self.store_id, today, rule, items), arrived=arrived, room=room)
        self._dropped |= dict.fromkeys(gone, today)

    def _too_slow(self, today: date, visible: Visible) -> frozenset[tuple[str, str]]:
        """The all-year shoes of which the owner puts nothing back tonight (slow_shoes.py).

        By the store's own records, and only once a shoe has been on sale for as long as they look
        back. INTERIM: a simple rule in the owner's place has no such habit, and while a shoe is
        slow an adviser says nothing about it either.
        """
        rule = self.slow_shoes
        if rule is None or rule.most_weeks is None or self.buying_rule != "owner":
            return frozenset()
        since = today - timedelta(days=LOOKS_BACK_DAYS - 1)
        if since < self.first_day:
            return frozenset()
        sold: Counter[tuple[str, str]] = Counter()
        there: Counter[tuple[str, str]] = Counter()
        for row in self._known(today):
            item = row.style_id, row.color
            if item in self._seasons_begin or row.launch > since:
                continue
            sold[item] += visible.units_sold(row.variant_id, since, today)
            there[item] += max(0, visible.recorded_units(row.variant_id))
            there[item] += self._on_order(row.variant_id)
        return frozenset(
            item
            for item, units in there.items()
            if is_slow(rule, sold=sold[item], there_or_coming=units)
        )

    def _make_the_range_smaller(self, today: date, visible: Visible) -> None:
        """Drop a part of the range at once, on the evening an owner in trouble decides to."""
        if ("narrow", today) not in self._trouble.begun:
            return
        items = self._range_items(today, visible, self._on_sale(today))
        self._dropped |= dict.fromkeys(narrowed(self._rescue_rule, items), today)

    def _on_sale(self, today: date) -> dict[tuple[str, str], date]:
        """Every item on sale that is not dropped, with the day it went on sale."""
        launch: dict[tuple[str, str], date] = {}
        for row in self._known(today):
            item = row.style_id, row.color
            if row.launch <= today and item not in self._dropped:
                launch[item] = min(row.launch, launch.get(item, today))
        return launch

    def _range_items(
        self, today: date, visible: Visible, on_sale: Mapping[tuple[str, str], date]
    ) -> list[RangeItem]:
        """What the store's records say tonight of each item on sale, to judge the range by."""
        launch = dict(on_sale)
        looks_from = max(self.first_day, today - timedelta(days=LOOKS_BACK_DAYS - 1))
        seasons: dict[tuple[str, str], tuple[int, int]] = {}
        bought: set[tuple[str, str]] = set()
        ahead: set[tuple[str, str]] = set()
        for row in self._known(today):
            if (row.variant_id, self._next_season(row, today)) in self._bought_ahead:
                # Nobody drops what they have bought for its next season, also while one is on.
                ahead.add((row.style_id, row.color))
            # A seasonal item is judged in its season and by it. Out of it the owner goes by the
            # last one they saw, unless they have bought for the next.
            item, start = (row.style_id, row.color), self._season_start(row, today)
            if start is None or (item not in launch and item not in seasons):
                continue
            if start <= today:
                launch[item] = max(launch[item], start)
                continue
            launch.pop(item, None)
            seasons[item] = self._season_seen.get(item, (0, 0))
            placed_for, orders = self._season_orders.get(row.variant_id, (None, frozenset()))
            if self._season_bought.get(row.variant_id) == start or (placed_for == start and orders):
                bought.add(item)
        sold: Counter[tuple[str, str]] = Counter()
        for row in self._known(today):
            item = row.style_id, row.color
            since = max(looks_from, launch.get(item, looks_from))
            sold[item] += visible.units_sold(row.variant_id, since, today)
        items = [
            RangeItem(*item, (today - max(day, looks_from)).days + 1, sold[item])
            for item, day in launch.items()
            if item not in ahead
        ]
        for item, (days, units) in seasons.items():
            if days and item not in bought | ahead:
                part = min(days, LOOKS_BACK_DAYS)
                items.append(RangeItem(*item, part, round(units * part / days)))
        return items

    def _leftovers(self, today: date, visible: Visible) -> tuple[str, ...]:
        """The variants of which everything leaves the store before it opens tomorrow.

        Some time after an item was dropped that is every size of it, also one the record says
        there is none of. What the record shows after that came later, in a box or with a buyer
        who brought it back, and goes the next morning too.
        """
        if self.level_shelves is None:
            return ()
        ready = {
            item
            for item, dropped in self._dropped.items()
            if is_cleared(self.level_shelves, dropped, today)
        }
        named = tuple(
            row.variant_id
            for row in self._known(today)
            if (item := (row.style_id, row.color)) in ready
            and row.launch <= today
            and (item not in self._cleared or visible.recorded_units(row.variant_id) > 0)
        )
        self._cleared |= ready
        return named

    def _take_advice(self, today: date, visible: Visible, lines: Sequence[Line], own: Plan) -> Plan:
        """The owner's own plan, with what they make of the adviser's list."""
        if self._listener is None:
            self._listener = Listener(self.seed, self.store_id, always=self.always_follows)
        listener = self._listener
        listener.looks_back()
        since, notes = self._look_back_from(today), self._what_the_adviser_reads()
        heard = None
        if notes is not None:
            heard = {name: sum(day >= since for day in days) for name, days in notes.items()}
        last_went = self._days_the_last_one_went(visible)
        lines = [self._as_the_till_has_it(line, last_went) for line in lines]
        days_left = {}
        for line in lines:
            row = self._row[line.visible.variant_id]
            starts = self._season_start(row, today)
            if starts is not None and self._core_rule is not None:
                ends = starts + timedelta(days=self._core_rule.season_days)
                days_left[row.variant_id] = (ends - today).days
        orders = {order.variant_id: order for order in own.orders}
        found = suggest(
            lines,
            owner_orders={name: order.units for name, order in orders.items()},
            heard=heard,
            hears_all=self.adviser == DIAGNOSIS,
            on_offer={
                line.visible.variant_id: self._days_on_offer(line.visible.variant_id, today)
                for line in lines
            },
            not_now={
                line.visible.variant_id
                for line in lines
                if not listener.wants_to_hear(line.visible.variant_id, today)
                or self.terms[line.visible.variant_id] != line.terms
            },
            days_left=days_left,
            prices={name: row.price_cents for name, row in self._row.items()},
        )
        terms = {line.visible.variant_id: line.terms for line in lines}
        free, given = own.remaining_cents, []
        for one in found:
            name, before = one.variant_id, orders.get(one.variant_id)
            mine = 0 if before is None else before.units
            said = listener.answers(one, today, mine)
            pack = terms[name].pack
            units = -(-said.ordered // pack) * pack
            if units:
                units = max(units, -(-terms[name].minimum // pack) * pack)
            costs = (units - mine) * terms[name].unit_cents
            if costs > free:
                units, costs = mine, 0  # there is no money for it
            free -= costs
            if units != mine:
                orders.pop(name, None)
                if units:
                    orders[name] = Order(f"{today}/{name}", name, today, units, terms[name])
                self._changed_tonight[name] = mine, units
            given.append(replace(said, ordered=units))
        self._advice_tonight = tuple(given)
        changed = self._changed_tonight
        return replace(
            own,
            orders=tuple(orders.values()),
            remaining_cents=free,
            # What they now order, or leave out, otherwise than they planned is not waiting for
            # money any more, whatever their own plan was short of.
            deferred=tuple(name for name in own.deferred if name not in changed),
            trimmed=tuple(name for name in own.trimmed if name not in changed),
        )

    def _see_what_became_of_advice(self, today: date, visible: Visible) -> None:
        """Look up tonight what the records say of the sizes in which the owner followed advice.

        On an evening without time too: the shop's system keeps it, and they read it later.
        """
        if self._listener is None or not (watched := self._listener.memory.watched()):
            return
        came: dict[str, list[tuple[str, int, int]]] = defaultdict(list)
        for row in visible.receipts_on(today):
            came[row.variant_id].append((row.order_id, row.received_units, row.cancelled_units))
        heard = Counter(visible.heard_on(today))
        self._listener.memory.evening(
            today,
            {
                name: Tonight(
                    recorded=visible.recorded_units(name),
                    sold=visible.units_sold(name, since + timedelta(1), today),
                    came=tuple(came[name]),
                    heard=heard[name],
                    given_up=self._is_given_up(self._row[name]),
                )
                for name, since in watched.items()
            },
        )

    def _remember_the_advice(
        self, today: date, visible: Visible, placed: Sequence[PlacedOrder]
    ) -> None:
        """Keep in mind which of tonight's orders are what they are because of the adviser.

        It goes by what was really ordered. A brand can refuse an order that is too small, and
        then there is nothing to look back on.
        """
        if self._listener is None:
            return
        memory = self._listener.memory
        units, order_of = Counter(), {}
        for order in placed:
            units[order.variant_id] += order.units
            order_of[order.variant_id] = order.order_id
            memory.also_ordered(order.variant_id, order.order_id, today)
        for name, (mine, theirs) in self._changed_tonight.items():
            recorded, ordered = visible.recorded_units(name), units[name]
            if (more := min(ordered, theirs) - mine) > 0:
                memory.ordered(
                    name, order_of[name], today, own=mine, advised=more, recorded=recorded
                )
            elif theirs < mine and ordered < mine:
                due = today + timedelta(days=self.terms[name].lead_days)
                memory.left_out(name, today, units=mine - ordered, due=due, recorded=recorded)

    def _days_on_offer(self, variant_id: str, today: date) -> int:
        """On how many of the days the owner looks back on this size was for sale, there or not.

        Not before the run, when nobody kept these records, not before its launch and not before
        its season. An empty shelf on such a day turned nobody away.
        """
        row = self._row[variant_id]
        begins = [self._look_back_from(today), self.first_day, row.launch]
        season = self._season_start(row, today)
        if season is not None and season <= today:
            begins.append(season)
        return max(0, (today - max(begins)).days + 1)

    def _what_the_adviser_reads(self) -> Mapping[str, Sequence[date]] | None:
        """The days on which a size was asked for in vain, as far as this adviser knows of it.

        None: it reads no notes, which is not the same as notes with nothing in them.
        """
        if self.adviser == DIAGNOSIS:
            return self._missed
        if self.adviser == "notes" and self.keeps_notebook:
            return self._heard
        return None

    def tell_the_adviser(self, day: date, variant_id: str) -> None:
        self._missed[variant_id].append(day)

    def _as_the_till_has_it(self, line: Line, last_went: Mapping[str, int]) -> Line:
        """The same without what the owner takes for sales because they heard of it.

        That is in the owner's head. No adviser sees it, whatever else it knows: one that reads the
        notes would count the same person twice, and one that knows sales only would know more.

        The owner counts the evenings on which a size was there. An adviser goes by the pace, so
        for it the days on which the last one went (last_went) are days with the size in stock.
        """
        seen, name = line.visible, line.visible.variant_id
        evenings = seen.in_stock_days_28d
        return replace(
            line,
            visible=replace(
                seen,
                sold_28d=seen.sold_28d - self._heard_as_sales.get(name, 0),
                in_stock_days_28d=None if evenings is None else evenings + last_went.get(name, 0),
            ),
        )

    def _days_the_last_one_went(self, visible: Visible) -> Counter[str]:
        """Of the days looked back on, how many a size sold on and was gone by the evening of.

        There was something to sell on such a day. Without it the last pair of a size would be a
        sale on no day at all, and every size that runs out would look faster than it is.
        """
        return Counter(
            name
            for day, in_stock in self._in_stock
            for name in {sale.variant_id for sale in visible.sales_on(day)} - in_stock
        )

    def _with_what_was_heard(self, seen: Snapshot, today: date) -> Snapshot:
        """The same, with what the owner heard of this size taken for sales, as far as they do.

        Not simply on top: what was asked for came on days the size was not there, and the pace
        is worked out over the days it was (hears.as_sales).
        """
        self._heard_as_sales.pop(seen.variant_id, None)
        if self.hears_as == 0:
            return seen
        since = self._look_back_from(today)
        heard = self.hears_as * sum(day >= since for day in self._heard.get(seen.variant_id, ()))
        days = seen.exposure_days
        more = as_sales(seen.sold_28d, heard, days, max(days, seen.look_back_days))
        if not more:
            return seen
        self._heard_as_sales[seen.variant_id] = more
        return replace(seen, sold_28d=seen.sold_28d + more)

    def _decide(self, today: date, lines: list[Line], everything: list[Line] | None = None) -> Plan:
        """What to order, count and mark down tonight, of these lines.

        everything: the lines of all the shop has, for what it sells of each size. None: these.

        Under a simple rule the world's policy still decides what to count, what to mark down
        and the first buy of every launch. Only the refills are the rule's. They are paid first,
        as the world's policy does with what sells, and the first buys get what is left.
        """
        reserved_cents = self.book.reserved_cents - self._far_cents
        of_all = {} if everything is None else {"whole_store": everything}
        everything = lines if everything is None else everything
        whole = self._ask_the_world(today, lines, reserved_cents, **of_all)
        if self.buying_rule == "owner":
            return whole
        waiting = [
            line for line in lines if line.announced_launch is not None and not line.launch_ordered
        ]
        waiting_ids = {line.visible.variant_id for line in waiting}
        refilled = refills(
            self.buying_rule,
            [line for line in lines if line.visible.variant_id not in waiting_ids],
            day=today,
            first_day=self.first_day,
            # The money that is free by the world's own sum: after what is owed and promised, and
            # after what this owner always keeps back.
            free_cents=whole.available_cents,
        )
        left = whole.available_cents - refilled.cost_cents
        launches = self._ask_the_world(
            today, waiting, reserved_cents, free_cents=left, whole_store=everything
        )
        return replace(
            whole,
            remaining_cents=launches.remaining_cents,
            orders=refilled.orders + launches.orders,
            deferred=refilled.deferred + launches.deferred,
            # These were about the owner's refills, and nobody asked for them.
            capped_refills=(),
            trimmed=launches.trimmed,
        )

    def _as_large_as_the_brands_want(
        self,
        today: date,
        lines: Sequence[Line],
        decided: Plan,
        fast: frozenset[tuple[str, str]],
        everything: Sequence[Line],
    ) -> tuple[Plan, tuple[tuple[str, TooSmall], ...]]:
        """Tonight's orders, once those that are too small for the brand are filled up or wait.

        The owner knows what each brand wants. They fill an order up with what they still buy, sell
        at the full price and see selling, by the store's records and its open orders. What waits is
        in no book, so on another evening the policy wants it again.

        What they still buy is what they would refill: not a seasonal shoe that they bought once for
        its season. A careful owner who needs none of a size tonight does still buy the shoe.

        To a brand a style is new until a size of it was ordered. That goes by the owner's books: an
        order counts while some of it can still come, and for good once some came. When the brand
        cancelled all of it, the style is new again.

        The second answer is what waits only because it is too small. The money comes first: what it
        did not cover is off the plan before any brand is asked, and a refill that it cut short is
        put off for want of money, also when the brand does not send the rest.
        """
        if self.smallest_orders is None:
            return decided, ()
        lines = [line for line in lines if line.visible.variant_id not in self._elsewhere]
        brand_of = {line.visible.variant_id: line.supplier_id for line in lines}
        ask = partial(
            large_enough,
            today,
            brand_of=brand_of,
            new=self._new_to_the_brands(everything),
            sells=[
                Sells(
                    line.visible.variant_id,
                    7 * line.visible.sold_28d / line.visible.exposure_days,
                    line.visible.recorded + line.visible.on_order,
                    line.terms,
                )
                for line in lines
                # What is not on sale yet has sold nothing, and the world leaves that out.
                if not (line.dropped or line.marked_bps or line.out_of_season)
                and self._is_bought_again(self._row[line.visible.variant_id], today, fast)
            ],
            more=self._takes_more,
        )
        orders, waits = ask(
            decided.orders, rules=self.smallest_orders, free_cents=decided.remaining_cents
        )
        # The rule does not say what was too small. So each brand that did not get all is asked
        # once more, as if it wanted no sum, with the money that was free when its turn came. What
        # waits then too has too few pairs of a new style.
        free_cents, too_few = decided.remaining_cents, set()
        for brand in dict.fromkeys(brand_of[order.variant_id] for order in decided.orders):
            wanted = [order for order in decided.orders if brand_of[order.variant_id] == brand]
            left = [order for order in wanted if order.variant_id in waits]
            if left:
                no_sum = replace(self.smallest_orders[brand], cents=0)
                too_few |= set(ask(wanted, rules={brand: no_sum}, free_cents=free_cents)[1])
            sent = [order for order in orders if brand_of[order.variant_id] == brand]
            free_cents -= _cents(sent) - (_cents(wanted) - _cents(left))
        return (
            replace(
                decided,
                orders=orders,
                remaining_cents=decided.remaining_cents + _cents(decided.orders) - _cents(orders),
            ),
            tuple(
                (name, "pairs" if name in too_few else "sum")
                for name in waits
                if name not in decided.trimmed
            ),
        )

    def _new_to_the_brands(self, lines: Sequence[Line]) -> frozenset[str]:
        """The variants of the styles of which no size was ordered yet."""
        first_buys = {
            line.visible.variant_id
            for line in lines
            if line.announced_launch is not None and not line.launch_ordered
        }
        names = {line.visible.variant_id for line in lines}
        ordered = {self._row[name].style_id for name in names - first_buys}
        return frozenset(v for v in first_buys if self._row[v].style_id not in ordered)

    def _ask_the_world(
        self,
        today: date,
        lines: list[Line],
        reserved_cents: int,
        free_cents: int | None = None,
        whole_store: list[Line] | None = None,
    ) -> Plan:
        """The world's plan for these lines. With free_cents, it has exactly that much to spend.

        The world keeps a share of the free money back. Asked a second time in one evening, it
        would keep that share back again, of less, and the two answers together could spend more
        than the owner may. So the second time it is told the sum, and to keep nothing back.

        With first_buys_by_sales a first buy follows what the store sells, and lines that are only
        the launches do not show that. whole_store is where to read it then: all of tonight's
        lines. Without it those first buys would be the usual packs, and nothing would say so.
        """
        cash_cents, due_cents = self.book.cash_cents + self._credit, self.book.due_through(date.max)
        if self.fixed_costs is not None:
            # What this owner keeps for the next rent and the next payday is not for stock.
            due_cents += self._costs_now(today).set_aside_cents
        policy = self.policy
        if free_cents is not None:
            policy = replace(policy, cash_buffer_bps=0)
            reserved_cents = max(reserved_cents, cash_cents - due_cents - free_cents)
        sales = {}
        if self.first_buys_by_sales and whole_store is not None:
            sales["sales_from"] = whole_store
        if self._time is not None:
            sales["looks_tonight"] = True
            if whole_store is not None:
                sales["sales_from"] = whole_store
        decided = plan(
            self.seed,
            self.store_id,
            today,
            lines,
            policy,
            cash_cents=cash_cents,
            due_cents=due_cents,
            reserved_cents=reserved_cents,
            **sales,
        )
        self._season_wants |= dict(decided.season_wants)
        for variant_id, units in decided.season_wants:
            if units == 0 and variant_id in self._season_due:
                # Enough is there or on its way, and that was no order for this season.
                self._season_bought[variant_id] = self._season_due[variant_id]
        return decided

    def _note_what_is_in_stock(self, today: date, visible: Visible) -> None:
        """Remember which variants have something on the record tonight.

        This is asked every evening, also on a closed day. A variant that has not launched is
        left out, even when its first buy is in the store already: nobody could buy it today.
        """
        in_stock = (
            row.variant_id
            for row in self._known(today)
            if row.launch <= today and visible.recorded_units(row.variant_id) > 0
        )
        if self.year_memory is not None and len(self._in_stock) == self._in_stock.maxlen:
            self._remember(*self._in_stock[0], visible)
        self._in_stock.append((today, frozenset(in_stock)))
        if self._proof is not None:
            self._had_stock.append(self._in_stock[-1])
            self._note_what_sells_fast(today, visible)
        self._think_of_the_hits(today, visible)
        if self._core_rule is not None:
            self._look_back_on_seasons(today, visible, self._in_stock[-1][1])

    def _remember(self, day: date, there: frozenset[str], visible: Visible) -> None:
        """Keep an evening that this owner no longer looks back on, for a year less those days."""
        sold: Counter[str] = Counter()
        for sale in visible.sales_on(day):
            sold[sale.variant_id] += sale.units
        self._year.append((day, there, sold))
        self._year_there.update(there)
        self._year_sold.update(sold)
        if len(self._year) > YEAR_DAYS - self.policy.habits.look_back_days:
            _, there, sold = self._year.popleft()
            self._year_there.subtract(there)
            self._year_sold.subtract(sold)

    def _before(self, row: Variant) -> Before | None:
        """What the store's records say of this size before the days that the owner looks back on.

        For an all-year shoe only. INTERIM: the records begin on the run's first day, so an older
        shop has no last year before it has lived one. And what sold at a lower price counts as it
        does in the last weeks: in full.
        """
        if self.year_memory is None or self.buying_rule != "owner" or not self._year:
            return None
        if (row.style_id, row.color) in self._seasons_begin:
            return None
        name, last = row.variant_id, self._year[-1][0]
        days = (last - max(self._year[0][0], row.launch)).days + 1
        if days < 1:
            return None
        sold, evenings = self._year_sold[name], self._year_there[name]
        return what_it_sold_before(self.year_memory, sold=sold, evenings=evenings, days=days)

    def _look_back_on_seasons(self, today: date, visible: Visible, there: frozenset[str]) -> None:
        """Count what each item sells in its season, and remember it when the season is over."""
        sold_before, evenings_before = self._in_season
        sold, evenings = sold_before, evenings_before
        sizes: Counter[tuple[str, str]] = Counter()
        over = set()
        late: dict[str, tuple[int, float]] = {}
        for row in self._known(today):
            if row.launch > today:
                continue
            item, start = (row.style_id, row.color), self._season_start(row, today)
            sizes[item] += 1
            if start is not None and start > today:
                over.add(item)
                late.setdefault(row.style_id, (0, 0.0))
                went, begins = self._last_season.get(item), self._seasons_begin[item]
                if (
                    went is not None
                    and not self._marked_down.get(row.variant_id)
                    and not any(
                        o.start <= today < o.stop and o.matches(row) for o in self._campaigns
                    )
                    and is_out_of_season(begins, self._core_rule.season_days, today)
                ):
                    units = visible.units_sold(row.variant_id, today, today)
                    seen = row.variant_id in there or units > 0
                    so_much, as_if = late[row.style_id]
                    late[row.style_id] = so_much + units, as_if + seen * went
                continue
            units = visible.units_sold(row.variant_id, today, today)
            # The last unit went today, so there was something to sell.
            seen = int(row.variant_id in there or units > 0)
            sold, evenings = sold + units, evenings + seen
            if start is not None:
                so_far = self._season_so_far.setdefault(
                    item, [0, 0, sold_before, evenings_before, today.toordinal()]
                )
                so_far[0] += units
                so_far[1] += seen
        self._in_season = sold, evenings
        for item in sorted(over & set(self._season_so_far)):
            units, seen, sold_then, evenings_then, began = self._season_so_far.pop(item)
            self._season_seen[item] = today.toordinal() - began, units
            # What the other items sold in the same months.
            others = evenings_before - evenings_then - seen
            if seen < LEAST_DAYS or others <= 0:
                continue
            before = self._last_season.get(item)
            if before is None:
                before = self._believed_times(item)
            self._last_season[item] = how_a_season_went(
                sold=units,
                evenings=seen,
                sizes=sizes[item],
                usual=(sold_before - sold_then - units) / others,
                before=min(MOST_TIMES_USUAL, before),
            )
        self._notice_what_sells_all_year(late)

    def _notice_what_sells_all_year(self, late: Mapping[str, tuple[int, float]]) -> None:
        """Call a style core from tonight on when it goes on selling well out of its season."""
        self._still_sells = {s: seen for s, seen in self._still_sells.items() if s in late}
        for style, (units, as_if) in sorted(late.items()):
            sold, evenings = self._in_season
            before = self._still_sells.get(style, (0, 0.0, sold, evenings))
            units, as_if = before[0] + units, before[1] + as_if
            self._still_sells[style] = units, as_if, *before[2:]
            if evenings == before[3]:
                continue
            pace = (sold - before[2]) / (evenings - before[3])
            verdict = sells_all_year(units, as_if * pace)
            if verdict is not None:
                del self._still_sells[style]  # and from here they look anew
            if verdict:
                self._core |= {style}
                self._seasons_begin = {
                    item: day for item, day in self._seasons_begin.items() if item[0] != style
                }

    def _in_stock_days(self, variant_id: str, today: date, visible: Visible) -> int | None:
        """On how many evenings of the look back the record said there was something to sell.

        The look back is 28 days without owner_habits, and that is what the numbers here are for.
        In the first 27 days of a run the owner has seen fewer than 28 evenings, and the count
        is over those it has seen. The sales it is set against are from the same evenings,
        because a run has no sales before its first day. (Until Dec 27 this was None for those
        days. The policy then divided a few days of sales by 28, so every item looked slow
        and too little was ordered in a run's first month.)

        None when the owner cannot know: an evening was missed, or the records hold a sale of
        this variant from an evening of the 28 that the owner did not see.
        """
        if not (self.stock_aware_buying and self._in_stock):
            return None
        seen_from = self._in_stock[0][0]
        evenings = len(self._in_stock)
        without_a_gap = seen_from == today - timedelta(days=evenings - 1)
        if not without_a_gap:
            return None
        first_evening = self._look_back_from(today)
        if seen_from > first_evening:
            sold_unseen = visible.units_sold(
                variant_id, first_evening, seen_from - timedelta(days=1)
            )
            if sold_unseen:
                return None
        return sum(variant_id in in_stock for _, in_stock in self._in_stock)

    def _look_back_from(self, today: date) -> date:
        """The first of the days this owner looks back on. Tonight is the last."""
        return today - timedelta(days=self.policy.habits.look_back_days - 1)

    def _observed_lead_days(self, supplier_id: str) -> int | None:
        """How long this store's orders from a supplier have really taken, on average.

        The mean wait in calendar days, rounded up, from the evening an order was placed to the
        morning its first box was booked in. None until something has come from this supplier.
        It knows only what _settle has booked. That happens in the morning, before the store
        opens, and the review is after the close, so a box of today counts tonight. Orders that
        are still open are left out, because when they come is the supplier's secret (_coming).
        """
        orders = self._orders_seen[supplier_id]
        if not (self.seen_wait_buying and orders):
            return None
        rounded_up = -(-self._days_waited[supplier_id] // orders)
        # A box always comes at least a morning after its order. The policy takes no wait of 0,
        # so one booked in on the day of its order would count as one day.
        return max(1, rounded_up)

    def _in_their_own_way(
        self, rule: StockCounts, today: date, visible: Visible, lines: Sequence[Line]
    ) -> tuple[str, ...]:
        """What this owner has counted in the morning, of what is due and of the whole shop.

        They go by the store's records, and by what somebody asked for today that was gone although
        the record had some. What is not on sale yet, or leaves the shop in the morning, is neither.
        """
        due = frozenset(self._to_count)
        if self._time is not None:
            odd = min(rule.odd_a_night, sum(visible.recorded_units(name) >= 0 for name in due))
            rule = replace(rule, odd_a_night=self._time.counts_now(odd))
        there = {
            row.variant_id
            for row in self._known(today)
            if row.launch <= today and row.variant_id not in self._to_clear
        }
        asked = {
            "odd": [line.visible for line in lines if line.visible.variant_id in due],
            "empty": visible.found_empty_on(today) & there,
        }
        tonight = counts_tonight(rule, self.seed, today, **asked, known=there)
        if self._count_work is None:
            return tonight
        # What is odd or was found empty is looked up in passing. The rest is a job for somebody.
        whole = set(tonight) - set(counts_tonight(rule, self.seed, today, **asked, known=()))
        best = self._the_best(self._count_work, today, visible, lines, there)
        self._pay_to_count(whole | best, visible)
        return tuple(dict.fromkeys((*tonight, *sorted(best))))

    def _the_best(
        self,
        work: CountsAreWork,
        today: date,
        visible: Visible,
        lines: Sequence[Line],
        there: Collection[str],
    ) -> set[str]:
        """Every size of the shoes that sell best, on the evening of the week for them.

        In a shop without staff the owner counts them of an evening, as far as there is time.
        """
        sizes: dict[tuple[str, str], list[str]] = defaultdict(list)
        sold: Counter[tuple[str, str]] = Counter()
        for line in lines:
            row = self._row[line.visible.variant_id]
            if row.variant_id in there:
                shoe = row.style_id, row.color
                sizes[shoe].append(row.variant_id)
                sold[shoe] += line.visible.sold_28d
        found = [name for shoe in best_shoes(work, today, sold) for name in sizes[shoe]]
        if self._time is not None and not self.hour_cents and found:
            pairs = sum(max(0, visible.recorded_units(name)) for name in found)
            found = found[: self._time.counts_best(len(found), work.hours(pairs) * 60)]
        return set(found)

    def _pay_to_count(self, names: Collection[str], visible: Visible) -> None:
        """The hours that it takes, by what the record says is there.

        INTERIM: the staff come earlier for it and are paid as for any other hour. The owner of a
        shop without staff comes earlier too, and nobody pays them.
        """
        pairs = sum(max(0, visible.recorded_units(name)) for name in names)
        self._count_cents += self._count_work.hours(pairs) * self.hour_cents

    def _count_is_due(self, variant_id: str, today: date, visible: Visible) -> bool:
        """INTERIM: whether a count the policy asks for is really made.

        Once a variant is counted, it is not counted again for a while: 28 days without
        owner_habits. The world asks for a count every evening for stock that has not sold for
        long, and nobody counts the same slow shelf every morning. A record below zero cannot be
        right, so that is counted at once.
        """
        asked = self._count_asked.get(variant_id)
        rested = asked is None or (today - asked).days >= self.policy.habits.recount_rest_days
        return rested or visible.recorded_units(variant_id) < 0

    def _line(
        self,
        row: Variant,
        today: date,
        visible: Visible,
        fast: frozenset[tuple[str, str]] = frozenset(),
        came_in: frozenset[str] = frozenset(),
    ) -> Line:
        """What the owner knows about one variant tonight."""
        variant_id = row.variant_id
        last_sale = visible.last_sale_day(variant_id)
        waiting_since = row.launch if last_sale is None else last_sale
        season_start = self._season_start(row, today)
        if season_start is not None and season_start <= today:
            # Nobody expected it to sell before.
            waiting_since = max(waiting_since, season_start)
        # The launch day stays announced after it has passed. The policy ignores it once
        # the first buy is made. But a first buy can be cancelled, and that news comes at
        # the launch or later, so this is what lets the owner try again.
        announced_launch = row.launch if row.launch > self.first_day else None
        if self.sold_is_established and last_sale is not None:
            # What has sold is no launch any more. The policy cannot see that by itself when the
            # last sale was on the launch day: the days since then are the same either way.
            announced_launch = None
        tag_changed = self._tag_changed.get(variant_id)
        seen = Snapshot(
            variant_id=variant_id,
            as_of=today,
            recorded=visible.recorded_units(variant_id),
            on_order=self._on_its_way(variant_id),
            sold_28d=visible.units_sold(variant_id, self._look_back_from(today), today),
            # Before the launch day this would be below zero.
            days_since_sale=max(0, (today - waiting_since).days),
            budget_cents=max(0, self.book.cash_cents + self._credit),
            in_stock_days_28d=self._in_stock_days(variant_id, today, visible),
            observed_lead_days=self._observed_lead_days(row.supplier_id),
            look_back_days=self.policy.habits.look_back_days,
        )
        line = Line(
            self._with_what_was_heard(seen, today),
            self.terms[variant_id],
            announced_launch=announced_launch,
            launch_ordered=variant_id in self._first_buy,
            supplier_id=row.supplier_id,
            belief=self._beliefs.get((row.style_id, row.color)),
            # A supplier that sends nothing gets no orders, and neither does one that has said it
            # has none until some day. Everything else goes on as before.
            dropped=self._is_given_up(row)
            or self._more_from.get(variant_id, today) > today
            or (row.style_id, row.color) in self._slow,
            marked_bps=self._marked_down.get(variant_id, 0),
            tag_days=None if tag_changed is None else (today - tag_changed).days,
            came_in=variant_id in came_in,
            at_most=self._most_to_refill(row, today, visible, fast),
            season=self._season_buy(row, today),
            out_of_season=self._sold_out_of_season(row, today),
            last_season=self._last_season.get((row.style_id, row.color)),
            before=self._before(row),
        )
        return line if self._around is None else self._or_elsewhere(line, row, today)

    def _second_of(self, row: Variant) -> SecondSeller | None:
        """Who sells this shoe besides its brand."""
        item = row.style_id, row.color
        if item not in self._seconds:
            self._seconds[item] = second_seller(self.seed, self.store_id, row.supplier_id, item)
        return self._seconds[item]

    def _or_elsewhere(self, line: Line, row: Variant, today: date) -> Line:
        """The same line at a second seller's terms, when the owner would order it there tonight.

        It is about more of a shoe that the shop has sold. What is bought for a launch or a season
        comes from the brand. The brand is out of it only when it has said so. INTERIM: whoever asks
        a second seller is told at once whether it is there, and asking costs no time.
        """
        name, item = row.variant_id, (row.style_id, row.color)
        seller = self._second_of(row)
        first_buy = row.launch > self.first_day and name not in self._first_buy
        if seller is None or first_buy or line.season is not None or item in self._dropped:
            return line
        if self._standing.get(row.supplier_id) == "stopped":
            return line
        out = item in self._not_made or self._more_from.get(name, today) > today
        if not self._around.goes_there(seller, brand_is_out=out):
            return line
        if not has_it(self.seed, seller, name, today):
            return line
        self._elsewhere[name] = seller
        waited = self._observed_lead_days(seller.supplier_id)
        return replace(
            line,
            visible=replace(line.visible, observed_lead_days=waited),
            terms=Terms(seller.cents(line.terms.unit_cents), 1, 1, seller.lead_days),
            supplier_id=seller.supplier_id,
            dropped=False,
        )

    def _season_start(self, row: Variant, today: date) -> date | None:
        """The first day of this item's season that is on, or of the next one. None: it has none."""
        begins = self._seasons_begin.get((row.style_id, row.color))
        if self._core_rule is None or begins is None:
            return None
        return season_of(begins, self._core_rule.season_days, today)[0]

    def _season_buy(self, row: Variant, today: date) -> SeasonBuy | None:
        """The buy for a season that is due tonight and was not made yet. None: there is none."""
        self._season_due.pop(row.variant_id, None)
        self._season_wants.pop(row.variant_id, None)
        due = self._season_buy_due(row, today)
        if due is None:
            return None
        self._season_due[row.variant_id], buy = due
        return buy

    def _season_buy_due(self, row: Variant, today: date) -> tuple[date, SeasonBuy] | None:
        """The same with the day its season starts, and nothing is noted down."""
        rule, item = self._core_rule, (row.style_id, row.color)
        if rule is None or item in self._dropped or item not in self._seasons_begin:
            return None
        season = season_of(self._seasons_begin[item], rule.season_days, today)
        bought = self._season_bought.get(row.variant_id)
        if bought == season[0] or (row.variant_id, season[0]) in self._bought_ahead:
            return None
        if season[0] <= today and self._marked_down.get(row.variant_id):
            return None  # nobody buys more of what they are selling off
        lead, early = self.terms[row.variant_id].lead_days, self.policy.launch_buffer_days
        due = season_buy(rule, season, today, lead, early)
        if due is None:
            return None
        return season[0], replace(due, depth=due.depth * self._reckons_with(row, season[0]))

    def _reckons_with(self, row: Variant, starts: date) -> float:
        """What this owner thinks the season that begins on this day sells against the one before.

        1 for a shoe that is new in it. Any other is last year's model by then, and what the owner
        remembers of it is its last season.
        """
        begins = self._seasons_begin[row.style_id, row.color]
        new_in = first_season(begins, self._core_rule.season_days, row.launch, self.first_day)
        last_years = self.last_years_sells if starts > new_in else 1.0
        return last_years * self._part_of_the_shoppers(starts)

    def _part_of_the_shoppers(self, starts: date) -> float:
        """What a size sells in the season that begins then, against the days that its pace is from.

        By the owner's own list: the sizes that were in stock and in season on the evenings they
        look back on, against those that will be on offer over that season. INTERIM: the evenings
        are the first and the last of them, and the season is five days spread over it.
        """
        if self._shares is None or not self._in_stock:
            return 1.0
        today = self._in_stock[-1][0]
        if self._parts[0] != today:
            self._parts = today, {}
        part = self._parts[1].get(starts)
        if part is None:
            rows = self._known(today)
            seen = (self._in_stock[0], self._in_stock[-1])
            now = [
                sum(row.variant_id in there and self._is_wanted_on(row, day) for row in rows)
                for day, there in seen
            ]
            # Who buys late buys for what is left of it.
            ends = starts + timedelta(days=self._core_rule.season_days - 1)
            begins = min(max(starts, today), ends)
            step = (ends - begins).days / 4
            days = [begins + timedelta(days=round(n * step)) for n in range(5)]
            then = [
                sum(
                    row.launch <= day
                    and (row.style_id, row.color) not in self._dropped
                    and self._is_wanted_on(row, day)
                    for row in rows
                )
                for day in days
            ]
            part = self._shares.part(now=sum(now) / len(now), then=sum(then) / len(then))
            self._parts[1][starts] = part
        return part

    def _is_wanted_on(self, row: Variant, day: date) -> bool:
        """Whether its owner thinks that day is in its season. A core shoe is always wanted."""
        starts = self._season_start(row, day)
        return starts is None or starts <= day

    def _sold_out_of_season(self, row: Variant, today: date) -> bool:
        """Whether the middle of the days this owner looks back on is outside the item's season."""
        begins = self._seasons_begin.get((row.style_id, row.color))
        if self._core_rule is None or begins is None:
            return False
        middle = today - timedelta(days=self.policy.habits.look_back_days // 2)
        return season_of(begins, self._core_rule.season_days, middle)[0] > middle

    def _is_refilled_now(self, rule: CoreRule, row: Variant, today: date) -> bool:
        """Whether a seasonal item that sells fast is one that this owner refills, and in time.

        Who bought less for the season (rescues) refills every one that does. With hits_again the
        others go by how large the hit is, and without it by one throw for the item.
        """
        item = row.style_id, row.color
        start, end = season_of(self._seasons_begin[item], rule.season_days, today)
        in_time = start <= today and self._days_a_box_would_have([row], end, today) >= LEAST_DAYS
        if not in_time or "light season" in self._trouble.on:
            return in_time
        if self.hits_again:
            return self._said_yes(row, today)
        return is_refilled(self.seed, self.store_id, rule, *item)

    def _said_yes(self, row: Variant, today: date) -> bool:
        """Whether this owner wanted more of a seasonal item in the season that is on tonight."""
        wanted = self._wants_more.get((row.style_id, row.color))
        return wanted is not None and wanted == self._season_start(row, today)

    def _is_bought_again(self, row: Variant, today: date, fast: frozenset[tuple[str, str]]) -> bool:
        """Whether this owner refills the item. A seasonal one is mostly bought once a season."""
        if self._core_rule is None or row.style_id in self._core:
            return True
        item = row.style_id, row.color
        # With hits_again two things are as good as the proof: the hit is gone in every size, or
        # this owner has said yes to it. With half of its sizes gone it sells less, and nobody
        # forgets a yes for that. A careful owner's limit stays: see _most_to_refill.
        is_hit = item in self._gone_early or self._said_yes(row, today)
        fast_now = item in fast or (is_hit and item not in self._dropped)
        return fast_now and self._is_refilled_now(self._core_rule, row, today)

    def _most_to_refill(
        self, row: Variant, today: date, visible: Visible, fast: frozenset[tuple[str, str]]
    ) -> int | None:
        """The limit of a careful owner for one variant tonight. None: there is none.

        Only the proof that it sells fast lifts it, and never the yes of hits_again.
        """
        if not self._is_bought_again(row, today, fast):
            return 0
        if self._careful is None or (row.style_id, row.color) in fast:
            return None
        name = row.variant_id
        return most_to_order(
            sold=visible.units_sold(name, self.first_day, today),
            refilled=max(0, self._refilled[name]),
            there_or_coming=visible.recorded_units(name) + self._on_its_way(name),
        )

    def _place(
        self, order: Order, *, has_it: bool = False
    ) -> tuple[PlacedOrder, list[PlannedDelivery]]:
        """Accept one order, and let the supplier make its private plan for it.

        has_it: the brand has offered these very pairs, so it cannot be out of them.
        """
        supplier_id = self._row[order.variant_id].supplier_id
        # Who wants cash on delivery is paid on the evening the box is in.
        net_days = 0 if supplier_id in self._standing else self._net_days(supplier_id)
        self.book.accept(order, supplier_id, net_days=net_days)
        if not has_it and (said := self._none_left(order)) is not None:
            self._answers[order.order_id] = said
            return self._expect(order, refused(self.seed, order))
        kind = self._kind_on(order.placed, supplier_id)
        schedule = deliveries(
            self.seed,
            supplier_id,
            order,
            habits=self.habits_of[supplier_id] if kind is None else kind.habits,
            one_shipment=self.one_shipment,
            short_boxes=None if kind is None else kind.short_boxes,
            own_spells=self.bad_spells,
        )
        return self._expect(order, schedule)

    def _kind_on(self, today: date, supplier_id: str) -> SupplierKind | None:
        """How this brand handles what is ordered today. None without supplier_kinds."""
        kind = self._kinds.get(supplier_id)
        if kind is None or not self.brand_turns:
            return kind
        return as_it_is_now(kind, self.seed, supplier_id, self.first_day, today)

    def _seller_of(self, order: Order) -> str:
        """Who got this order: the brand, or a second seller."""
        return self._sold_by.get(order.order_id, self._row[order.variant_id].supplier_id)

    def _place_elsewhere(self, order: Order) -> tuple[PlacedOrder, list[PlannedDelivery]]:
        """Accept one order with a second seller, who has it and wants the money with the box.

        INTERIM: what it has it sends in full and on the day it says, and its bill is right.
        """
        who = self._elsewhere[order.variant_id].supplier_id
        self._sold_by[order.order_id] = who
        row = self._row[order.variant_id]
        self._from_others.add((row.style_id, row.color))
        self.book.accept(order, who, net_days=0)
        event = Fulfillment(f"{order.order_id}/final", order.promised, order.units, 0)
        return self._expect(order, [event])

    def _none_left(self, order: Order) -> NoneLeft | None:
        """What the supplier will say to this order if it has none. None: it has some.

        A first buy was ordered ahead and is made for the store, so there always is some. An order
        for a season is made for it too, months later, and is refused only if the shoe is not made
        any more. With wanted_truly a brand can also be out of a seasonal shoe for the rest of its
        season. It is asked about a refill only, and not about what is bought for the season.
        """
        row = self._row[order.variant_id]
        first_buy = row.launch > self.first_day and order.variant_id not in self._first_buy
        if self.stock_of is None or first_buy:
            return None
        said = none_left(self.seed, self.stock_of[row.supplier_id], row, order.placed)
        if order.order_id in self._ahead:
            return said if said is not None and said.back is None else None
        if said is not None or order.variant_id in self._season_due:
            return said
        return self._none_this_season(row, order.placed)

    def _none_this_season(self, row: Variant, placed: date) -> NoneLeft | None:
        """What the brand says to a refill if it has sold out of a seasonal shoe. None: it has it.

        It goes by what the shoe truly is, also when the owner takes it for a core one, and by how
        wanted it truly is. It never goes by what this store sells or orders.
        """
        seasons, item = self.style_seasons, (row.style_id, row.color)
        if self.wanted_truly is None or row.style_id in seasons.core:
            return None
        start, end = season_of(seasons.begins[item], seasons.rule.season_days, placed)
        if start > placed:
            return None
        shoe = f"{row.supplier_id}/{row.store_id}/{row.style_id}/{row.color}"
        sizes = self._sizes_of[item]
        place, many, wanted = sizes.index(row.size_index), len(sizes), self.wanted_truly[item]
        if (
            self.size_runs and self.store is not None
        ):  # the middle of its own run, and not of all widths together
            place, many = in_its_run(self.store.size_weights, row.size_index)
        if brand_has(self.seed, shoe, start, place, many, appeal=wanted):
            return None
        return NoneLeft(end + timedelta(days=1))

    def _place_cartons(
        self, quote: CartonQuote, today: date, free_cents: int
    ) -> list[tuple[PlacedOrder, list[PlannedDelivery]]]:
        """Accept one carton quote: an order line for every size in it, which come together."""
        if quote.offer.supplier_id in self._standing:
            quote = replace(quote, offer=replace(quote.offer, net_days=0))
        lines = self.book.accept_cartons(quote, today, free_cents=free_cents)
        said = {line.order_id: self._none_left(line) for line in lines}
        if any(said.values()):
            return self._refuse_the_carton(lines, said)
        schedule: dict[str, list[Fulfillment]] = {line.order_id: [] for line in lines}
        habits = self.habits_of[quote.offer.supplier_id]
        if (kind := self._kind_on(today, quote.offer.supplier_id)) is not None:
            habits = kind.carton_habits
        for order_id, event in carton_deliveries_by_habit(
            self.seed, quote, today, habits=habits, own_spells=self.bad_spells
        ):
            schedule[order_id].append(event)
        return [self._expect(line, schedule[line.order_id]) for line in lines]

    def _refuse_the_carton(
        self, lines: Sequence[Order], said: Mapping[str, NoneLeft | None]
    ) -> list[tuple[PlacedOrder, list[PlannedDelivery]]]:
        """Nothing of a carton comes when one of its sizes is gone. One answer is for all of it."""
        (answer,) = refused(self.seed, lines[0])
        placed = []
        for line in lines:
            # What the supplier does have, it had on the day of the order.
            self._answers[line.order_id] = said[line.order_id] or NoneLeft(line.placed)
            event = Fulfillment(f"{line.order_id}/final", answer.due, 0, line.units)
            placed.append(self._expect(line, [event]))
        return placed

    def _expect(
        self, order: Order, schedule: Sequence[Fulfillment]
    ) -> tuple[PlacedOrder, list[PlannedDelivery]]:
        """Write down an accepted order, and put the supplier's plan for it away until it comes."""
        if self._patience is not None:
            schedule = self._as_long_as_the_owner_waits(order, schedule)
        row = self._row[order.variant_id]
        if row.launch > self.first_day:
            self._first_buy.setdefault(order.variant_id, order.order_id)
        if self._first_buy.get(order.variant_id) != order.order_id:
            self._refilled[order.variant_id] += order.units
        season, wanted = (
            # What is due tonight is not what an order for the next season was placed for.
            None if order.order_id in self._ahead else self._season_due.get(order.variant_id),
            self._season_wants.get(order.variant_id),
        )
        if season is not None and wanted is not None and order.units >= wanted:
            # Fewer than wanted, or a buy that nobody could size yet, leaves the season open.
            self._season_bought[order.variant_id] = season
        if season is not None:
            placed_for, orders = self._season_orders.get(order.variant_id, (season, frozenset()))
            known = orders if placed_for == season else frozenset()
            self._season_orders[order.variant_id] = season, known | {order.order_id}
        for event in schedule:
            self._coming.setdefault(event.due, []).append((order, event))
        placed = PlacedOrder(
            order_id=order.order_id,
            variant_id=order.variant_id,
            supplier_id=self._seller_of(order),
            units=order.units,
            unit_cost_cents=order.terms.unit_cents,
            placed_day=order.placed,
            promised_day=order.promised,
        )
        return placed, [
            PlannedDelivery(order.order_id, e.event_id, e.due, e.received, e.cancelled)
            for e in schedule
        ]

    def _as_long_as_the_owner_waits(
        self, order: Order, schedule: Sequence[Fulfillment]
    ) -> Sequence[Fulfillment]:
        """The supplier's plan, ended on the last day this owner waits for a late order.

        It is worked out on the evening of the order and tells nobody anything early. The owner
        reads it on the day, like every other plan in _coming.
        """
        until_then = cancel_late(self._patience, order, schedule)
        # The world leaves the plan as it is when the owner cancels nothing.
        if until_then != tuple(schedule):
            last = until_then[-1]
            never_seen = [event for event in schedule if event not in until_then]
            self._cuts.append(
                OwnerCancels(
                    order_id=order.order_id,
                    event_id=last.event_id,
                    day=last.due,
                    units=last.cancelled,
                    supplier_units=sum(event.received for event in never_seen),
                    supplier_day=schedule[-1].due,
                )
            )
        return until_then
