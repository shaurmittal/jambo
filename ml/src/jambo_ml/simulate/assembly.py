"""Joining the world to the runtime: a generated store, ready to run.

simulate/world/ decides what a store is like: its profile, its assortment, its calendar and
how its shoppers choose. The runtime decides what happens: who arrives when, what the checkout
can sell them and what goes wrong (troubles.py). The owner's side (buying, prices, money) is
joined in assembly_back_office.py, with the simple rules for refills in assembly_buying_rules.py.
assembly_staff.py and assembly_evenings.py put a day of the staff and an evening of the owner
together. These five are the only runtime files that import the world, so a change on one side
meets the other side here and nowhere else.
"""

import math
import re
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping, Sequence, Set
from dataclasses import asdict, dataclass, field, replace
from datetime import date, datetime, timedelta
from functools import cached_property, lru_cache, partial
from itertools import count

from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.assembly_buying_rules import BUYING_RULES
from jambo_ml.simulate.assembly_staff import (
    WorldStaff,
    shifts_of_a_year,
    usual_loads,
    usual_week,
    year_before,
)
from jambo_ml.simulate.core.clock import BusinessDay, business_days
from jambo_ml.simulate.core.interfaces import (
    AgainDemand,
    CrowdLoss,
    DayDemand,
    NewPrice,
    PatientDemand,
    Request,
    StoreScenario,
    TryOn,
    VariantInfo,
    Visible,
    WallDemand,
    listed_later,
)
from jambo_ml.simulate.core.streams import stream
from jambo_ml.simulate.demand.arrivals import arrival_times
from jambo_ml.simulate.observations.hidden import ASKED_AGAIN
from jambo_ml.simulate.record_habits import record_habits
from jambo_ml.simulate.troubles import DrawnTroubles, daily_loss_chance
from jambo_ml.simulate.world.able_staff import able_staff, could_be, usual_skill
from jambo_ml.simulate.world.adviser import DIAGNOSIS, KNOWS
from jambo_ml.simulate.world.baskets import Baskets, baskets, second_wish
from jambo_ml.simulate.world.boxes_wait import boxes_wait
from jambo_ml.simulate.world.brand_taste import brand_taste, maker_of, standing_of
from jambo_ml.simulate.world.broken_pairs import is_written_off, writes_off
from jambo_ml.simulate.world.broken_runs import (
    BrokenRuns,
    as_they_see_it,
    broken_runs,
    passed_over,
)
from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.busy_floor import busy_floor
from jambo_ml.simulate.world.calendar import USUAL_CALENDAR, StoreCalendar, store_calendar
from jambo_ml.simulate.world.carry_over import (
    AgeingSeasons,
    ageing_seasons,
    carry_rule,
    next_versions,
)
from jambo_ml.simulate.world.catalog import (
    RangeDraw,
    Variant,
    catalog,
    drawn_range,
    not_spent_cents,
    sized_range,
    stock_in_season,
    usual_range,
)
from jambo_ml.simulate.world.catalog_habits import USUAL as USUAL_CATALOG
from jambo_ml.simulate.world.catalog_habits import CatalogHabits, catalog_habits
from jambo_ml.simulate.world.choice import Offers, moved_by_a_discount, prepare, prepare_kinds
from jambo_ml.simulate.world.climate import climate
from jambo_ml.simulate.world.collections import LAUNCH_DAYS, CollectionRule, collection_rule
from jambo_ml.simulate.world.comes_again import (
    ComesAgain,
    Hoping,
    LetDown,
    comes_again,
    this_morning,
    tonight,
)
from jambo_ml.simulate.world.core_styles import (
    StyleSeasons,
    core_rule,
    is_out_of_season,
    season_of,
    style_seasons,
    wanted_by_the_owner,
)
from jambo_ml.simulate.world.costs_of_sales import (
    STAFF,
    costs_of_sales,
    is_new_opening,
    usual_week_cents,
)
from jambo_ml.simulate.world.demand_habits import USUAL as USUAL_DEMAND
from jambo_ml.simulate.world.demand_habits import DemandHabits, demand_habits
from jambo_ml.simulate.world.departments import (
    Departments,
    department_of,
    departments,
    school_draw,
)
from jambo_ml.simulate.world.economy import (
    Economy,
    economy,
    minds_prices,
    share_that_comes_out,
    slumps,
)
from jambo_ml.simulate.world.environment import Conditions, environment
from jambo_ml.simulate.world.exchanges import Exchanges, asks_instead, exchanges
from jambo_ml.simulate.world.fixed_costs import expected_margin, fixed_costs
from jambo_ml.simulate.world.goods import (
    Goods,
    GoodsRule,
    a_day_later,
    goods_of,
    in_the_trades_seasons,
)
from jambo_ml.simulate.world.hears import Ears, hears_rule
from jambo_ml.simulate.world.hopes_in_sales import signed_for_sales
from jambo_ml.simulate.world.keeps_up import KeepsUp, keeps_up
from jambo_ml.simulate.world.known_dates import KnownDates, known_dates, share_that_comes_on
from jambo_ml.simulate.world.lasting_loss import LastingLoss, lasting_loss, share_that_comes
from jambo_ml.simulate.world.level_shelves import level_shelves, start_cents, usual_depth
from jambo_ml.simulate.world.lifecycle import lifecycle, product_lifecycle, range_appeal
from jambo_ml.simulate.world.line_sheets import line_sheets, place_of
from jambo_ml.simulate.world.lost_shoppers import (
    LostShoppers,
    Memory,
    after_a_day,
    first_memory,
    lost_shoppers,
    stays_away,
)
from jambo_ml.simulate.world.markdown import markdown_profile
from jambo_ml.simulate.world.markdown_steps import shoe_of
from jambo_ml.simulate.world.mishaps import A_USUAL_RENT, is_shut, mishaps, rent_without
from jambo_ml.simulate.world.moves_on import MovesOn, in_mind, moves_on
from jambo_ml.simulate.world.neighbours import (
    Neighbours,
    minds_a_rival,
    neighbours,
    share_that_comes_by,
)
from jambo_ml.simulate.world.new_openings import (
    NewOpening,
    new_opening,
    share_that_knows,
    what_the_owner_knows,
)
from jambo_ml.simulate.world.next_size import Beside, NextSize, makes_do, next_size, sizes_beside
from jambo_ml.simulate.world.old_street import STRETCH_DAYS, changes, people_by
from jambo_ml.simulate.world.older_range import with_older_ones, years_there
from jambo_ml.simulate.world.on_the_wall import OnTheWall, Wants, on_the_wall, what_they_ask
from jambo_ml.simulate.world.opening_hours import (
    OpeningHours,
    opening_hours,
    shut_hours,
    visits_when_open,
)
from jambo_ml.simulate.world.operations import OperationRules, operation_rules
from jambo_ml.simulate.world.other_costs import other_costs
from jambo_ml.simulate.world.overheads import overheads, wages_without
from jambo_ml.simulate.world.owner_leaves import leaves
from jambo_ml.simulate.world.owner_pay import (
    goods_to_come,
    lives_on_cents,
    opening_cents,
    owner_pay,
    season_cents,
)
from jambo_ml.simulate.world.owner_types import owner_type
from jambo_ml.simulate.world.patient_shoppers import (
    PatientShoppers,
    Prices,
    Wish,
    one_day,
    patient_shoppers,
)
from jambo_ml.simulate.world.pay_by_books import PayPlan
from jambo_ml.simulate.world.people import OWNER, people, team
from jambo_ml.simulate.world.place import place_rule
from jambo_ml.simulate.world.place_year import place_year
from jambo_ml.simulate.world.price_levels import price_level
from jambo_ml.simulate.world.price_rises import Rise, cost_on, price_on, rises
from jambo_ml.simulate.world.product import ProductRules
from jambo_ml.simulate.world.reasoned_sales import reasoned_sales
from jambo_ml.simulate.world.rescues import A_MONTH, weekly_cents
from jambo_ml.simulate.world.runs_small import Asks, Fit, Fitting, asks_for, fits, fitting
from jambo_ml.simulate.world.sale_draws import (
    SaleDraws,
    more_come,
    sale_draws,
    share_that_comes_for_it,
)
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.season_orders import CLOSES_DAYS, SHOWS_DAYS, book_of, shown_on
from jambo_ml.simulate.world.season_view import season_view
from jambo_ml.simulate.world.settled_mix import seen_to_sell, settled_mix
from jambo_ml.simulate.world.settled_stock import REALLY_SELLS, settled_weeks
from jambo_ml.simulate.world.settled_stock import SOLD_OF_ASKED as SOLD_OF_ASKED_NOW
from jambo_ml.simulate.world.shop_limits import (
    AGAIN,
    SOLD_OF_ASKED,
    drawn_again,
    is_left_out,
    largest_year_cents,
    smallest_year_cents,
)
from jambo_ml.simulate.world.shopper import Intent, Preferences, preferences
from jambo_ml.simulate.world.shopper_types import (
    EXACT,
    KINDS,
    MixedOffers,
    ShopperTypes,
    shopper_types,
)
from jambo_ml.simulate.world.size_runs import size_runs, with_size_runs
from jambo_ml.simulate.world.slow_shoes import slow_shoes
from jambo_ml.simulate.world.smallest_order import smallest_order
from jambo_ml.simulate.world.sound_returns import return_rule
from jambo_ml.simulate.world.sound_shops import real_rent, sound_costs, sound_loan
from jambo_ml.simulate.world.stock_costs import BackRoom, stock_rule, without_keeping
from jambo_ml.simulate.world.stock_counts import stock_counts
from jambo_ml.simulate.world.stocks_as_meant import place_among_owners, spare_pct
from jambo_ml.simulate.world.stretched import stretched
from jambo_ml.simulate.world.supplier_offers import deal_habits, offer_habits
from jambo_ml.simulate.world.supplier_stock import (
    SupplierStock,
    still_wanted,
    stops_on,
    supplier_stock,
)
from jambo_ml.simulate.world.suppliers import opening_cash_cents, opening_pack_limit
from jambo_ml.simulate.world.thin_floor import cover_hours, owner_can, thin_floor, usual_hours
from jambo_ml.simulate.world.traffic import TrafficRules, traffic_day, traffic_rules
from jambo_ml.simulate.world.wall_room import (
    LOOKS_BACK_DAYS,
    Shown,
    WallRoom,
    in_the_back,
    wall_room,
)
from jambo_ml.simulate.world.winters import how_a_style_feels
from jambo_ml.simulate.world.worn_out import steady_hours, tired_owner
from jambo_ml.simulate.world.worn_range import left_of_range
from jambo_ml.simulate.world.wrong_boxes import (
    put_back_as,
    weeks_since_a_count,
    wrong_at_first,
    wrong_box_share,
)
from jambo_ml.simulate.world.wrong_rings import Alike, all_alike, rung_up_as, wrong_share
from jambo_ml.simulate.world.year_memory import year_memory


@dataclass(frozen=True)
class WorldOptions:
    """Which of the world's effects are on, and how much stock the store starts with."""

    # How many styles the store carries. None: as many as fit how busy it is. A number is the same
    # number for every store.
    styles: int | None = None
    # The buyer roughly knew which styles sell when the opening stock was bought. It goes with a
    # range that follows the traffic. With an explicit number of styles it changes nothing, and
    # the opening stock is spread without looking at the styles (ml/docs/world/V2.md).
    informed_opening: bool = True
    # Each store draws how broad its range is: a specialist carries few styles and a generalist
    # many, at the same traffic. Off, stores with the same shoppers carry the same number, from
    # 6 to 24. It cannot go with a number in styles, which is the same for every store.
    store_range: bool = False
    conditions: bool = True  # holidays, weather, sudden shocks and closed days
    seasonal: bool = True  # busier and quieter times of the year
    hourly: bool = True  # busier and quieter hours of the day
    # For a fortnight a group of styles is wanted up to 5 times as much, or a fifth as much.
    trends: bool = True
    # Every visitor has a fixed taste for each item, so an offer only wins visitors for what is on
    # offer (ml/docs/world/PRICE.md). Off, a discount on one item can move a visitor from one
    # full-price item to another. Use it on both sides of a comparison of prices.
    price_replay: bool = False
    # Each store gets rules of its own for its products (ml/docs/world/MECHANISMS.md): whether it
    # has trends at all, which kind of style it has most of, and how its shoppers react to a
    # discount. Off, all stores share one way of working these out.
    store_product_rules: bool = False
    # The chance, from 0 to 1, that a store's shoppers react to a deep discount at all
    # (ml/docs/world/MARKDOWN-SHARE.md). None: the world's own chance, which is 37.5% with
    # store_product_rules and 50% without. Nobody has chosen a number yet.
    markdown_response_share: float | None = None
    # No store gets fewer shoppers than a small real shop would (the world's floor of 30 to 40
    # requests a week). Off, a store keeps its first draw, which can be two requests a week.
    traffic_floor: bool = True
    # That floor is 4 to 6 requests a week, so that quiet stores differ from each other. Off, it
    # is 30 to 40, which lifts a quarter of all stores to about the same traffic. It means nothing
    # when traffic_floor is off.
    low_traffic_floor: bool = False
    # Each store gets rules of its own for how its traffic moves (ml/docs/world/MECHANISMS.md).
    # Off, all stores share one way of working it out, only with other numbers.
    store_traffic_rules: bool = False
    # Each of these four takes one effect away from every store. They mean nothing without
    # store_traffic_rules.
    traffic_yearly: bool = True  # a yearly wave, in the stores that drew one
    traffic_weekends: bool = True  # weekends busier or quieter than weekdays, in most stores
    traffic_hours: bool = True  # busier and quieter hours of the day, in most stores
    # In about two of three stores days differ by more than the luck of who walks in: every day
    # is a bit busier or quieter, or now and then nobody comes at all.
    traffic_counts: bool = True
    # Fewer stores whose weekends are like their weekdays: the world gives 8.75% of stores a
    # weekend factor of exactly 1, where it gives a third. With store_traffic_rules, which take
    # the weekly pattern away from a fifth, that is 27% of stores where it was 47%. The 27% is
    # Ishnoor's judgement of Dec 28, 2026, and comes from no real store. Without
    # store_traffic_rules only the 8.75% are flat.
    flat_weekends_27: bool = False
    # New styles arrive through the year (ml/docs/world/COLLECTIONS.md). Each store draws how many
    # collections a year it brings in, from none to 6, and how much of its range they renew. Its
    # records list such a style from the day the store hears of it. All of it is an assumption and
    # comes from no real store. Off, every style is on sale by day 60 of a run and none comes later.
    collections: bool = False
    # A shop takes in about as much new as its range loses in a year, and a few let it run down
    # (ml/docs/world/KEEPS-UP.md). Off, how much comes has nothing to do with the shop, and one in
    # five never takes in a new shoe. Every number is an assumption. It needs collections, and
    # core_styles and carry_over, which say what wears out.
    keeps_up: bool = False
    # A run begins with the shop's whole range on the shelf (ml/docs/world/STEADY-START.md). The
    # stock is as large as without it and spread over all of the range. What is new after the first
    # day comes only with the shop's own collections, also in the first 60 days. And with
    # supplier_credit the days before the run count as the owner's plan says, and not as days
    # without a sale. A new opening (new_openings) has no such days, and nobody knows it yet. No
    # number is assumed that was not there. Off, every shop gets a third of its range in the first
    # 60 days, whatever its habits. Without collections nothing would ever be new, so it is refused
    # without them.
    steady_start: bool = False
    # Each store is cheap or dear, prices in its own way, buys from 1 to 6 of the run's 40
    # suppliers, and buys as deep and judges a style as well as its own owner does
    # (ml/docs/world/CATALOG-HABITS.md). All of it is an assumption and comes from no real store.
    # Off, all stores share one way of working these out, and four suppliers serve them all.
    catalog_habits: bool = False
    # Each store has demand of its own: how unequal its styles are, how fast they age, how far the
    # region's trends reach it, how often it is shut or has an odd day, what a holiday does, and
    # when and in what state things are brought back (ml/docs/world/DEMAND-HABITS.md). All of it
    # is an assumption and comes from no real store. Off, all stores share one way of it.
    demand_habits: bool = False
    # A region's trends, and its mood for cheap or dear goods, begin on any day, last as long as
    # they last and have sizes of their own (same paper). An assumption too. Off, they change on
    # one fixed grid of days, the same in every region.
    drawn_spells: bool = False
    # Each store has a calendar of its own (ml/docs/world/CALENDAR.md): seasons such as the run-up
    # to Christmas, holidays that close it, a week in which days differ, and good and bad months.
    # The dates are public facts. Every strength is an assumption and comes from no real store.
    # Off, no store has a season of the trade and no holiday closes one. It is a part of
    # conditions, so it means nothing without them.
    store_calendar: bool = False
    # Seven owners in ten see their store's seasons coming, some well and some badly, and order
    # for them (ml/docs/world/SEASON-VIEW.md). An assumption that comes from no real store. Off, an
    # owner takes every coming month to be like the last weeks. It means nothing without
    # store_calendar, without buying or with a simple buying_rule.
    season_view: bool = False
    # Each owner has habits of their own (ml/docs/world/OWNER-HABITS.md): how far back they look,
    # when and how deep they mark down, how often they think about an offer, how often they count,
    # and how often an order is not what the rule says. Every range is an assumption and comes from
    # no real store. Off, all owners share one set of numbers. It means nothing without buying.
    owner_habits: bool = False
    # Each supplier has habits of its own, the same in every store (ml/docs/world/
    # SUPPLIER-HABITS.md): how soon it promises, how often it is late or early and by how much, how
    # often it splits or cancels an order, how long a store has to pay and, with supplier_bills, how
    # its bills go wrong. Every range is an assumption and comes from no real store. Off, all
    # suppliers are late equally often. It means nothing without buying.
    supplier_habits: bool = False
    # The owner sizes the first buy of a launch by what the store has sold of the same size lately,
    # enough to last until a refill can be there (ml/docs/world/CATALOG-HABITS.md). When nothing of
    # that size has sold, it is the usual packs. An assumption about owners that comes from no real
    # store. Off, a first buy is the owner's usual number of packs, the same in a quiet store and
    # in a busy one. It means nothing without buying.
    first_buys_by_sales: bool = False
    # Most stores are smaller shops with 50 to 100 styles or mid-sized ones with 85 to 170, and hold
    # a few of each size (ml/docs/world/BREADTH.md). Ishnoor decided those numbers and the mix, and
    # one store in ten is an exception. It is another way to draw a store's own range, so it means
    # nothing without store_range. Off, the middle store has 11 styles and ten of every size.
    shop_sizes: bool = False
    # A store buys from 1 to 60 suppliers out of 400, and not from 1 to 6 out of 40. An owner said
    # 30 to 40, and the range is an assumption. It means nothing without catalog_habits.
    many_suppliers: bool = False
    # Now and then each owner looks at the range and drops some of what sells least, a style in a
    # colour at a time (ml/docs/world/RANGE-DROPS.md). A dropped item is never ordered again, and
    # what is left of it is sold. Each store draws how many go: with collections up to one for each
    # item that arrives, and without them up to a twentieth of the range every 13 weeks. Every
    # number is an assumption and comes from no real store. Off, a style stays in the range for
    # ever. It means nothing without buying.
    range_drops: bool = False
    # Two owners in three cancel what is still missing of an order some time after the promised day
    # (ml/docs/world/LATE-ORDERS.md). Each draws how long they wait, from 7 to 90 days. An
    # assumption that comes from no real store. Off, every owner waits for a late order for as long
    # as it takes. It means nothing without buying.
    late_patience: bool = False
    # Most stores have shoppers of different kinds (ml/docs/world/SHOPPER-TYPES.md): some come for
    # the price, some want one exact shoe, some take something else easily, some bring a lot back.
    # And some visitors only try something on. An assumption that comes from no real store. Off,
    # every shopper of a store follows the store's one rule.
    shopper_types: bool = False
    # Some shoppers want two things in one visit (ml/docs/world/BASKETS.md), and most of them ask
    # for the second only when they got the first. Each store draws how many. It then has fewer
    # buyers, so that it wants as many units a week as without. Every range is an assumption and
    # comes from no real store. Off, a shopper asks for one unit.
    baskets: bool = False
    # Owners keep the stock about level over a year (ml/docs/world/LEVEL-SHELVES.md). Most drop an
    # item for each that arrives, and what is left of it leaves the store 4 to 26 weeks later for a
    # part of its cost. A first buy is as deep as the store opened while nothing tells what sells,
    # and a store opens with enough money for its size. It needs range_drops and catalog_habits.
    # Every range is an assumption and comes from no real store. Off, what is left of a dropped item
    # stays until it is sold, and shelves fill up. It means nothing without buying.
    level_shelves: bool = False
    # Most owners refill carefully (ml/docs/world/CAREFUL-REFILLS.md): no more of a size than was
    # sold, until the shoe has sold fast for about 2 weeks. Ishnoor's rule and his two weeks. Every
    # other number is an assumption, and none comes from a real store. Off, one or two sales are
    # taken for a pace that goes on. It means nothing without buying.
    careful_refills: bool = False
    # About 4 styles in 10 are core (ml/docs/world/CORE-STYLES.md), and owners refill them all
    # year. The others are seasonal. Shoppers want those mostly in their season, and owners buy
    # them once for it and refill few of them. The 4 in 10 and the one buy are Ishnoor's. Every
    # other number is an assumption, and none comes from a real store. Off, every style is
    # refilled alike until it is dropped, and wanted at any time of the year.
    core_styles: bool = False
    # Half of the owners buy one back after a single sale and no more, where the others buy for the
    # weeks to come as if it went on like that. It keeps the shelves of small stores level, and more
    # shoppers go without (ml/docs/world/LEVEL-SHELVES.md). An assumption that comes from no real
    # store. It works alone and is meant to go with level_shelves.
    one_back: bool = False
    # Each owner is more or less careful, and the habits that are their own lean with it, so that
    # they come in bundles (ml/docs/world/OWNER-TYPES.md). It works on the habits of owner_habits,
    # late_patience, range_drops, level_shelves and season_view, whichever are on, and with none of
    # them it changes nothing. How much a habit leans is an assumption and comes from no real
    # store. Off, no habit of an owner knows of another. It means nothing without buying.
    owner_types: bool = False
    # The owner marks down a style in a colour, with one discount for its sizes, and not each size
    # by itself (ml/docs/world/STYLE-MARKDOWNS.md). Each store draws how many of its sizes have to
    # be stuck and how often all of them are reduced. Both ranges are assumptions and come from no
    # real store. Off, two sizes of one shoe can have different prices. It means nothing without
    # buying or without markdowns.
    style_markdowns: bool = False
    # What follows a markdown (ml/docs/world/MARKDOWN-STEPS.md). Most owners judge the whole shoe
    # and not each size, and most take more off after more days without a sale. Half of them order
    # no more of a shoe that is on sale, and some put it back to the full price when a delivery of
    # it is typed in. Every number is an assumption and comes from no real store. Off, a shoe is
    # marked down once, by one amount, until the last pair is gone. It means nothing without
    # style_markdowns, without buying or without markdowns. With a simple buying_rule the refills
    # go on.
    markdown_steps: bool = False
    # The store owes rent every month and wages every week or two, whether it sells or not
    # (ml/docs/world/FIXED-COSTS.md). Each store draws both as a share of what its owner expects to
    # earn, and opens with some money for them. A store that is behind for too long closes for
    # good, and has no rows after that evening. Every range is an assumption and comes from no real
    # store. Off, a store pays for goods and for nothing else, and never closes. It means nothing
    # without buying.
    fixed_costs: bool = False
    # Some of a store's shoppers stay at home for a while when many have lately left with nothing
    # (ml/docs/world/LOST-SHOPPERS.md). Each store draws how much they mind, and how long it lasts.
    # Both ranges are assumptions and come from no real store. Off, just as many people come
    # whatever happened to them, so an empty shelf costs one sale and nothing after it. Two buying
    # rules then no longer meet the same shoppers.
    lost_shoppers: bool = False
    # Some of a store's shoppers learn that prices come down, the more often the more of the store
    # was marked down lately (ml/docs/world/PATIENT-SHOPPERS.md). They go home instead of asking at
    # the full price, and some come back once their shoe is marked down. Each store draws how many,
    # how long they wait and what brings them back. Every range is an assumption and comes from no
    # real store. Off, a markdown only ever brings more people. Two buying rules then no longer
    # meet the same shoppers.
    patient_shoppers: bool = False
    # Some of those who left with nothing come again for the size that was gone
    # (ml/docs/world/COMES-AGAIN.md). Some look in after some days and do not know whether it is
    # there. Others left their name, and the store calls them when a box brings it. Each store draws
    # how many come, how many leave a name, how long all of it lasts and how often they try. Every
    # range is an assumption and comes from no real store. Off, an empty shelf is always a sale
    # lost, and never one that comes later. Two buying rules then no longer meet the same shoppers.
    comes_again: bool = False
    # Some shoppers take the next size of the same shoe when theirs is gone, before they look at any
    # other shoe (ml/docs/world/NEXT-SIZE.md). Each store draws how many would, and how many of them
    # go a size up and not down. What they came for stays their first choice, so it is still missed.
    # Both ranges are assumptions and come from no real store. Off, whoever takes something else
    # takes another shoe in their own size. What shoppers want and would take does not depend on the
    # shelf, so two buying rules still meet the same shoppers.
    next_size: bool = False
    # Most shoppers choose from what they see (ml/docs/world/ON-THE-WALL.md). Who wants a shoe that
    # is there in no size asks for it by name, or for another one, or leaves without a word. The
    # longer it is gone, the fewer ask for it. Each store draws how many. Every range is an
    # assumption and comes from no real store. Off, a shoe that is gone is asked for like any other
    # for as long as the run lasts. What people want stays what it is, and what they ask for goes by
    # the shelf. So two buying rules no longer hear the same requests.
    on_the_wall: bool = False
    # The wall has places for the shoes a shop opened with and up to four in ten more. What does not
    # fit waits in the back, where only those get it who ask for it by name
    # (ml/docs/world/WALL-ROOM.md). Every range is an assumption. Off, a shop shows all it has. It
    # needs on_the_wall.
    wall_room: bool = False
    # A supplier has none of a size for weeks, and stops making some shoes for good
    # (ml/docs/world/SUPPLIER-STOCK.md). It refuses such an order within 5 days and says from when
    # there is more, and the owner goes by that. Fewer and fewer people want a shoe that is stopped.
    # Each supplier draws how often, the same in every store. Every range is an assumption and comes
    # from no real store. Off, a cancelled order says nothing about the next one, and every shoe can
    # be ordered for ever. It needs on_the_wall. Without buying nothing is refused, and people still
    # want a stopped shoe less.
    supplier_stock: bool = False
    # Some of those who bring a pair back want the size beside it (ml/docs/world/EXCHANGES.md). They
    # ask for it right after the refund, and get it if it is there. Each store draws how much of
    # what comes back is for the size, how much of that was too small, and how many ask for another
    # size and do not only take their money. Every range is an assumption and comes from no real
    # store. Off, every return is money back, and no size comes back more than another. It means
    # nothing in a store that takes nothing back. Two buying rules still meet the same shoppers.
    exchanges: bool = False
    # Some shoes run small and fewer run large, for good (ml/docs/world/RUNS-SMALL.md). Many of the
    # people who want one need the size beside their own. Most find out in the shop and ask for that
    # size. The others pay for their own, and most of them are back within two weeks. Each style
    # draws how many need it, and each store how many find out and how many come back. It changes
    # the size that somebody asks for and never which shoe or how many come, so two buying rules
    # still meet the same shoppers. Every number is an assumption and comes from no real store. Off,
    # a 9 is a 9 in every shoe. It needs no other setting and does less alone: without exchanges
    # whoever comes back only gets their money, and in a store that takes nothing back they keep
    # what does not fit.
    runs_small: bool = False
    # Each store keeps its records in its own way (record_habits.py): how often a delivery is typed
    # in wrong and by how much, how often and how long sales are late, how much stock vanishes, and
    # why. Every range is an assumption and comes from no real store. Off, all stores share one set
    # of numbers (troubles.py). It never gives a store an effect that is switched off below.
    record_habits: bool = False
    # Owners buy on credit: they also spend some weeks of the sales to come, as far as the suppliers
    # allow. A supplier that waits too long for its money wants cash on delivery, and then sends
    # nothing until it is paid (ml/docs/world/SUPPLIER-CREDIT.md). Every range is an assumption and
    # comes from no real store. Off, an owner only orders what the cash covers after all that is
    # owed and on order, so hardly a bill is ever late. It means nothing without buying.
    supplier_credit: bool = False
    # In some stores fewer people come from one day on, for months or for good: a big neighbour
    # leaves, a road is dug up, a brand sells direct (ml/docs/world/LASTING-LOSS.md). The records
    # do not say so. Every range is an assumption and comes from no real store. Off, every good or
    # bad stretch turns round by itself.
    lasting_loss: bool = False
    # A store also pays card fees, freight and perhaps a loan, and its rent goes up once a year
    # (ml/docs/world/OTHER-COSTS.md). All of it comes before the suppliers, as rent and wages do. It
    # means nothing without fixed_costs. Every range is an assumption and comes from no real
    # store. Off, whatever is left after goods, rent and wages stays in the bank.
    other_costs: bool = False
    # Whether the owner hears of some who did not get what they asked for (world/hears.py) and
    # orders by it. Some shops keep a notebook, which is then a table that a model may read. Off,
    # the owner knows sales and shelves and nothing of whom they lost.
    owner_hears: bool = False
    # Whether an adviser puts a short list before the owner in the evening, and what it knows:
    # "sales", "notes" (sales and the shop's notebook, which every such shop then keeps) or "all
    # requests", a diagnosis that no shop could give (world/adviser.py). None: there is none.
    adviser: str | None = None
    # Whether the owner does everything the adviser says, at once. For asking what the advice itself
    # is worth. No owner is like that.
    always_follows: bool = False
    # Whether most owners mark down for a reason: what is left of a season before it ends, and
    # everything at most twice a year (world/reasoned_sales.py). Off, sales fall by chance.
    reasoned_sales: bool = False
    # Those owners take a first cut of about 25 percent, then 45, then 65, a month or more apart,
    # half of them some weeks too late, and most clear the last odd pairs of a seasonal shoe in the
    # middle of its season (ml/docs/world/SALE-LADDER.md). Off, each step is 10 to 25 percent more
    # and odd pairs wait like the others. It needs reasoned_sales.
    sale_ladder: bool = False
    # Whether the rent and the staff of a shop that exists already fit what it keeps
    # (world/sound_shops.py). New openings stay as they are. With other_costs a loan is one that a
    # bank would have given, in every shop. Off, a shop can owe more than it could
    # ever earn from its first day on.
    sound_shops: bool = False
    # A shop that has been there for years begins the run with the stock such a shop has, 10 to 40
    # weeks of it (world/settled_stock.py). Off, some begin with three weeks of stock and with the
    # money for the rest in the bank, and miss half of what is asked for until it is bought. New
    # openings stay as they are. It needs catalog_habits, which draws the weeks.
    settled_stock: bool = False
    # An established shop knows what it sells. Its rent, staff, other bills and loan fit that, where
    # sound_shops goes by a third more. It holds 9 to 34 weeks of it, 17 in the middle, and a quiet
    # one has no more shoes than that is enough for (ml/docs/world/FITS-ITS-SALES.md). Off, the
    # weeks are of what people ask for, and a shop that sells 16 pairs a week can have 200 shoes in
    # every size. It needs settled_stock, shop_sizes and steady_start.
    fits_its_sales: bool = False
    # What else the owner of a shop that exists already goes by (ml/docs/world/ONE-PLAN.md): the
    # goods of a usual week, the money the shop begins with, what is left for their own pay, and
    # what the brands expect it to buy. Without it these are twice what such a shop sells, while
    # its stock, rent and staff fit. So it begins with money for a shop of twice its size, and the
    # owner takes home what is over. A new opening still goes by what its owner hoped.
    plans_by_sales: bool = False
    # A new opening hopes for sales too, and not for people who ask: its plan, its first stock, its
    # rent and its staff are by what such a shop sells (ml/docs/world/HOPES-IN-SALES.md). What its
    # owner hopes on top stays whole. Without it every new owner plans twice what anybody sells. It
    # needs new_openings and plans_by_sales, and no number in it is new.
    hopes_in_sales: bool = False
    # How much an owner means to hold, how many shoes the shop has for its kind, and how much spare
    # is kept of a size that sells are one person's (ml/docs/world/STOCKS-AS-MEANT.md). Off, they
    # are three dice, and after a year the stock hardly goes with what the owner means to hold. No
    # range and no number changes. It needs fits_its_sales and owner_habits.
    stocks_as_meant: bool = False
    # Whether the first day's stock of a shop that exists already lies where a year of sales has
    # shown that it sells (world/settled_mix.py), for the same money. Without it the sizes that
    # sell most begin with 6 weeks and those that hardly sell with 37, and the stock grows by a
    # third in the first nine months. A new opening is left alone. It needs fits_its_sales.
    settled_mix: bool = False
    # The owner's pay goes by what the shop's own books left in the last 91 days, and no longer by
    # the plan of the first day for the whole run (ml/docs/world/PAY-BY-BOOKS.md). Days that the
    # shop has not had yet go by the plan. Never more than the owner lives on. Who takes money as
    # it comes looks at no books. It needs owner_pay, and no number in it is new.
    pay_by_books: bool = False
    # An owner does not refill an all-year shoe that hardly sells, once what is there lasts longer
    # than 20 to 40 weeks of it, each with a line of their own (ml/docs/world/SLOW-SHOES.md). One in
    # five never looks. Off, the slowest shoe is kept full until a new one pushes it out. It needs
    # core_styles, which says what sells all year, and range_drops, by which it leaves in the end.
    slow_shoes: bool = False
    # An owner also goes by what a size sold in the year before the last weeks, as much as by 4 to
    # 12 weeks that they see, each owner their own (ml/docs/world/YEAR-MEMORY.md). Three in ten do
    # not. Off, every owner goes by the last two to eight weeks alone. It needs core_styles, which
    # says what sells all year.
    year_memory: bool = False
    # A shop's twelve months follow its place and its trade, and its owner has an opinion on them
    # (ml/docs/world/PLACE-YEAR.md). Off, two shops in three have a wave over the year whose best
    # day is any day, and which no owner ever hears of. It takes that wave away. It needs
    # store_calendar with conditions, and departments, which says how hard the winters are.
    place_year: bool = False
    # Most shops ask 2.2 to 2.5 times what their goods cost, and those that ask far less or far more
    # have a reason for it (ml/docs/world/PRICE-LEVELS.md). Off, any level from 1.6 to 3.2 is as
    # likely as any other, and nothing about the shop says why. It needs catalog_habits and
    # fixed_costs, for a shop that asks little lives by a cheap place or few staff.
    price_levels: bool = False
    # Some weeks after a season most owners let go of the seasonal shoes that did not sell well, and
    # what is left of them goes to a bulk buyer (ml/docs/world/SEASON-ENDS.md). Off, they stay until
    # something new takes their place. It needs core_styles, level_shelves and buying.
    season_ends: bool = False
    # Some of what an older shop has on the first day is last year's model already
    # (ml/docs/world/OLDER-RANGE.md). Off, its whole range is new that day, and the year after looks
    # like a loss. It needs carry_over, keeps_up and worn_range.
    older_range: bool = False
    # A shoe that went back to its brand leaves a place, and the next new shoe takes it
    # (ml/docs/world/FILLS-GAPS.md). Off, the owner drops another old shoe for the new one all the
    # same, so a shop that sends shoes back gets smaller every year. It needs brand_swaps,
    # range_drops and collections.
    fills_gaps: bool = False
    # A street has a past. What can take people from it or bring them happens at the same pace in
    # every year, before the first day too (ml/docs/world/OLD-STREET.md). Off, an older shop begins
    # with a street where nothing ever happened, and then loses people in its second year. It needs
    # lasting_loss, whose place it takes in every shop that is no new opening.
    old_street: bool = False
    # Shoppers forget a shoe that left the shop, and want one that is there (ml/docs/world/
    # MOVES-ON.md). Off, every shoe a shop ever had goes on having people who want it, so a shop
    # that changes its range loses more people every year. It needs on_the_wall.
    moves_on: bool = False
    # Goods for the cold wait for the first snow, which in some years is little or late
    # (ml/docs/world/WINTERS.md). Off, a mild winter takes some 15 of 100 from them. It needs
    # departments, which says which goods are for the cold and where.
    winters: bool = False
    # Whether as much comes back as to a shop with a door, 2 to 16%, within the shop's own window,
    # and mostly not worn (world/sound_returns.py). Off, a shop draws any share up to 40%.
    sound_returns: bool = False
    # Whether stock costs something to keep and to take in, fills a back room, and is not always
    # found (world/stock_costs.py). It is paid like rent and needs fixed_costs. Off, three times the
    # stock is free.
    stock_costs: bool = False
    # Some owners lay what the store earned beside what it owed every few weeks, and pay for fewer
    # hours of their staff after a loss (ml/docs/world/CUTS-HOURS.md). The hours come back once the
    # store could pay for them. Each store draws whether its owner looks, how often, how much one
    # step is and the least. The shop is open as long as before and nobody is served differently.
    # Every range is an assumption and comes from no real store. Off, a store owes the same wages
    # for ever. It is about the wages of fixed_costs and is refused without them. Two buying rules
    # then no longer pay the same wages.
    cuts_hours: bool = False
    # Whether an owner's belief in a new shoe is told against the average shoe of the range, and not
    # against the middle one (ml/docs/world/FAIR-BELIEFS.md). A buy that goes by what the store
    # sells goes by an average, and a few hits lift that far above the middle, so they counted
    # twice and an owner bought too much of nearly everything. A shoe that comes back was put right
    # already.
    # No number is drawn and none is assumed. It means nothing without the beliefs of
    # catalog_habits and is refused without them.
    fair_beliefs: bool = False
    # Owners whose shop runs out of money try to save it (ml/docs/world/RESCUES.md). Each looks at
    # the bank balance and the books every so often. When it is bad, some at once and some far too
    # late, they try a few things of a list of their own: a loan, a sale on everything, no new
    # shoes, old stock marked down, a smaller range, less for a season. One owner in five closes on
    # purpose when nothing helped. Every range is an assumption and comes from no real store. Off,
    # an owner goes on as before until the landlord or the staff have waited too long. It is about
    # the bills of fixed_costs and is refused without them. Two buying rules then no longer have
    # the same sales on everything.
    rescues: bool = False
    # An owner buys the number of boxes that comes nearest to what they expect to sell, and at least
    # one (ml/docs/world/NEAREST-BOX.md). For an everyday shoe they now and then still take the box
    # more. Both founders said so. How often is an assumption, and each owner draws it. It is about
    # first buys and what is bought for a season, and only where those follow what the store sells
    # (first_buys_by_sales, or level_shelves). A refill still goes up to a whole box. Off, every buy
    # goes up: 14 pairs expected and 12 in the box are 2 boxes.
    nearest_box: bool = False
    # Most owners sit down on a day and order everything from a brand at once
    # (ml/docs/world/ORDER-DAYS.md). Some have one evening for all brands, others one for each
    # brand, and a few order whenever they notice something. How often follows from the habit that
    # an owner has already, in whole weeks. What sells fast is looked at every week. A new shoe goes
    # on the brand's next order when it still comes in time. A simple buying_rule refills on days of
    # its own, and only the first buys then wait for that evening. Every range is an assumption and
    # comes from no real store. Off, each size of each shoe has an evening of its own.
    order_days: bool = False
    # Most brands send nothing below a certain sum, and some no new style below so many pairs of it
    # (ml/docs/world/SMALLEST-ORDER.md). An owner who needs less fills the order up with what sells
    # of that brand and will run out first, by the store's own records. When that is more than this
    # owner takes, the order waits for another evening, and a new style may never come. The brand
    # says what it wants, and how much more an owner takes is drawn for each. The founders named the
    # sums and the pairs, and the rest is an assumption. None comes from a real store. It needs no
    # other setting: every store has brands. It does most with order_days, because only what is
    # ordered on one evening is one order. An order that becomes a carton is not looked at again.
    # Off, a brand sends one pair of one size.
    smallest_order: bool = False
    # Brands raise their prices with a new season's list, once or twice a year
    # (ml/docs/world/PRICE-RISES.md). Some styles are then 3 to 7% dearer, to the shop and on its
    # tag, and nothing gets cheaper again. The store learns of it on the morning the list is good.
    # What is on its way keeps its old cost, and a shoe on sale keeps its tag until it is back at
    # the full price. It needs no other setting. Without an owner (buying) nobody orders or writes
    # a tag, and it does nothing. The founders named how much and how often, and the rest is an
    # assumption. None comes from a real store. Off, a style costs the same on every day of a run.
    price_rises: bool = False
    # Orders for a season go out 4 to 8 months ahead (ml/docs/world/SEASON-ORDERS.md). Most brands
    # take them only until a day of their own, for all their shops, and show their new styles
    # before it. The owner sends the order in on the last evenings, with what they know then, and
    # counts it against the money for stock only when its box is near. Nobody has more out ahead
    # than the shop sells in some weeks. Whoever missed the day buys near the season, as without
    # this. The founders named the months, and the rest is an assumption. None comes from a real
    # store. Which shoe has a season is drawn by core_styles, so it is refused without them. It
    # means nothing without buying, and a simple buying_rule knows no season. Off, all of that is
    # ordered a few weeks ahead.
    season_orders: bool = False
    # Who orders a seasonal hit again in its season goes by how large the hit is
    # (ml/docs/world/HITS-AGAIN.md): by how fast the shoe sells against its owner's own plan, all of
    # it from the store's records. Hardly anybody orders one again that sells by plan or slower, and
    # nearly everybody one that is gone in four weeks with twenty to go. A shoe that is gone in
    # every size after three pairs needs no other proof. Once an owner wants more of a shoe, they
    # want it for the rest of that season. The founders named three of the numbers, and the rest is
    # an assumption. None comes from a real store. Which shoe is seasonal, and how willing an owner
    # is, are drawn by core_styles, so it is refused without them. It means nothing without buying,
    # and a simple buying_rule knows no season. Off, one throw for each shoe decides, whatever the
    # size of the hit.
    hits_again: bool = False
    # An owner who buys for a season knows that more shoes on offer share the same shoppers
    # (ml/docs/world/SHARED-SHOPPERS.md): they set the sizes on offer then against those that sell
    # now. Four owners in five allow for a part of the difference, and one in five never thinks of
    # it. Both numbers are assumptions, and none comes from a real store. It needs core_styles. It
    # means nothing without buying, and a simple buying_rule knows no season. Off, every shoe of
    # the next season is bought as if it would sell as one does today.
    shared_shoppers: bool = False
    # A brand is often out of a seasonal shoe in its season (ml/docs/world/HITS-AGAIN.md). A refill
    # finds the full run, some sizes or none, and that is one answer for the season. The more wanted
    # the shoe truly is, the less is left, whatever this store sells or orders. The brand says it as
    # with supplier_stock, and names the day after the season. A first buy, a buy for the season and
    # an order ahead are made for the store, so they are never asked about. That a big hit is often
    # gone at the brand is a founder's answer. Every other number is an assumption, and none comes
    # from a real store. It needs core_styles, which says what is seasonal, and supplier_stock. It
    # means nothing without buying. Off, nearly every such refill comes.
    seasonal_sells_out: bool = False
    # What a store orders from a supplier on one evening travels together
    # (ml/docs/world/SHIPMENTS.md): in one box, and one later box for what was missing in it. Some
    # suppliers send a part of the sizes apart, and most bring nothing on a weekend. How often a
    # size is late stays with the supplier's habits, so it needs supplier_habits. What is ordered
    # in cartons travels as it did. Every range is an assumption and comes from no real store. Off,
    # each size on an order is late, early or cut in two by itself.
    one_shipment: bool = False
    # Brands are established, small or badly run (ml/docs/world/SUPPLIER-KINDS.md), and each is the
    # same for all its stores. The kind says how many of a brand's boxes are late, all causes
    # together, how many of those by more than two weeks, and how much never comes. That is shared
    # out to the causes as the brand's own habits have them, so it is refused without
    # supplier_habits. And a box is short as a whole, by one throw for the box, so it is refused
    # without one_shipment. A badly run brand stays as every brand is without this. A founder named
    # how many come on time, and the rest is an assumption. None comes from a real store. Off, half
    # of what is ordered comes after the day that was promised.
    supplier_kinds: bool = False
    # Now and then a brand changes for good (ml/docs/world/THREE-SMALL-RULES.md): from one day on
    # its boxes are late, short or never sent more often, or less often. It is so for every shop
    # that buys from it. Every range is an assumption and comes from no real store. It needs
    # supplier_kinds. Off, a brand delivers on its last day as on its first.
    brand_turns: bool = False
    # A brand that is liked makes more of the shoes that are wanted (the same paper). How much of it
    # goes with the brand is drawn for the run, and nothing at all is in the range, which is an
    # assumption. No shoe is wanted more or less by it. It needs catalog_habits. Off, the name of a
    # brand says nothing about how its shoes sell.
    brand_taste: bool = False
    # A brand shows two to four shoes for each place in a range, and the owner takes the one they
    # believe in most (ml/docs/world/LINE-SHEETS.md), in the opening range too. What they leave is
    # written down, and another run can take it instead (world_store). The number is an assumption.
    # It needs catalog_habits for the owner's eye, and demand_habits, which sets what people want
    # beside the range that the shop opens with. Off, a shop takes all that it is shown.
    line_sheets: bool = False
    # A shoe with few sizes left is noticed by fewer people, also by those whose size is there (the
    # same paper). In some shops it makes no difference. Every range is an assumption. It needs
    # on_the_wall. Off, each size that is left sells as it did before.
    broken_runs: bool = False
    # When a brand is in trouble, that begins and ends on days of its own and lasts 4 to 35 days
    # (ml/docs/world/BAD-SPELLS.md). Off, it lasts for whole fortnights that begin on the same days
    # for every brand. As often and for as much of the year either way. It needs supplier_habits.
    bad_spells: bool = False
    # Some shoes can be had from a second seller too (ml/docs/world/TWO-SELLERS.md). Some owners buy
    # more of a shoe there when it is cheaper, and most once the brand has said that it has none.
    # Who has which shoe and at what price is an assumption and comes from no real store. Off, a
    # shoe comes from its brand or not at all. It needs supplier_stock.
    two_sellers: bool = False
    # Most owners count the whole shop now and then, and between those they look into a few odd
    # sizes an evening, the oddest first (ml/docs/world/STOCK-COUNTS.md). Some do neither. And when
    # somebody asks for a size that the record has and the shelf has not, the staff often put that
    # right the same day. Every owner draws a way of their own, and every range is an assumption
    # and comes from no real store. Off, every size that has not sold for some weeks is counted,
    # again and again, so the record is right on nearly every day.
    stock_counts: bool = False
    # Somebody who breaks a pair takes it off the stock record and types in why, in most shops and
    # never every time (ml/docs/world/BROKEN-PAIRS.md). Off, a broken pair and a stolen one leave
    # the same trace: none, until a count. Every number is an assumption. It needs shrinkage.
    writes_off: bool = False
    # Whoever counts is paid for the hours, or is the owner of a shop without staff. One to three
    # sizes of a hundred are written down wrong, mostly by one pair. And one owner in three has the
    # fifth of the shoes that sells best counted once a week (ml/docs/world/COUNTS-ARE-WORK.md).
    # Every width is an assumption and comes from no real store. Refused without stock_counts, and
    # without staff_roster, which says what an hour costs.
    counts_are_work: bool = False
    # Now and then a pair is rung up as another size or colour of the same shoe
    # (ml/docs/world/WRONG-RINGS.md). The books then say that one was sold, at its price, and the
    # record of both is one unit off until somebody counts. Each store draws how often. In some it
    # never happens. Every range is an assumption and comes from no real store. Off, the till
    # always knows what went out of the door.
    wrong_rings: bool = False
    # Now and then a pair goes back into the box of the size beside it
    # (ml/docs/world/WRONG-BOXES.md). By its boxes the shop then has one pair less of the one and
    # one more of the other, and the till knows of neither until somebody counts. Each store draws
    # how often. In some it never happens, and with clothes less often. A shop that exists already
    # has done this since it last counted everything, so its record is wrong on the first day. What
    # is really there that day stays as it was drawn, and a new opening begins with a right record.
    # With owner_pay the money for empty shelves goes by the record, which is all an owner knows.
    # When a shop was counted last is the owner's habit of stock_counts, and which shops are new is
    # drawn by costs_of_sales, so it is refused without either. Every range is an assumption and
    # comes from no real store. Off, every pair is in its own box and every shop begins with a
    # record that is right.
    wrong_boxes: bool = False
    # No shop is made to sell less in a year than a real storefront needs, about 120,000 US dollars
    # (ml/docs/world/SHOP-LIMITS.md). A smaller one is drawn again as another shop with a number and
    # an id of its own, and every other shop is the one it is without the setting. Each run draws
    # its own line. Both founders named the middle of it, and the rest is an assumption. Only what
    # a shop is made to sell counts: one that later sells less, or goes broke, stays.
    smallest_shop: bool = False
    # The same at the other end: no shop is made to sell more than 3 to 5 million US dollars.
    largest_shop: bool = False
    # Owners live on their shop (ml/docs/world/OWNER-PAY.md). Most pay themselves a steady sum every
    # month once the bills are paid, some put what is over into more stock, and some take money
    # whenever they need it. What is over goes home once or twice a year. Three in four of the first
    # two kinds take neither while the store's own books show a loss over the last 91 days. And the
    # bank is as full on the first day as this owner likes it. That takes the place of the opening
    # cash, of the money for the shelves (level_shelves) and of that for rent and wages, but
    # suppliers still make up their packs by the older sum. What an owner takes is no cost of the
    # shop. Every range is an assumption and comes from no real store. Off, no owner is ever paid
    # and every cent stays in the shop. It goes by what the bills leave and is refused without
    # fixed_costs.
    owner_pay: bool = False
    # Most shops have a card or a credit line for when they are short
    # (ml/docs/world/CREDIT-LINE.md). A bill that is due and that the bank does not cover is paid
    # with it that evening, before the owner's savings and long before the loan of rescues. Its
    # limit is a quarter to one and a half months of all that the shop pays. What is open costs
    # interest once a month, what comes in pays it back first, and after one to two months in debt
    # the owner takes no more until all of it is paid back. Some owners count on it when they order,
    # and what is open is owed for the owner's pay. The store's books have what was taken, paid back
    # and billed. Who has a line, its limit and how the owner uses it are hidden. Every range is an
    # assumption and comes from no real store. Off, a shop has no such money. It goes by what the
    # owner plans to pay in a month, which is worked out for owner_pay, and is refused without it.
    credit_line: bool = False
    # Rent and staff are shares of what a shop sells, and no longer of what its owner hopes to keep
    # (ml/docs/world/COSTS-OF-SALES.md): rent mostly 5 to 12 of 100 dollars sold and staff 15 to 25,
    # which the founders named, with some shops outside. A shop that exists already pays a rent
    # that fits what a shop like it sells. The owner of a new opening signed for what they hope to
    # sell, and each run draws how many shops are new, 1 to 3 in 10. Only the rent and the wages
    # change, and all that comes after goes by the new ones: the money kept back in the bank, the
    # owner's pay and what an owner in trouble tries. Off, both are as fixed_costs drew them. It
    # changes the bills of fixed_costs and is refused without them.
    costs_of_sales: bool = False
    # What a shop that opens on the first day does not have yet (ml/docs/world/NEW-OPENINGS.md). To
    # a new opening 30 to 100 of 100 people come at first, and all of them after 90 to 540 days.
    # Its owner has half the eye for what these shoppers like, opens with their cushion alone in
    # the bank, mostly takes no pay for 60 to 365 days, and takes nothing home for a year. The
    # owner of a shop that exists already has seen how many come, so little of a wrong guess is
    # left. Every number is an assumption and comes from no real store. Which shops are new is
    # drawn by costs_of_sales, so it is refused without it. With smallest_shop or largest_shop, but
    # without shop_sizes, a few places get another shop: there the number of styles goes by the
    # owner's guess. Off, every shop has all of its shoppers on the first day.
    new_openings: bool = False
    # What kind of goods a seasonal style is: for the cold or for the warmth (ml/docs/rebuild). The
    # season of what a shop has on its first day is that of the trade and no longer any day of the
    # year. A warm autumn moves the season of all boots of a region and makes it a poorer one, a
    # cold week sells boots, and last year's seasonal goods are wanted less than this year's. The
    # owner knows the usual date and nothing of the weather to come. All of it is hidden. Every
    # number is an assumption unless goods.py names its source. Off, a season starts on any date
    # and sells the same every year. It is about seasonal styles, so it needs core_styles.
    goods: bool = False
    # What the tag says matters: at a higher price fewer people ask, at a lower one more, by one
    # price elasticity a shop. A shop as it was drawn has the shoppers its prices bring, so only a
    # style that is dear or cheap beside the shop's others is wanted less or more, and every later
    # change of a tag counts. A markdown moves shoppers in every shop then, not in some. Off, a
    # shop could triple every price and lose nobody.
    tag_price: bool = False
    # Shoppers know what a shoe costs in other shops (ml/docs/world/PRICE-ELSEWHERE.md). A shop that
    # is dearer than the trade can then be too dear, and one that is cheaper too cheap. Off, the
    # usual price is what the shop's own middle markup makes of the cost, so no shop is dear as a
    # whole. Every number is an assumption, and all of it is hidden. It needs tag_price.
    price_elsewhere: bool = False
    # A shoe that is not new any more is less range, and keeps nobody from asking for the others
    # (ml/docs/world/WORN-RANGE.md). Off, how many ask goes by the average wish over every shoe the
    # shop ever had, so each pair that nobody wants any more drives people off the new ones and
    # every shop sells less from year to year. Nothing is drawn for it. All of it is hidden. It
    # needs goods and demand_habits.
    worn_range: bool = False
    # Every tag times this, for asking "what if this shop were dearer?". Without tag_price nobody
    # minds.
    price_level: float = 1.0
    # Collections come when the trade delivers, the large ones in late February and late August, and
    # what they bring has the season of the trade (ml/docs/world/TRADES-CALENDAR.md). Off, they come
    # on any day of the year and a boot of December begins its season in December, every year. Every
    # date is an assumption. It needs goods and collections.
    trades_calendar: bool = False
    # What a style is, a boot or a running shoe, and what that does: the weeks before school, how
    # hard the winters of the place are, how much of a range is for the cold and how much the shop
    # minds the weather (ml/docs/world/DEPARTMENTS.md). All of it is hidden, and no table has what
    # the clerk typed yet. Every number is an assumption. It needs goods.
    departments: bool = False
    # Men's, women's and children's sizes, with half sizes and wide fits, each style in those of its
    # own run (ml/docs/world/SIZE-RUNS.md). Off, every style of a shop comes in one short list of
    # sizes. More sizes make a longer run: about half as long again for a shoe shop.
    size_runs: bool = False
    # The weather comes in spells and the shops of a region have good and bad weeks together
    # (place.py). Off, the weather is a new draw every three days and shops share nothing else.
    local_trade: bool = False
    # Good and bad times that last for years and that all shops of a run share, and what happens to
    # the town of each (economy.py, ml/docs/world/THE-STREET.md). In a slump fewer people come and
    # they mind prices more. Off, no year is better than another.
    economy: bool = False
    # Similar shops near by that open, close, sell out and hold sales, and large ones that draw
    # people to the street (neighbours.py, THE-STREET.md). Off, a shop is alone.
    neighbours: bool = False
    # Shorter Sundays and winter days, and an owner who comes late now and then (opening_hours.py,
    # THE-STREET.md). Off, a shop is open for the same hours on every day it opens.
    opening_hours: bool = False
    # Dates that everybody knows ahead (known_dates.py, THE-STREET.md): a tax holiday, the days
    # before Easter, the weeks in which refunds are paid, and a street fair. Off, none of them.
    known_dates: bool = False
    # A sale that can be seen from the street brings people in (sale_draws.py, SALE-DRAWS.md), and
    # some of them would have come later anyway. Off, a cut price moves only who is there.
    # It needs tag_price.
    sale_draws: bool = False
    # A brand that wants to be rid of a shoe offers it cheaply for a few days, in the sizes left
    # (supplier_offers.py, ml/docs/world/SUPPLIER-OFFERS.md). Off, no supplier ever offers anything.
    # It needs core_styles, which knows whose season is over.
    closeouts: bool = False
    # Who orders a season ahead gets a discount by the size of the booking, and longer to pay
    # (brand_deals.py, SUPPLIER-OFFERS.md). Off, a booking costs the list price. It needs
    # season_orders.
    booking_discount: bool = False
    # An owner asks a brand to swap what nobody buys, and a few brands take new goods back for a fee
    # (the same two). Off, there is no way back. It needs buying.
    brand_swaps: bool = False
    # The bills of every month that are neither rent nor staff: energy, insurance, phone, software,
    # the accountant, advertising (overheads.py, ml/docs/world/COSTS-OF-SALES.md). They come off the
    # wages, which held them. Off, there are none. It needs costs_of_sales.
    overheads: bool = False
    # Repairs that nobody planned for, and now and then a building that cannot be used for days
    # (mishaps.py, THE-STREET.md). What a usual year of it costs comes off the rent. Off, every bill
    # comes on a day that the owner knew. It is about bills and is refused without fixed_costs.
    mishaps: bool = False
    # The shop gets people (ml/docs/world/PEOPLE.md). Its wages buy hours, the hours become shifts,
    # and the owner works on the floor too. People are off sick and leave, and a new one comes weeks
    # later. The store's records have a table shifts: who was there, and when. With cuts_hours there
    # are fewer shifts when the owner pays for fewer hours. Alone it sells nothing more or less, for
    # everybody is still served at once. Which people the shop has is hidden, but for that table.
    # Every range is an assumption and comes from no real store. Off, staff are a wage bill. It goes
    # by the wages of fixed_costs and is refused without them.
    staff_roster: bool = False
    # Each person on the floor helps one shopper at a time (ml/docs/world/BUSY-FLOOR.md). Whoever
    # finds nobody free waits, and leaves without a word when their patience is over. When others
    # wait, whoever is helped hears less often of another size or a second thing. Who left is in the
    # hidden table not_served, and who helped the others in helped. Every range is an assumption and
    # comes from no real store. Off, everybody is served the moment they walk in. It needs
    # staff_roster.
    busy_floor: bool = False
    # Some sell better than others, and whoever is new begins below what they can do and learns
    # (ml/docs/world/ABLE-STAFF.md). A better seller wins more of the same shoppers, and speaks more
    # often of what else there is. More people come in who could be won than without it, so that
    # with a usual seller about as many buy. Whom nobody won is in not_served. Every range is an
    # assumption and comes from no real store. Off, all staff are alike. It needs busy_floor.
    able_staff: bool = False
    # A day with fewer hours on the floor than usual wins fewer of the same shoppers, also when
    # nobody has to wait (thin_floor.py, ml/docs/world/THIN-FLOOR.md). A usual day sells what it
    # sold. Every range leans on chains of clothing shops. Off, hours only matter to whoever finds
    # nobody free. It needs able_staff.
    thin_floor: bool = False
    # Somebody is paid for the hours that the owner cannot work, and for those of whoever opens the
    # door while the owner is away (the same paper). What a usual year has of them is in the wages.
    # Off, the owner works as many hours as it takes, for nothing. It needs staff_roster.
    paid_cover: bool = False
    # Somebody whose hours are cut by more than they can do without looks for another shop, and the
    # owner pays to show somebody new round (ml/docs/world/WORN-OUT.md). Off, nobody minds. It needs
    # staff_roster and paid_cover.
    steady_hours: bool = False
    # An owner who is on the floor for more hours than they can keep up serves worse, makes more
    # mistakes and falls ill more often, and then a stand-in is paid (the same paper). Off, a week
    # of 70 hours is like one of 30. It needs able_staff and paid_cover.
    tired_owner: bool = False
    # Wrong rings, wrong boxes, deliveries typed in wrong and sales keyed in late are likelier when
    # there is much to do for each person on the floor, and with able_staff with somebody new
    # (ml/docs/world/STRETCHED.md). How often they happen in a usual year stays what the shop drew.
    # Which of them there are at all is for the settings of each. Every range is an assumption and
    # comes from no real store. Off, a mistake is as likely on the fullest day as on the quietest.
    # It needs busy_floor.
    stretched_mistakes: bool = False
    # A box is unpacked in the time that shoppers leave free (ml/docs/world/BOXES-WAIT.md). Until
    # then it is in the building and not for sale. Some shops book it in when it lands, and the
    # others when they unpack it. When it landed is in the hidden table waiting_boxes. Every range
    # is an assumption and comes from no real store. Off, a box is on the shelf before the first
    # shopper of the day. It needs busy_floor.
    boxes_wait: bool = False
    # The owner has only so many minutes in an evening, fewer after a long day on the floor and none
    # on a day away (ml/docs/world/OWNER-EVENINGS.md). Looking at the stock, ordering, checking and
    # paying bills, changing tags and counting odd sizes each take some of them, and what does not
    # fit waits. So a bill can be late that there was money for. What there was time for is in the
    # hidden table owner_evenings. Every range is an assumption and comes from no real store. Off,
    # the owner gets to everything, every evening. It goes by the owner's hours on the floor and is
    # refused without staff_roster.
    owner_evenings: bool = False
    # The owner also looks at the list, orders and does the bills in the shop while no shopper needs
    # anybody (ml/docs/world/OWNER-EVENINGS.md). A full day leaves less of that, and so do fewer
    # people on the floor. The range is an assumption. Off, all of it waits for the evening. It
    # needs owner_evenings and busy_floor.
    quiet_hours: bool = False
    # When the money does not cover everybody, most owners pay rent, wages and the one or two brands
    # they live on, and the small suppliers wait for some weeks (ml/docs/world/PAYS-FIRST.md). One
    # in five pays the oldest bill first, as without it. A large brand loses its patience sooner
    # than a small one, and whoever has lost it keeps the boxes that are ready to go until it is
    # paid. Every width is an assumption and comes from no real store. Refused without
    # supplier_credit, for nobody else waits for money.
    pays_first: bool = False
    # A supplier that has waited for months ends it: it gives no credit again, and lets the money
    # go, sends a collector or goes to court (ml/docs/world/ENDS-IT.md). On the day of the court
    # the money is taken before anything else, and a shop that does not have it closes for good.
    # Every number is an assumption. Refused without supplier_credit, and without fixed_costs, for
    # without rent no shop ever closes.
    supplier_ends_it: bool = False
    # An experiment and no habit of shops (markdown_coin.py, ml/docs/world/MARKDOWN-COIN.md): a coin
    # decides which shoes get their first markdown, and the others keep their price for 13 weeks.
    # Without it nobody can tell what a markdown does from what the owner saw in the shoe. It means
    # nothing without buying or without markdowns.
    markdown_coin: bool = False
    # About 2 in 100 owners of older shops a year retire or fall ill, and their shop closes with
    # money in the bank (ml/docs/world/OWNER-LEAVES.md). Who retires holds a last sale of 6 to 17
    # weeks. Refused without rescues, which closes a shop on purpose, and without costs_of_sales,
    # which says which shop is new.
    owner_leaves: bool = False
    # A seasonal shoe that is left over is last year's model when its season comes back
    # (ml/docs/world/CARRY-OVER.md): it is wanted a part of what it was the season before, and less
    # again the year after. Each item draws its part, so a classic comes back nearly as it was and
    # the colour of a year hardly at all. Core shoes lose nothing, and a fad fades by itself as
    # before. The owner has a rule of thumb about last year's shoes when they buy for a season, and
    # not the truth. Nobody has measured it for shoes. Off, every season is like the first, but for
    # what goods takes for age. With both, an item has the larger of the two losses and never both.
    # Which shoe has a season is drawn by core_styles, so it is refused without them.
    carry_over: bool = False
    # Some core shoes that a collection brings are the next version of one that the shop has, from
    # the same brand (ml/docs/world/CARRY-OVER.md). The old one is wanted much less from that day
    # on, and nobody tells the owner. Nobody has measured it for shoe shops. Off, a core shoe goes
    # on until its supplier stops it. It needs core_styles, and the new styles of collections.
    next_versions: bool = False
    # The opening units times this, rounded. 0 empties the store. It is for asking "what if the
    # same shoppers had met another stock?", so it changes nothing but the opening units.
    stock_multiplier: float = 1.0
    # With stock_multiplier: the shop paid for the stock it has. What is more than the stock as it
    # was drawn comes out of the opening cash at cost, and what is less stays in the bank. So two
    # runs of one shop begin with the same wealth, in goods or in money, and a deeper stock is no
    # gift. The bank can begin below nothing: that shop could not have bought so much. Off, the
    # opening cash is the same whatever stock_multiplier says, which is what the reality audit
    # found ("stock is free"). It does nothing at a stock_multiplier of 1 or without an owner.
    stock_is_bought: bool = False
    # Whether the store has an owner at work. Without one nothing is ever ordered, delivered,
    # counted, billed or discounted, and the settings from here to supplier_bills mean nothing.
    buying: bool = True
    # Who decides how much to reorder of what already sells. "owner": the world's own policy.
    # "last_month" and "weeks_of_stock": a simple rule (assembly_buying_rules.py). First buys,
    # counts and markdowns stay the world's under all three.
    buying_rule: str = "owner"
    markdowns: bool = True  # lower prices for stock that does not sell
    campaigns: bool = True  # offers for a few days, for the whole store or a part of it
    # The owner works out how fast something sells from the days it was in stock, and not from
    # all 28 days. Otherwise what sells out looks slow, and too little of it is ordered.
    stock_aware_buying: bool = True
    # The owner keeps more of what sells: a longer wait to plan for, a few units extra and a
    # review at least once a week (ml/docs/world/BUYING.md). Off, the older and leaner rule.
    adaptive_buying: bool = True
    # The owner plans for the wait it has seen from a supplier so far, and not for the promised
    # wait with a fixed allowance on top. Only the adaptive rule looks at this. With
    # adaptive_buying off it changes nothing.
    seen_wait_buying: bool = True
    # The wait the owner plans for is never shorter than the promise with the fixed allowance on
    # top, also when the boxes seen so far came on time. Off, the promise itself is the least.
    # It only matters together with the two settings above.
    wait_floor: bool = True
    # The first buy of a launch starts with the least the supplier sells of each size, and more
    # packs follow with the money that is left. Off, each size is bought in full or not at all,
    # so an owner with too little for the full amount never starts. An assumption about owners.
    flexible_launch: bool = False
    # When the free money does not cover a whole refill, the owner orders the part it does cover,
    # in whole packs. Off, nothing of that refill is ordered. An assumption about owners. The
    # simple rules in buying_rule decide about refills themselves, and theirs stay as they are.
    partial_refills: bool = False
    # An item that has a recorded sale counts as one that sells. This is a correction. Off, an
    # item whose last sale was on its launch day counts as never sold, and four weeks later it
    # is not ordered again.
    sold_is_established: bool = False
    # Suppliers split their packs for a small shop, so it never has to buy more of one size at a
    # time than suits its opening stock and its cash. Off, packs are 1, 6 or 12 for everyone.
    split_packs: bool = True
    # INTERIM: no store opens with less money than two units of every size in its catalog cost:
    # one for the shelf and one on the way. The world's opening cash is a share of the opening
    # stock, and a very small shop opens with so little stock that it could never afford to fill
    # its range. Off, the world's rule alone.
    cash_for_range: bool = False
    # The owner may buy all sizes of a style and colour in the supplier's mixed-size cartons
    # (ml/docs/world/SUPPLIERS.md), when that costs no more than the orders for two or more of
    # the sizes that they replace. Off, every order is for one size.
    cartons: bool = False
    # Suppliers send a bill of their own with each delivery, and now and then it is too high
    # (ml/docs/world/COMMITMENTS.md). The owner pays the part that is right, and the supplier may
    # give a credit for the rest. With supplier_habits a bill can also be too low, and a credit can
    # be for a part of the mistake. Off, every bill is for what came at the price agreed.
    supplier_bills: bool = False
    # The owner lays each of those bills beside the units that someone typed in, and pays by that.
    # What a bill asks above the record is held back. If the supplier was right, the rest is paid
    # later and the item is counted. Off, the owner always pays for what really came, also when
    # the record says something else. Without supplier_bills it means nothing.
    pays_by_record: bool = False
    # What goes wrong. None of the four needs an owner, but without one nothing is delivered.
    returns: bool = True  # shoppers bring items back and get their money back
    shrinkage: bool = True  # units vanish from the shelf without a record: theft and damage
    receipt_errors: bool = True  # now and then a delivery is typed into the stock system wrong
    late_entries: bool = True  # now and then the last sales of a day are keyed in the next one
    # Each store gets a rule of its own for each of the four (ml/docs/world/MECHANISMS.md), so
    # that not every store has all of them. One that is off above stays off in every store.
    store_operation_rules: bool = False

    def __post_init__(self) -> None:
        # These two build on others that are refused further down, and say first what they miss.
        if self.sale_ladder and not (self.reasoned_sales and self.core_styles):
            raise ValueError(
                "sale_ladder is about owners who mark down for a reason. It needs reasoned_sales "
                "and core_styles"
            )
        if self.settled_mix and not (
            self.fits_its_sales
            and self.core_styles
            and self.catalog_habits
            and self.settled_stock
            and self.store_range
            and self.shop_sizes
            and self.collections
            and self.steady_start
        ):
            raise ValueError(
                "settled_mix is about a shop that knows what it sells. It needs core_styles, "
                "fits_its_sales and all that this needs"
            )
        if self.slow_shoes and not (self.core_styles and self.range_drops):
            raise ValueError(
                "slow_shoes is about all-year shoes that run out of sizes and leave. It needs "
                "core_styles and range_drops"
            )
        if self.year_memory and not self.core_styles:
            raise ValueError(
                "year_memory is about all-year shoes and what they sold a year ago. It needs "
                "core_styles"
            )
        if self.stocks_as_meant and not (
            self.fits_its_sales
            and self.owner_habits
            and self.catalog_habits
            and self.settled_stock
            and self.store_range
            and self.shop_sizes
            and self.collections
            and self.steady_start
        ):
            raise ValueError(
                "stocks_as_meant is about what an owner does with the stock they mean to hold. It "
                "needs owner_habits, and fits_its_sales with all that it needs"
            )
        if self.hopes_in_sales and not (
            self.new_openings
            and self.costs_of_sales
            and self.fixed_costs
            and self.plans_by_sales
            and self.fits_its_sales
            and self.catalog_habits
            and self.settled_stock
            and self.store_range
            and self.shop_sizes
            and self.collections
            and self.steady_start
        ):
            raise ValueError(
                "hopes_in_sales is about a new opening in a world where the others plan by sales. "
                "It needs new_openings and plans_by_sales with all that these need"
            )
        if self.plans_by_sales and not (
            self.fits_its_sales
            and self.catalog_habits
            and self.settled_stock
            and self.store_range
            and self.shop_sizes
            and self.collections
            and self.steady_start
        ):
            raise ValueError(
                "plans_by_sales is about the plans of a shop whose stock and rent fit what it "
                "sells already. It needs fits_its_sales and all that this needs"
            )
        if self.fits_its_sales and not (
            self.catalog_habits
            and self.settled_stock
            and self.store_range
            and self.shop_sizes
            and self.collections
            and self.steady_start
        ):
            raise ValueError(
                "fits_its_sales is about a range that is as large as the stock is enough for. It "
                "needs settled_stock with catalog_habits, shop_sizes with store_range, and "
                "steady_start with collections"
            )
        if not math.isfinite(self.stock_multiplier) or self.stock_multiplier < 0:
            raise ValueError(f"The stock multiplier cannot be {self.stock_multiplier}")
        if self.buying_rule not in BUYING_RULES:
            raise ValueError(
                f"There is no buying rule called {self.buying_rule!r}. "
                f"There are: {', '.join(BUYING_RULES)}"
            )
        share = self.markdown_response_share
        if share is not None and (type(share) not in (int, float) or not 0 <= share <= 1):
            raise ValueError(f"A share of stores goes from 0 to 1, so it cannot be {share}")
        if self.season_ends and not (
            self.buying
            and self.core_styles
            and self.level_shelves
            and self.range_drops
            and self.catalog_habits
        ):
            raise ValueError(
                "season_ends is about what is left of a season. It needs buying, core_styles, "
                "and level_shelves with range_drops and catalog_habits"
            )
        if self.level_shelves and not (self.range_drops and self.catalog_habits):
            raise ValueError(
                "level_shelves is about what owners drop, and what they think they will sell. It "
                "needs range_drops and catalog_habits"
            )
        if not math.isfinite(self.price_level) or self.price_level <= 0:
            raise ValueError(f"The price level cannot be {self.price_level}")
        if self.older_range and not (
            self.carry_over
            and self.keeps_up
            and self.worn_range
            and self.collections
            and self.core_styles
            and self.demand_habits
            and self.goods
        ):
            raise ValueError(
                "older_range is about last year's shoes on the first day. It needs carry_over, "
                "keeps_up and worn_range"
            )
        if self.sale_draws and not self.tag_price:
            raise ValueError("sale_draws is about shoppers who mind a price. It needs tag_price")
        if self.price_elsewhere and not self.tag_price:
            raise ValueError(
                "price_elsewhere is about shoppers who mind a price. It needs tag_price"
            )
        if self.writes_off and not self.shrinkage:
            raise ValueError("writes_off is about pairs that break in the shop. It needs shrinkage")
        if self.worn_range and not (self.goods and self.core_styles and self.demand_habits):
            raise ValueError(
                "worn_range is about what an old shoe is worth to the range. It needs goods with "
                "core_styles, which age it, and demand_habits, with the pull of the range"
            )
        if self.trades_calendar and not (self.goods and self.core_styles and self.collections):
            raise ValueError(
                "trades_calendar is about when new seasonal goods come. It needs goods, with "
                "core_styles, and the new styles of collections"
            )
        if self.fills_gaps and not (self.brand_swaps and self.range_drops and self.collections):
            raise ValueError(
                "fills_gaps is about the places of shoes that went back. It needs brand_swaps, "
                "range_drops and collections"
            )
        if self.old_street and not self.lasting_loss:
            raise ValueError(
                "old_street is about when people are lost to a street for good. It needs "
                "lasting_loss"
            )
        if self.moves_on and not self.on_the_wall:
            raise ValueError(
                "moves_on is about shoes that are not on the wall any more. It needs on_the_wall"
            )
        if self.price_levels and not (self.catalog_habits and self.fixed_costs):
            raise ValueError(
                "price_levels is about what a shop asks for its goods and what it lives by. It "
                "needs catalog_habits and fixed_costs"
            )
        kinds = self.departments and self.goods and self.core_styles
        if self.place_year and not (self.store_calendar and self.conditions and kinds):
            raise ValueError(
                "place_year is about the months of a shop's own calendar, by how hard winters are "
                "there. It needs store_calendar with conditions, and departments, goods and "
                "core_styles"
            )
        if self.winters and not kinds:
            raise ValueError(
                "winters is about goods for the cold. It needs departments, goods and core_styles"
            )
        if self.departments and not (self.goods and self.core_styles):
            raise ValueError(
                "departments is about what each style is, and that goes by what it is for. It "
                "needs goods, with core_styles"
            )
        if self.goods and not self.core_styles:
            raise ValueError(
                "goods is about what seasonal styles are for, and without core_styles no style is "
                "seasonal. It needs core_styles"
            )
        if self.local_trade and not self.conditions:
            raise ValueError("local_trade is about the weather. It needs conditions")
        if self.adviser and self.adviser not in KNOWS:
            raise ValueError(f"no adviser knows {self.adviser!r}. There is: {', '.join(KNOWS)}")
        if self.adviser not in (None, "sales") and not self.owner_hears:
            raise ValueError(
                "an adviser that knows requests has to be told of them. It needs owner_hears"
            )
        if self.reasoned_sales and not self.core_styles:
            raise ValueError(
                "reasoned_sales is about clearing a season before it ends. It needs core_styles"
            )
        if self.closeouts and not (self.buying and self.core_styles):
            raise ValueError(
                "closeouts is about shoes whose season is over. It needs buying and core_styles"
            )
        if self.overheads and not (self.fixed_costs and self.costs_of_sales):
            raise ValueError(
                "overheads is about bills that go by what a shop usually sells. It needs "
                "costs_of_sales, and that needs fixed_costs"
            )
        if self.mishaps and not self.fixed_costs:
            raise ValueError(
                "mishaps is about bills that nobody planned for, and without fixed_costs there "
                "is no rent that they are a part of"
            )
        if self.settled_stock and not self.catalog_habits:
            raise ValueError(
                "settled_stock is about the weeks of stock a shop begins with, and without "
                "catalog_habits no shop draws them"
            )
        if self.sound_shops and not (self.fixed_costs and self.costs_of_sales):
            raise ValueError(
                "sound_shops is about rent and staff as shares of what a shop sells. It needs "
                "costs_of_sales"
            )
        if self.stock_costs and not self.fixed_costs:
            raise ValueError(
                "stock_costs is about a bill that comes with the rent, and without fixed_costs a "
                "store has no such bills. It needs fixed_costs"
            )
        if self.steady_start and not self.collections:
            raise ValueError(
                "steady_start is about a range that is on the shelf from the first day, and "
                "without collections nothing would ever be new after it. It needs collections"
            )
        if self.keeps_up and not (self.collections and self.core_styles and self.carry_over):
            raise ValueError(
                "keeps_up is about how much new a shop takes in for what wears out. It needs "
                "collections, core_styles and carry_over"
            )
        if self.carry_over and not self.core_styles:
            raise ValueError(
                "carry_over is about seasonal shoes whose season comes back, and without "
                "core_styles no shoe has one. It needs core_styles"
            )
        if self.next_versions and not (self.core_styles and self.collections):
            raise ValueError(
                "next_versions is about new shoes that take the place of core ones. It needs "
                "core_styles, and the new shoes of collections"
            )
        if self.seasonal_sells_out and not (
            self.core_styles and self.supplier_stock and self.on_the_wall
        ):
            raise ValueError(
                "seasonal_sells_out is about what a brand still has of a seasonal shoe, and how it "
                "says that it has none. It needs core_styles and supplier_stock, and that needs "
                "on_the_wall"
            )
        if self.two_sellers and not (self.supplier_stock and self.on_the_wall):
            raise ValueError(
                "two_sellers is about where an owner goes when the brand has none, and without "
                "supplier_stock it always has some. It needs supplier_stock, and that needs "
                "on_the_wall"
            )
        if self.wall_room and not self.on_the_wall:
            raise ValueError(
                "wall_room is about shoes that shoppers do not see, and without on_the_wall they "
                "ask for all of them. It needs on_the_wall"
            )
        if self.supplier_stock and not self.on_the_wall:
            raise ValueError(
                "supplier_stock is about shoes that are gone for good, and without on_the_wall "
                "people go on asking for those for ever. It needs on_the_wall"
            )
        if self.cuts_hours and not self.fixed_costs:
            raise ValueError(
                "cuts_hours is about the wages a store owes, and without them there is nothing to "
                "cut. It needs fixed_costs"
            )
        if self.owner_leaves and not (self.rescues and self.costs_of_sales and self.fixed_costs):
            raise ValueError(
                "owner_leaves is about owners of older shops who close on purpose. It needs "
                "rescues, which knows a last sale, and costs_of_sales, which draws the new shops. "
                "Both need fixed_costs"
            )
        if self.rescues and not self.fixed_costs:
            raise ValueError(
                "rescues is about what an owner does when the money for the bills runs out, and "
                "without rent and wages it hardly ever does. It needs fixed_costs"
            )
        if self.credit_line and not (self.owner_pay and self.fixed_costs):
            raise ValueError(
                "credit_line is about bills that the bank does not cover, and its limit goes by "
                "all that the owner plans to pay in a month. It needs owner_pay, and that needs "
                "fixed_costs"
            )
        if self.pay_by_books and not (self.fixed_costs and self.owner_pay):
            raise ValueError(
                "pay_by_books is about the pay that owners take. It needs owner_pay with "
                "fixed_costs"
            )
        if self.owner_pay and not self.fixed_costs:
            raise ValueError(
                "owner_pay is about what an owner takes home once rent and wages are paid, and "
                "without those a shop can pay anybody anything. It needs fixed_costs"
            )
        if self.wrong_boxes and not (
            self.stock_counts and self.costs_of_sales and self.fixed_costs
        ):
            raise ValueError(
                "wrong_boxes is about what has gone wrong in a shop since it was counted last, and "
                "a new opening has no such time. It needs stock_counts for the first and "
                "costs_of_sales, with fixed_costs, for the second"
            )
        # What builds on another comes first, so each says for itself what is missing.
        on_the_floor = ("fixed_costs", "staff_roster", "busy_floor")
        for name, what, needs in (
            (
                "quiet_hours",
                "what an owner gets done while no shopper needs them",
                (*on_the_floor, "owner_evenings"),
            ),
            ("steady_hours", "people whose hours are cut", (*on_the_floor[:2], "paid_cover")),
            (
                "tired_owner",
                "how somebody serves after many hours",
                (*on_the_floor, "able_staff", "paid_cover"),
            ),
            ("thin_floor", "how many shoppers are won over", (*on_the_floor, "able_staff")),
            ("able_staff", "how well somebody helps a shopper", on_the_floor),
            ("paid_cover", "the hours that nobody is there for", on_the_floor[:2]),
            ("stretched_mistakes", "mistakes when everybody has much to do", on_the_floor),
            ("boxes_wait", "boxes that wait until no shopper needs help", on_the_floor),
            ("busy_floor", "shoppers who wait for somebody", on_the_floor[:2]),
            ("owner_evenings", "what is left of a day in the shop", on_the_floor[:2]),
            ("counts_are_work", "what a count costs", ("stock_counts", *on_the_floor[:2])),
            ("staff_roster", "the people that the wages of a shop pay for", on_the_floor[:1]),
        ):
            missing = [other for other in needs if not getattr(self, other)]
            if getattr(self, name) and missing:
                raise ValueError(
                    f"{name} is about {what}, and there is nothing to go by without "
                    f"{' and '.join(missing)}. It needs {', '.join(needs)}"
                )
        if self.new_openings and not (self.costs_of_sales and self.fixed_costs):
            raise ValueError(
                "new_openings is about what a new shop does not have yet, and which shops are new "
                "is drawn with their rent. It needs costs_of_sales, and that needs fixed_costs"
            )
        if self.costs_of_sales and not self.fixed_costs:
            raise ValueError(
                "costs_of_sales is about how large the rent and the wages are, and without them "
                "there is nothing to make larger or smaller. It needs fixed_costs"
            )
        if self.fair_beliefs and not self.catalog_habits:
            raise ValueError(
                "fair_beliefs is about what an owner believes of a shoe before it has sold, and "
                "without catalog_habits no owner believes anything. It needs catalog_habits"
            )
        if self.booking_discount and not (self.buying and self.season_orders and self.core_styles):
            raise ValueError(
                "booking_discount is about orders months ahead. It needs buying, core_styles and "
                "season_orders"
            )
        if self.brand_swaps and not self.buying:
            raise ValueError("brand_swaps is about what an owner bought. It needs buying")
        if self.season_orders and not self.core_styles:
            raise ValueError(
                "season_orders is about what is bought for a season, months ahead, and without "
                "core_styles no shoe has one. It needs core_styles"
            )
        if self.shared_shoppers and not self.core_styles:
            raise ValueError(
                "shared_shoppers is about what an owner buys for a season, and without core_styles "
                "no shoe is seasonal. It needs core_styles"
            )
        if self.hits_again and not self.core_styles:
            raise ValueError(
                "hits_again is about seasonal shoes that sell faster than planned, and without "
                "core_styles no shoe is seasonal. It needs core_styles"
            )
        if self.supplier_ends_it and not (self.supplier_credit and self.fixed_costs):
            raise ValueError(
                "supplier_ends_it is about suppliers who have waited for their money for months, "
                "and about shops that close over it. It needs supplier_credit and fixed_costs"
            )
        if self.pays_first and not self.supplier_credit:
            raise ValueError(
                "pays_first is about suppliers who wait for their money, and without "
                "supplier_credit none of them ever loses patience. It needs supplier_credit"
            )
        if self.brand_turns and not (
            self.supplier_kinds and self.supplier_habits and self.one_shipment
        ):
            raise ValueError(
                "brand_turns is about how often a brand is late or short, from one day on. It "
                "needs supplier_kinds, with supplier_habits and one_shipment"
            )
        if self.supplier_kinds and not (self.supplier_habits and self.one_shipment):
            raise ValueError(
                "supplier_kinds is about how late a supplier's boxes are, all causes together, and "
                "how many of them are short. It needs supplier_habits and one_shipment"
            )
        if self.brand_taste and not self.catalog_habits:
            raise ValueError(
                "brand_taste is about which of a store's brands makes which shoe. It needs "
                "catalog_habits"
            )
        if self.line_sheets and not (self.catalog_habits and self.demand_habits):
            raise ValueError(
                "line_sheets is about what an owner believes in, and how much more people want it. "
                "It needs catalog_habits and demand_habits"
            )
        if self.broken_runs and not self.on_the_wall:
            raise ValueError(
                "broken_runs is about shoes that shoppers pass over, and without on_the_wall they "
                "ask for all of them. It needs on_the_wall"
            )
        if self.bad_spells and not self.supplier_habits:
            raise ValueError(
                "bad_spells is about when a brand's trouble begins and ends, and how much of it "
                "there is stays with its habits. It needs supplier_habits"
            )
        if self.one_shipment and not self.supplier_habits:
            raise ValueError(
                "one_shipment is about how a supplier sends what it was going to send, and how "
                "late that is stays with its habits. It needs supplier_habits"
            )
        if self.store_range and self.styles is not None:
            raise ValueError(
                "store_range draws a number of styles for each store, so it cannot go with "
                f"{self.styles} styles for every store. Leave one of the two out"
            )


# INTERIM, an assumption from no real store: with cash_for_range a store can pay for this many
# units of every size it carries on the day it opens.
CASH_UNITS_OF_EACH_SIZE = 2

# The expected requests a week that low_traffic_floor lifts a store to, drawn per store. An
# assumption that comes from no real store.
LOW_FLOOR_REQUESTS = (4, 6)


def _profile(seed: int, index: int, options: WorldOptions) -> Store:
    floor = {"floor_requests": LOW_FLOOR_REQUESTS} if options.low_traffic_floor else {}
    shop = business(
        seed,
        index,
        traffic_floor=options.traffic_floor,
        flat_weekends_27=options.flat_weekends_27,
        **floor,
    )
    return with_size_runs(seed, shop) if options.size_runs else shop


def _range_draw(options: WorldOptions) -> Callable[..., RangeDraw]:
    """How a store of this run gets its number of styles."""
    if not options.store_range:
        return usual_range
    return sized_range if options.shop_sizes else drawn_range


def _range_settings(
    seed: int,
    index: int,
    store: Store,
    options: WorldOptions,
    habits: CatalogHabits | None,
) -> dict[str, object]:
    """What the store's range was set from, and which limits moved the store.

    The variety gate asks for it (ml/docs/realism/GATE.md). It is hidden truth, for the manifest
    only. Nothing when both settings are off, so that the manifest is the one it always was.
    """
    if not (options.store_range or options.low_traffic_floor):
        return {}
    own: dict[str, object] = {} if habits is None else {"habits": habits}
    if options.size_runs and options.store_range and options.shop_sizes:
        own["own_sizes"] = True
    if options.fits_its_sales:
        own["fits_sales"] = True
    if options.stocks_as_meant:
        own["place"] = _place(seed, store, options)
    draw = _range_draw(options)(seed, store, **own)
    drawn_visits = business(seed, index, traffic_floor=False).weekly_visits
    settings: dict[str, object] = {
        "limits": {
            # A number of styles given for every store has no limits.
            "styles": options.styles is None and draw.moved,
            "traffic_floor": store.weekly_visits != drawn_visits,
        },
        "weekly_requests": draw.weekly_requests,
    }
    if options.store_range:
        settings["range"] = {"factor": draw.factor, "wanted": draw.wanted}
        if draw.shop is not None:
            settings["range"]["shop"] = draw.shop
    return settings


def _way_to_keep_up(seed: int, store_id: str) -> KeepsUp:
    """How much of what wears out this shop replaces, with keeps_up."""
    return keeps_up(seed, store_id, core_rule(seed, store_id), carry_rule(seed, store_id))


def _renews(seed: int, store_id: str, options: WorldOptions) -> CollectionRule:
    """How often new styles come to this shop, and how many."""
    if options.keeps_up:
        return _way_to_keep_up(seed, store_id).rule
    return collection_rule(seed, store_id)


def _collections_settings(
    seed: int, store: Store, coming: Sequence[Variant], options: WorldOptions
) -> dict[str, object]:
    """The store's habit and what the run lists because of it. Hidden truth, manifest only.

    coming is what comes after the opening range. A day of arrival after the run's last day is that
    of a collection of which the store has heard by then.
    """
    way = _way_to_keep_up(seed, store.store_id) if options.keeps_up else None
    kept = {} if way is None else {"wears_out": way.wears_out, "replaces": way.replaces}
    return kept | {
        "rule": asdict(_renews(seed, store.store_id, options)),
        "arrival_days": [day.isoformat() for day in sorted({row.launch for row in coming})],
        "styles_added": len({row.style_id for row in coming}),
    }


def _catalog_settings(habits: CatalogHabits) -> dict[str, object]:
    """The store's catalog habits as plain lists and numbers. Hidden truth, manifest only."""
    settings = {
        name: list(value) if isinstance(value, tuple) else value
        for name, value in asdict(habits).items()
    }
    settings["suppliers"] = [list(supplier) for supplier in habits.suppliers or ()]
    return settings


def _stock_settings(
    seed: int, stock_of: Mapping[str, SupplierStock], rows: Sequence[Variant], last_day: date
) -> dict[str, object]:
    """What each supplier drew, and the shoes it stops during the run. Hidden truth, manifest only.

    No store is told of a day before a supplier says it, and of most shoes it never hears.
    """
    stops = {
        (row.style_id, row.color): stops_on(seed, stock_of[row.supplier_id], row) for row in rows
    }
    return {
        "suppliers": {name: asdict(rule) for name, rule in stock_of.items()},
        "stopped": [
            [style, color, day.isoformat()]
            for (style, color), day in sorted(stops.items())
            if day is not None and day <= last_day
        ],
    }


def _demand_habits(seed: int, store: Store, options: WorldOptions) -> DemandHabits:
    """The store's own demand habits, or what every store has without them."""
    habits = demand_habits(seed, store.store_id) if options.demand_habits else USUAL_DEMAND
    return return_rule(seed, store.store_id).habits(habits) if options.sound_returns else habits


@lru_cache(maxsize=256)
def _calendar(seed: int, store: Store, options: WorldOptions) -> StoreCalendar:
    """The store's own calendar, or the one every store has without it."""
    if not (options.store_calendar and options.conditions):
        return USUAL_CALENDAR
    rules = _traffic_rules(seed, store, options)
    # The traffic rules make every day alike in some stores. The calendar has to know that, or the
    # week of such a store with a day off would not add up.
    seen = store if rules is None or rules.weekly else replace(store, weekend_weight=1.0)
    year = None
    if options.place_year:
        year = place_year(seed, store, climate(seed, store).winter)
    return store_calendar(seed, seen, year)


def _conditions(seed: int, store: Store, day: date, options: WorldOptions) -> Conditions:
    """What is special about this day. The shoppers and the runtime both ask here.

    It looks the habits and the calendar up by itself, so that the two can never ask with
    different ones and shoppers never arrive on a day on which the store is shut.
    """
    if options.mishaps and is_shut(mishaps(seed, store.store_id), seed, store.store_id, day):
        return Conditions(closed=True)
    if not options.conditions:
        return Conditions()
    return conditions(
        seed,
        store,
        day,
        habits=_demand_habits(seed, store, options),
        calendar=_calendar(seed, store, options),
        place=place_rule(seed, store.store_id) if options.local_trade else None,
    )


def _traffic_rules(seed: int, store: Store, options: WorldOptions) -> TrafficRules | None:
    """The store's own traffic rules, less what this run takes away from every store.

    None when stores do not have rules of their own. A store that never had an effect does not
    notice that it is taken away.
    """
    if not options.store_traffic_rules:
        return None
    rules = traffic_rules(seed, store.store_id)
    # The older switches for the year and the hours count here too, so that the manifest never
    # names an effect that the run did not have.
    if options.place_year or not (options.traffic_yearly and options.seasonal):
        rules = replace(rules, annual="none")
    if not (options.traffic_hours and options.hourly):
        rules = replace(rules, hourly=False)
    if not options.traffic_weekends:
        rules = replace(rules, weekly=False)
    if not options.traffic_counts:
        rules = replace(rules, counts="poisson")
    return rules


def closed_days(
    seed: int, store: Store, first_day: date, days: int, options: WorldOptions
) -> frozenset[date]:
    """The days of the run on which this store stays shut.

    It goes on to the first open day after the run, because a sale of the last day that is keyed
    in late waits for that one. So that sale has the same time of entry in a longer run. What
    makes a day a closed one follows from the day itself, so nothing is guessed here.
    """
    closed = set()
    day, over = first_day, first_day + timedelta(days=days)
    while (shut := _conditions(seed, store, day, options).closed) or day < over:
        if shut:
            closed.add(day)
        day += timedelta(days=1)
    return frozenset(closed)


def _days_of_news(first_day: date, days: int, closed: frozenset[date]) -> int:
    """The days of the run up to the last one the store is open.

    News of a closed day is in the records from the next opening. After the last opening of the
    run there is none, so such news is not part of it.
    """
    while days > 1 and first_day + timedelta(days=days - 1) in closed:
        days -= 1
    return days


def _shown_before_the_book_closes(
    seed: int, rows: Sequence[Variant], first_day: date, days: int
) -> tuple[Variant, ...]:
    """The same rows with the day on which the brand shows each new style (SEASON-ORDERS.md).

    Without those that no brand has shown by the last of these days: rows has to go on long enough
    after it. So a run is the beginning of any longer one here too.
    """
    shown = []
    for row in rows:
        day = shown_on(book_of(seed, row.supplier_id), row.launch, row.announced)
        if day is None or day <= first_day:
            shown.append(replace(row, announced=None))
        elif day < first_day + timedelta(days=days):
            shown.append(replace(row, announced=day))
    return tuple(shown)


def _visit_id(day: BusinessDay, number: int) -> str:
    """The name of the visitor who comes in as this number on the day, counted from 1."""
    return f"{day.day}/visit-{number:05d}"


def _won_id(day: BusinessDay, number: int) -> str:
    """The same for one who only comes because the owner tried to win shoppers back.

    They are counted apart, so the others keep the numbers that they have without them.
    """
    return f"{day.day}/won/visit-{number:05d}"


@dataclass
class WorldMemory:
    """What the shoppers of one generated store remember of the days so far.

    It is told how many left with nothing, and never what is on the shelf. Each visitor has one
    throw of the dice, which depends on neither. So those who come keep their names and their
    times, and there are gaps in the numbers of the visits.
    """

    seed: int
    store_id: str
    rule: LostShoppers
    weekly_requests: float
    last_night: Memory = field(init=False)

    def __post_init__(self) -> None:
        self.last_night = first_memory(self.rule, self.weekly_requests)

    def fresh(self) -> "WorldMemory":
        return replace(self)

    def who_comes(self, day: BusinessDay, demand: DayDemand) -> DayDemand:
        at_home = {
            visit_id
            for visit_id in (_visit_id(day, n) for n in range(1, demand.visits + 1))
            if stays_away(self.seed, self.store_id, visit_id, self.rule, self.last_night)
        }
        return DayDemand(
            visits=demand.visits - len(at_home),
            requests=tuple(r for r in demand.requests if r.request_id not in at_home),
            tried_on=tuple(v for v in demand.tried_on if v.visit_id not in at_home),
        )

    def after_close(self, *, asked: int, disappointed: int, stayed_away: int) -> None:
        self.last_night = after_a_day(
            self.rule,
            self.last_night,
            asked=asked,
            disappointed=disappointed,
            stayed_away=stayed_away,
        )


# Who came late on the day they went home, and is back on a day that is shorter.
BEFORE_CLOSE = timedelta(minutes=1)


@dataclass
class WorldPatience:
    """Who of one generated store's shoppers waits for a markdown, from day to day.

    It hears the published prices, and never what is on the shelf. Whoever goes home is kept here
    with what they wanted, until they are back or want it no longer.
    """

    seed: int
    store_id: str
    rule: PatientShoppers
    # Whether a discount moves each kind of shopper at all. None is the kind of a store without.
    moved: Mapping[str | None, bool]
    launches: tuple[date, ...]  # of every variant, for how many are on sale on a day
    known: Prices = field(init=False, default=Prices())
    # By their visit: what they wanted, and how long after the opening.
    at_home: dict[str, tuple[Request, timedelta]] = field(init=False, default_factory=dict)

    def fresh(self) -> "WorldPatience":
        return replace(self)

    def who_waits(
        self, day: BusinessDay, demand: DayDemand, discount_bps: Mapping[str, int]
    ) -> PatientDemand:
        today = one_day(
            self.seed,
            self.store_id,
            self.rule,
            self.known,
            day.day,
            [Wish(r.request_id, r.first_choice, self.moved[r.kind]) for r in demand.requests],
            discount_bps,
            sum(launch <= day.day for launch in self.launches),
        )
        self.known = today.tonight
        back = [_back_for_it(*self.at_home[one.visit_id], day) for one in today.comes]
        gone = {one.visit_id for one in today.waits}
        waits = tuple(r for r in demand.requests if r.request_id in gone)
        still = {one.visit_id for one in self.known.waiting}
        self.at_home |= {r.request_id: (r, r.at - day.opens_at) for r in waits}
        self.at_home = {visit: kept for visit, kept in self.at_home.items() if visit in still}
        return PatientDemand(
            DayDemand(
                visits=demand.visits - len(waits) + len(back),
                requests=(*(r for r in demand.requests if r.request_id not in gone), *back),
                tried_on=demand.tried_on,
            ),
            waits=waits,
            comes={
                request.request_id: one.visit_id
                for request, one in zip(back, today.comes, strict=True)
            },
        )


@dataclass(frozen=True)
class WorldPlaces:
    """The places on one generated store's wall, by its owner's own records (world/wall_room.py)."""

    rule: WallRoom
    launched: Mapping[str, date]  # of every variant

    @cached_property
    def sizes(self) -> Mapping[str, int]:
        """How many sizes each shoe comes in."""
        return Counter(shoe_of(variant_id) for variant_id in self.launched)

    def in_the_back(self, day: BusinessDay, there: Set[str], visible: Visible) -> frozenset[str]:
        sizes = Counter(shoe_of(variant_id) for variant_id in there)
        if len(sizes) <= self.rule.places:
            return frozenset()
        sold: Counter[str] = Counter()
        for back in range(1, LOOKS_BACK_DAYS + 1):
            for sale in visible.sales_on(day.day - timedelta(days=back)):
                sold[shoe_of(sale.variant_id)] += sale.units
        since: dict[str, date] = {}
        for variant_id in there:
            shoe, launch = shoe_of(variant_id), self.launched[variant_id]
            since[shoe] = min(launch, since.get(shoe, launch))
        back = in_the_back(
            self.rule,
            (
                Shown(shoe, (day.day - since[shoe]).days, sold[shoe], n / self.sizes[shoe])
                for shoe, n in sizes.items()
            ),
        )
        return frozenset(v for v in there if shoe_of(v) in back)


@dataclass(frozen=True)
class WorldWall:
    """What one generated store's shoppers ask for once they see which shoes are there.

    Each has throws of their own, and nothing is kept from one day to the next.
    """

    seed: int
    store_id: str
    rule: OnTheWall
    demand: "WorldDemand"  # for the menu that a shopper chose from
    broken: BrokenRuns | None = None  # how a shoe with few sizes left fares here (broken_runs.py)
    forgets: MovesOn | None = None  # how soon people forget a shoe that left (moves_on.py)

    @cached_property
    def sizes(self) -> Mapping[str, int]:
        """How many sizes each shoe comes in."""
        return Counter(shoe_of(row.variant_id) for row in self.demand.rows)

    def who_asks(
        self,
        day: BusinessDay,
        demand: DayDemand,
        discount_bps: Mapping[str, int],
        last_there: Mapping[str, date],
    ) -> WallDemand:
        gone_days = self._gone_days(day.day, last_there)
        made = None
        if self.forgets is not None:
            made = self._in_mind(self.forgets, day.day, demand, discount_bps, gone_days)
            demand = made

        sizes_there = {}
        if self.broken is not None:
            there = Counter(shoe_of(name) for name, seen in last_there.items() if seen == day.day)
            sizes_there = {shoe: n / self.sizes[shoe] for shoe, n in there.items()}

        def asks(wish: Request, missed: Set[str]) -> Request | None:
            """missed are the shoes that are there and that they do not see."""
            if shoe_of(wish.first_choice) not in gone_days.keys() | missed:
                return wish
            menu = self.demand.menu_of(day.day, discount_bps, wish)
            if self.broken is not None:
                menu = as_they_see_it(self.broken, menu, sizes_there)
            said = what_they_ask(
                self.seed,
                self.store_id,
                self.rule,
                Wants(wish.request_id, wish.first_choice, wish.alternatives, wish.kind == EXACT),
                # Who came for it by its name asks for it all the same.
                gone_days | dict.fromkeys(missed, 0),
                menu,
            )
            if said is None:
                return None
            return replace(wish, first_choice=said.first, alternatives=said.alternatives)

        said, overlooked = [], {}
        for wants in demand.requests:
            missed = self._passed_over(wants, sizes_there)
            ask = _both_wishes(wants, partial(asks, missed=missed))
            said.append((wants, ask))
            if missed and ask != wants:
                overlooked[wants.request_id] = frozenset(
                    one for one in _all_wishes(wants) if shoe_of(one) in missed
                )
        return WallDemand(
            replace(demand, requests=tuple(ask for _, ask in said if ask is not None)),
            wanted={wants.request_id: wants for wants, ask in said if ask != wants},
            overlooked=overlooked,
            made=made,
        )

    def _in_mind(
        self,
        rule: MovesOn,
        today: date,
        demand: DayDemand,
        discount_bps: Mapping[str, int],
        gone_days: Mapping[str, int],
    ) -> DayDemand:
        """These shoppers with what they have in mind, now that some have forgotten a shoe."""

        def thinks(wish: Request) -> Request | None:
            if shoe_of(wish.first_choice) not in gone_days:
                return wish
            mind = in_mind(
                self.seed,
                self.store_id,
                rule,
                Wants(wish.request_id, wish.first_choice, wish.alternatives, wish.kind == EXACT),
                gone_days,
                self.demand.menu_of(today, discount_bps, wish),
            )
            if mind is None:
                return None
            return replace(wish, first_choice=mind.first, alternatives=mind.alternatives)

        found = []
        for wants in demand.requests:
            first, second = thinks(wants), wants.second
            if second is None:
                found.append(first)
            elif second.first_choice == wants.first_choice:  # two of the same stay two of it
                if first is not None and first != wants:
                    both = {"first_choice": first.first_choice, "alternatives": first.alternatives}
                    first = replace(first, second=replace(second, **both))
                found.append(first)
            else:
                also = thinks(second)
                if first is None:
                    # They came for the other thing alone, and it is all they ask for.
                    if also is not None:
                        both = {
                            "first_choice": also.first_choice,
                            "alternatives": also.alternatives,
                            "return_after_days": also.return_after_days,
                        }
                        first = replace(wants, **both, second=None, second_anyway=False)
                    found.append(first)
                    continue
                taken = (first.first_choice, *first.alternatives)
                if also is not None and also != second:
                    if also.first_choice in taken:
                        also = None
                    else:
                        rest = tuple(one for one in also.alternatives if one not in taken)
                        also = replace(also, alternatives=rest)
                elif also is not None and first != wants and also.first_choice in taken:
                    also = None
                anyway = wants.second_anyway and also is not None
                found.append(replace(first, second=also, second_anyway=anyway))
        return replace(demand, requests=tuple(one for one in found if one is not None))

    def _passed_over(self, wants: Request, sizes_there: Mapping[str, float]) -> frozenset[str]:
        """The shoes this shopper thought of, that are there and that they do not see."""
        if self.broken is None:
            return frozenset()
        return passed_over(
            self.broken,
            self.seed,
            self.store_id,
            wants.request_id,
            _all_wishes(wants),
            sizes_there,
        )

    def _gone_days(self, today: date, last_there: Mapping[str, date]) -> dict[str, int]:
        """Every launched shoe that is not there in any size, and for how many days it is not."""
        last: dict[str, date] = {}
        for row in self.demand.rows:
            if row.launch <= today:
                shoe = shoe_of(row.variant_id)
                seen = max(row.launch, last_there.get(row.variant_id, row.launch))
                last[shoe] = max(seen, last.get(shoe, seen))
        there = {shoe_of(name) for name, seen in last_there.items() if seen == today}
        return {shoe: (today - seen).days for shoe, seen in last.items() if shoe not in there}


def _all_wishes(wants: Request) -> tuple[str, ...]:
    """Every variant somebody thought of, of both things they may want."""
    both = (wants,) if wants.second is None else (wants, wants.second)
    return tuple(one for wish in both for one in (wish.first_choice, *wish.alternatives))


def _both_wishes(wants: Request, asks: Callable[[Request], Request | None]) -> Request | None:
    """What somebody asks for who may want two things. asks says it of one wish.

    Who does not speak of the first has not met it. So they speak of the second only if they want
    that whatever becomes of the first, and then it is all they ask for. Nobody goes home with one
    pair twice, but for those who wanted two of it from the start.
    """
    first, second = asks(wants), wants.second
    if second is None:
        return first
    if second.first_choice == wants.first_choice:  # two of the same: one answer for both
        if first is None or first.first_choice == wants.first_choice:
            return first
        also = replace(second, first_choice=first.first_choice, alternatives=first.alternatives)
        return replace(first, second=also)
    if first is None:
        return asks(second) if wants.second_anyway else None
    also, taken = asks(second), (first.first_choice, *first.alternatives)
    if also is not None and also.first_choice in taken:
        also = None
    if also is not None:
        also = replace(also, alternatives=tuple(v for v in also.alternatives if v not in taken))
    return replace(first, second=also, second_anyway=wants.second_anyway and also is not None)


# What stands between the day on which somebody is back who waited, and the id of the request that
# they first made.
WAITED = "/waited/"


def _back_for_it(wanted: Request, after_opening: timedelta, day: BusinessDay) -> Request:
    """What somebody who waited asks for today: that one shoe in that size, and nothing else."""
    return Request(
        request_id=f"{day.day}{WAITED}{wanted.request_id}",
        at=_same_time(after_opening, day),
        first_choice=wanted.first_choice,
        return_after_days=wanted.return_after_days,
        kind=wanted.kind,
    )


def _same_time(after_opening: timedelta, day: BusinessDay) -> datetime:
    """As long after the opening as on another day, or just before the close of a shorter one."""
    at = day.opens_at + after_opening
    return at if at < day.closes_at else day.closes_at - BEFORE_CLOSE


def _visit_of(request_id: str) -> str:
    """The visit on which somebody first wanted something, whichever of two things it was, and
    whether they waited or came again since."""
    return re.sub(ASKED_AGAIN, "", request_id.rpartition(WAITED)[2]).removesuffix("/2")


@dataclass(frozen=True)
class WorldFits:
    """Which size of a shoe each shopper of one generated store asks for.

    It gives the same answer whenever it is asked about the same person, so nothing is kept.
    """

    seed: int
    store_id: str
    rule: Fitting
    fits: Mapping[str, Fit]  # of every variant, how its style fits
    beside: Mapping[str, Beside]  # of every variant, the sizes the store has of the same shoe

    def asks_for(self, request_id: str, wanted: str) -> Asks:
        """wanted is the shoe they like, in their own size."""
        fit = self.fits[wanted]
        # By the visit, so that one person has one foot all day, also for a second thing.
        name = _visit_of(request_id)
        return asks_for(self.seed, self.store_id, self.rule, fit, name, wanted, self.beside)


@dataclass(frozen=True)
class WorldExchanges:
    """Which size somebody of one generated store wants who brings a pair back."""

    seed: int
    store_id: str
    rule: Exchanges
    beside: Mapping[str, Beside]  # of every variant, the sizes the store has of the same shoe
    fits: WorldFits | None = None  # None: every shoe is true to size

    def asks_instead(self, request_id: str, came_for: str, bought: str) -> str | None:
        if self.fits is not None and bought == came_for:
            # Who paid for their own size and needs another knows which. Who found out in the shop
            # came for the size that fits, and has nothing to be back for.
            back_for = self.fits.asks_for(request_id, came_for).back_for
            if back_for is not None:
                return back_for
        return asks_instead(
            self.seed, self.store_id, self.rule, request_id, came_for, bought, self.beside
        )


@dataclass(frozen=True)
class WorldTill:
    """What the till of one generated store is told when an item is sold."""

    seed: int
    store_id: str
    share: float  # of its sales that are rung up wrong
    alike: Mapping[str, Alike]  # of every variant, what it can be mistaken for

    def rung_up_as(self, request_id: str, bought: str, likelier: float = 1.0) -> str:
        share = min(1.0, self.share * likelier)
        return rung_up_as(share, self.seed, self.store_id, request_id, bought, self.alike)


@dataclass(frozen=True)
class WorldFloor:
    """Into which box a pair goes that a shopper of one generated store has tried on."""

    seed: int
    store_id: str
    share: float  # of those who ask, after whom a pair is in the wrong one
    alike: Mapping[str, Alike]  # of every variant, the sizes beside it

    def put_back_as(
        self, request_id: str, asked_for: str, shelf: Mapping[str, int], likelier: float = 1.0
    ) -> tuple[str, str] | None:
        share = min(1.0, self.share * likelier)
        return put_back_as(
            share, self.seed, self.store_id, request_id, asked_for, self.alike, shelf
        )


@dataclass
class WorldHope:
    """Who of one generated store's shoppers still wants a size that was gone, from day to day.

    It hears who left with nothing and what came in, and never what is on the shelf. The request
    that somebody first made is kept here until they have it or want it no longer.
    """

    seed: int
    store_id: str
    rule: ComesAgain
    # The two answers of this morning: who comes today, and who still waits. Between two days
    # nobody comes, and the second one is everybody who hopes.
    came: tuple[Hoping, ...] = field(init=False, default=())
    waiting: tuple[Hoping, ...] = field(init=False, default=())
    # By the id of the first request: the request, and how long after the opening it was.
    wanted: dict[str, tuple[Request, timedelta]] = field(init=False, default_factory=dict)

    def fresh(self) -> "WorldHope":
        return replace(self)

    def who_comes_again(self, day: BusinessDay, demand: DayDemand) -> AgainDemand:
        self.came, self.waiting = this_morning(self.waiting, day.day)
        back = []
        for one in self.came:
            first, after_opening = self.wanted[one.visit_id]
            at = _same_time(after_opening, day)
            # For what they came for the first time. A second wish (baskets) was for that day only.
            back.append(
                replace(first, request_id=one.ask_id, at=at, second=None, second_anyway=False)
            )
        return AgainDemand(
            replace(demand, visits=demand.visits + len(back), requests=(*demand.requests, *back)),
            again={one.ask_id: one.visit_id for one in self.came},
        )

    def after_close(
        self, day: BusinessDay, *, let_down: Sequence[Request], came_in: Set[str]
    ) -> None:
        self.waiting = tonight(
            self.seed,
            self.store_id,
            self.rule,
            self.waiting,
            self.came,
            [LetDown(request.request_id, request.first_choice) for request in let_down],
            came_in,
            day.day,
        )
        self.came = ()
        # Who came again is here by their first request already, and that is the one to keep.
        kept = {r.request_id: (r, r.at - day.opens_at) for r in let_down} | self.wanted
        self.wanted = {one.visit_id: kept[one.visit_id] for one in self.waiting}


@dataclass(slots=True)
class KnownCuts:
    """What cut the shoppers of one run are used to, as the days go by. Hidden."""

    day: date | None = None  # the last day that was noted
    cuts: dict[tuple[str, str], int] = field(default_factory=dict)  # what was off on it
    used_to: dict[tuple[str, str], float] = field(default_factory=dict)  # by its morning

    def note(self, rule: GoodsRule, day: date, cuts: Mapping[tuple[str, str], int]) -> bool:
        """These cuts are in the shop on this day. Says whether a run begins again from here.

        On a day between, when nobody was asked, the shop had the cuts of the day before.
        """
        again = self.day is not None and day < self.day
        if again:  # the same scenario is run once more, from its first day
            self.day, self.used_to = None, {}
        while self.day is not None and self.day < day:
            self.used_to = a_day_later(rule, self.used_to, self.cuts)
            self.day += timedelta(days=1)
        self.day, self.cuts = day, dict(cuts)
        return again


@dataclass(frozen=True)
class School:
    """The weeks before school in one shop (departments.py). Hidden."""

    seed: int
    store: Store
    rule: Departments
    truly: Mapping[str, str]  # the department of every style
    for_children: Set[str]  # the styles in children's sizes

    def on_top_of(
        self, draws: Mapping[tuple[str, str], float], day: date
    ) -> dict[tuple[str, str], float]:
        times = {
            style: school_draw(
                *(self.seed, self.store, self.rule, truly, day),
                for_children=style in self.for_children,
            )
            for style, truly in self.truly.items()
        }
        return {item: wanted * times[item[0]] for item, wanted in draws.items()}


@dataclass(frozen=True)
class WorldDemand:
    """The shoppers of one generated store.

    It holds the assortment but is never told what has sold, so it cannot react to an empty
    shelf. Each day is worked out from the seed, the store and the date alone. It does not
    matter which days were asked for before, or how long the run is.
    """

    seed: int
    store: Store
    rows: tuple[Variant, ...]
    policy: Preferences
    options: WorldOptions
    rules: TrafficRules | None = None  # None: traffic is worked out as for every other store
    products: ProductRules | None = None  # None: so are styles, trends and the pull of a discount
    habits: DemandHabits = USUAL_DEMAND
    # What there was to want in each size on the first day. Later ranges are compared with it.
    # None: a wider range brings no more requests.
    opening: tuple[float, ...] | None = None
    loss: LastingLoss | None = None  # None: nothing ever happens to the store's street
    types: ShopperTypes | None = None  # None: every shopper follows policy
    seasons: StyleSeasons | None = None  # None: no style is wanted less out of a season
    baskets: Baskets | None = None  # None: nobody wants two things. policy has it in its buyers
    next_size: NextSize | None = None  # None: nobody takes a size up or down
    past: bool = False  # the street of an older shop, which has one (old_street.py)
    beside: Mapping[str, Beside] = field(default_factory=dict)  # of every variant, for next_size
    fits: WorldFits | None = None  # None: every shoe is true to size
    # What each supplier is like, by id. None: no shoe is ever stopped
    stock_of: Mapping[str, SupplierStock] | None = None
    # How a shop begins that opens on first_day. None: everybody knows it already
    begins: NewOpening | None = None
    first_day: date = date.min
    goods: Goods | None = None  # None: no price, weather or age changes how many people ask
    school: School | None = None  # None: nobody buys more before school
    times: Economy | None = None  # None: no year is better than another
    around: Neighbours | None = None  # None: no shop near by opens or closes
    dates: KnownDates | None = None  # None: no date but the holidays of the calendar
    hours: OpeningHours | None = None  # None: the same hours on every day it opens
    window: SaleDraws | None = None  # None: a sale brings nobody in off the street
    # How many more each day of the run has drawn by what was on offer, as a part of a usual day.
    _drawn: dict[date, float] = field(init=False, repr=False, compare=False, default_factory=dict)
    # The menu of the day that was asked for last. It only saves making it twice.
    _last: dict[object, Offers | MixedOffers] = field(
        init=False, repr=False, compare=False, default_factory=dict
    )
    # What cuts people have got used to by the morning of a day (goods.py, a_day_later).
    _known_cuts: KnownCuts = field(init=False, repr=False, compare=False, default_factory=KnownCuts)

    def requests_for(self, day: BusinessDay, discount_bps: Mapping[str, int]) -> DayDemand:
        if self.goods is not None and self.goods.prices_matter:
            # Only here, and once a day: this is what the shoppers of that day really see. Other
            # questions about the day read what is known by then and change nothing.
            cuts: dict[tuple[str, str], int] = {}
            for row in self.rows:
                if off := discount_bps.get(row.variant_id, 0):
                    item = row.style_id, row.color
                    cuts[item] = max(off, cuts.get(item, 0))
            if self._known_cuts.note(self.goods.rule, day.day, cuts):
                self._last.clear()
                self._drawn.clear()
            if self.window is not None:
                self._drawn[day.day] = more_come(self.window, self._in_the_window(day.day, cuts))
        dice = stream(self.seed, "arrivals", self.store.store_id, day.day.isoformat())
        arrivals = arrival_times(dice, day.opens_at, self._traffic(day))
        return self._shoppers(day, discount_bps, arrivals, _visit_id)

    def _in_the_window(
        self, day: date, cuts: Mapping[tuple[str, str], int]
    ) -> dict[tuple[str, str], tuple[float, bool]]:
        """Of every shoe there is by now: what is off beyond the usual, and if its time is over."""
        used_to, seasons, shoes = self._known_cuts.used_to, self.seasons, {}
        for row in self.rows:
            item = row.style_id, row.color
            if item in shoes or row.launch > day:
                continue
            over = (
                seasons is not None
                and row.style_id not in seasons.called_core
                and item in seasons.begins
                and is_out_of_season(seasons.begins[item], seasons.rule.season_days, day)
            )
            shoes[item] = (max(0.0, cuts.get(item, 0) - used_to.get(item, 0.0)), over)
        return shoes

    def more_requests(
        self, day: BusinessDay, discount_bps: Mapping[str, int], share: float
    ) -> DayDemand:
        """People like all the others: the same offers, wishes and ways, with dice of their own."""
        dice = stream(self.seed, "won-back-arrivals", self.store.store_id, day.day.isoformat())
        expected = tuple(visits * share for visits in self._traffic(day))
        arrivals = arrival_times(dice, day.opens_at, expected)
        return self._shoppers(day, discount_bps, arrivals, _won_id)

    def _traffic(self, day: BusinessDay) -> tuple[float, ...]:
        """How many people this day can expect in each hour, before the dice."""
        seed, store, options = self.seed, self.store, self.options
        calendar = _conditions(seed, store, day.day, options)
        if self.loss is not None:
            comes = share_that_comes(self.loss, day.day)
            calendar = replace(calendar, calendar_factor=calendar.calendar_factor * comes)
        if self.past:
            comes = people_by(seed, store.store_id, self.first_day, day.day)
            calendar = replace(calendar, calendar_factor=calendar.calendar_factor * comes)
        if self.begins is not None:
            knows = share_that_knows(self.begins, self.first_day, day.day)
            calendar = replace(calendar, calendar_factor=calendar.calendar_factor * knows)
        if self.times is not None:
            comes = share_that_comes_out(self.times, seed, store.currency, day.day)
            calendar = replace(calendar, calendar_factor=calendar.calendar_factor * comes)
        if self.around is not None:
            comes = share_that_comes_by(seed, store.store_id, self.around, day.day)
            calendar = replace(calendar, calendar_factor=calendar.calendar_factor * comes)
        if self.dates is not None:
            comes = share_that_comes_on(self.dates, seed, day.day)
            calendar = replace(calendar, calendar_factor=calendar.calendar_factor * comes)
        if self.window is not None:
            comes = share_that_comes_for_it(self.window, self._drawn, day.day)
            calendar = replace(calendar, calendar_factor=calendar.calendar_factor * comes)
        # Every effect on traffic is already in these numbers. Do not multiply them again.
        effects = {"seasonal": options.seasonal, "hourly": options.hourly}
        if self.rules is None:
            traffic = environment(seed, store, day.day, calendar, **effects)
        else:
            traffic = traffic_day(seed, store, day.day, self.rules, calendar, **effects)
        if self.hours is None:
            return traffic.expected_visits
        shut = shut_hours(seed, store.store_id, self.hours, day.day, len(traffic.expected_visits))
        return visits_when_open(traffic.expected_visits, *shut, self.hours.comes_anyway)

    def _minds(self, day: date) -> float:
        """What the times and the shops near by add to how much people mind a price."""
        more = 0.0
        if self.times is not None:
            more += minds_prices(self.times, self.seed, self.store.currency, day)
        if self.around is not None:
            more += minds_a_rival(self.around, day)
        return more

    def _shoppers(
        self,
        day: BusinessDay,
        discount_bps: Mapping[str, int],
        arrivals: Sequence[datetime],
        name: Callable[[BusinessDay, int], str],
    ) -> DayDemand:
        """What each of these visitors wants. name gives them their ids, which their dice go by."""
        types, offers = self.types, self._offers(day.day, discount_bps)
        requests, tried_on = [], []
        for number, at in enumerate(arrivals, start=1):
            visit_id = name(day, number)
            intent = offers.choose(visit_id)
            if intent is None:  # this visitor only looked around, or tried something on
                tries = None if types is None else offers.tries_on(visit_id)
                if tries is not None:
                    tried_on.append(TryOn(visit_id, at, tries))
            else:
                kind = None if types is None else offers.kind(visit_id)
                wants = self._makes_do(visit_id, self._that_fits(visit_id, intent))
                request = _request(visit_id, at, wants, kind)
                if self.baskets is not None:
                    menu = offers if types is None else offers.offers[kind]
                    # From the menu of their own size, whichever size of the first they ask for.
                    more = second_wish(self.baskets, menu, visit_id, intent)
                    if more is not None:
                        # It is one person with one foot, who goes the same way for both, up or
                        # down. So both go by the visit.
                        also = self._makes_do(visit_id, self._that_fits(visit_id, more.intent))
                        request = replace(
                            request,
                            second=_request(f"{visit_id}/2", at, also, kind),
                            second_anyway=more.anyway,
                        )
                requests.append(request)
        return DayDemand(len(arrivals), tuple(requests), tuple(tried_on))

    def menu_of(
        self, day: date, discount_bps: Mapping[str, int], wish: Request
    ) -> tuple[tuple[str, float], ...]:
        """Everything of this shopper's size that is on sale that day, and how wanted each is."""
        offers, own = self._offers(day, discount_bps), wish.first_choice
        if self.fits is not None:
            # They may ask for the size beside their own. Both wishes of a visit are for one size.
            own = offers.choose(wish.request_id.removesuffix("/2")).first
        if self.types is not None:
            offers = offers.offers[wish.kind]
        return next(menu for menu in offers.menus if own in menu.ids).wanted()

    def _offers(self, day: date, discount_bps: Mapping[str, int]) -> Offers | MixedOffers:
        """What there is to want on a day. The shelf has no say in it."""
        key = (day, frozenset(discount_bps.items()))
        if key not in self._last:
            offers = self._prepare(day, discount_bps)
            self._last.clear()
            self._last[key] = offers
        return self._last[key]

    def _prepare(self, day: date, discount_bps: Mapping[str, int]) -> Offers | MixedOffers:
        seed, store, options, types = self.seed, self.store, self.options, self.types
        # Sizes that are out of stock stay on offer here. The checkout finds out they are gone.
        known = {
            "discounts": discount_bps or None,
            "trends": options.trends,
            "price_replay": options.price_replay,
            "products": self.products,
            "habits": self.habits,
            "drawn_spells": options.drawn_spells,
            "minds": self._minds(day),
            "opening": self.opening,
        }
        if options.worn_range:
            known["left"] = self._left(day)
        if self.seasons is not None or self.stock_of is not None:
            known["wishes"] = self._wishes(day)
        if self.goods is not None:
            known["draws"] = self.goods.draws(day)
            if self.school is not None:
                known["draws"] = self.school.on_top_of(known["draws"], day)
            if self.goods.prices_matter:
                known["priced"] = partial(
                    self.goods.priced, day, used_to=dict(self._known_cuts.used_to)
                )
                known["plain"] = partial(self.goods.plain, day)
                known["new_buyers"] = self.goods.rule.new_buyers
                known["at_usual"] = self.goods.at_usual
        if types is None:
            return prepare(seed, store, day, self.rows, self.policy, **known)
        policies = types.policies(self.policy)
        return MixedOffers(types, prepare_kinds(seed, store, day, self.rows, policies, **known))

    def _wishes(self, day: date) -> dict[tuple[str, str], float]:
        """How wanted each shoe is today, for those that are wanted less than usual."""
        if self.seasons is None:
            wishes = {}
        elif self.goods is None or not self.goods.has_kinds:
            wishes = self.seasons.wishes(day)
        else:
            wishes = self.goods.wishes(self.seasons, day)
        if self.stock_of is not None:
            aged = self._aged(day)
            # It is the same for every size of a shoe.
            for item, row in {(row.style_id, row.color): row for row in self.rows}.items():
                wanted = still_wanted(self.seed, self.stock_of[row.supplier_id], row, day)
                # A stopped shoe and last year's model are one loss with one cause: there is a
                # newer one. So the larger of the two counts, and not both.
                wanted = min(1.0, wanted / aged.get(item, 1.0))
                if wanted < 1:
                    wishes[item] = wishes.get(item, 1.0) * wanted
        return wishes

    def _left(self, day: date) -> dict[tuple[str, str], float]:
        """What is left of every shoe that is not new any more, for how much range there is."""
        return left_of_range(self.seed, self.rows, self._aged(day), self.stock_of, day)

    def range_on(self, day: date) -> tuple[float, ...]:
        """How much there is to want in each size that day, a worn shoe for what is left of it."""
        return range_appeal(
            self.seed, self.store, self.rows, day, self.habits, left=self._left(day)
        )

    def _aged(self, day: date) -> dict[tuple[str, str], float]:
        """What age leaves of the wish for last year's models, wherever it is counted."""
        if self.goods is not None and self.goods.worn_range and self.goods.has_kinds:
            return self.goods.left(day)
        if not isinstance(self.seasons, AgeingSeasons):
            return {}
        if self.goods is not None and self.goods.last_years is not None:
            return self.goods.aged(day)
        return self.seasons.aged(day)

    def _that_fits(self, visit_id: str, intent: Intent) -> Intent:
        """The same shoe in the size they ask for, and when they are back if it does not fit."""
        if self.fits is None:
            return intent
        asks = self.fits.asks_for(visit_id, intent.first)
        back = asks.back_after_days
        return Intent(
            asks.size,
            tuple(one for one in intent.alternatives if one != asks.size),
            intent.return_after_days if back is None else back,
        )

    def _makes_do(self, visit_id: str, intent: Intent) -> Intent:
        """The same wish, and before what else they would take the next size, if they would."""
        if self.next_size is None:
            return intent
        others = makes_do(
            self.seed,
            self.store.store_id,
            self.next_size,
            visit_id,
            intent.first,
            intent.alternatives,
            self.beside,
        )
        return replace(intent, alternatives=others)


def _request(name: str, at: datetime, intent: Intent, kind: str | None) -> Request:
    return Request(name, at, intent.first, intent.alternatives, intent.return_after_days, kind)


def _place(seed: int, store: Store, options: WorldOptions) -> float:
    """Where this owner stands among all in how much they mean to hold, as it was drawn."""
    habits = catalog_habits(seed, store.store_id, many_suppliers=options.many_suppliers)
    return place_among_owners(habits.cover_weeks)


def _range_rule(
    seed: int, store: Store, options: WorldOptions
) -> tuple[bool, DemandHabits, CatalogHabits | None, dict[str, object]]:
    """How this store's range is made: whether the opening was informed, the habits behind it, and
    what catalog() is told."""
    informed_opening = options.informed_opening and options.styles is None
    range_rule = {"informed_opening": informed_opening}
    if options.store_range:
        range_rule["own_range"] = True
        if options.shop_sizes:
            range_rule["shop_sizes"] = True
    if options.size_runs:
        range_rule["own_sizes"] = True
    if options.steady_start:
        range_rule["steady_start"] = True
    if options.fits_its_sales:
        range_rule["fits_sales"] = True
    if options.stocks_as_meant:
        range_rule["place"] = _place(seed, store, options)
    if options.line_sheets:
        range_rule["sheets"] = line_sheets(seed, store.store_id)
    demand = _demand_habits(seed, store, options)
    habits = None
    if options.catalog_habits:
        # The owner judges the styles the store really has, so the spread between them is one.
        habits = catalog_habits(
            seed,
            store.store_id,
            appeal_spread=demand.appeal_spread,
            many_suppliers=options.many_suppliers,
            markup_middle=(
                price_level(seed, store.store_id).markup if options.price_levels else None
            ),
        )
        if options.new_openings:
            # First of all, so that whatever asks for the habits later gets these: the opening
            # range, what is in the bank, the rent and the wages.
            habits = what_the_owner_knows(new_opening(seed, store.store_id), habits)
        if options.settled_stock and not (
            options.new_openings and is_new_opening(seed, store.store_id)
        ):
            weeks = settled_weeks(habits.cover_weeks, of_sales=options.fits_its_sales)
            habits = replace(habits, cover_weeks=weeks)
        if options.hopes_in_sales and is_new_opening(seed, store.store_id):
            # Nobody opens with empty shelves: as many weeks of what it sells as an older shop.
            weeks = settled_weeks(habits.cover_weeks, of_sales=True)
            habits = replace(habits, cover_weeks=weeks)
    if habits is not None:
        range_rule["habits"] = habits
    return informed_opening, demand, habits, range_rule


@lru_cache(maxsize=1024)
def _number_of_the_shop(seed: int, index: int, first_day: date, options: WorldOptions) -> int:
    """The number of the shop in this place of the run: the place itself, or the one drawn for it.

    With smallest_shop and largest_shop a shop beyond a line is drawn again as another shop
    (shop_limits.py). It goes by the range the shop opens with, so never by the length of the run.
    The number of a shop that was drawn again is its own place, so that the number in a manifest
    gives the same shop.
    """
    if not (options.smallest_shop or options.largest_shop):
        return index
    before, place = divmod(index, AGAIN)
    for times in count(before):
        number = drawn_again(place, times)
        store = _profile(seed, number, options)
        *_, range_rule = _range_rule(seed, store, options)
        if not is_left_out(
            seed,
            store,
            preferences(seed, store).conversion,
            catalog(seed, store, first_day, options.styles, **range_rule),
            smallest_shop=options.smallest_shop,
            largest_shop=options.largest_shop,
            sells=SOLD_OF_ASKED_NOW if options.fits_its_sales else SOLD_OF_ASKED,
        ):
            return number
    raise AssertionError("count() has no end")


def _where_it_sells(
    seed: int,
    store: Store,
    rows: Sequence[Variant],
    habits: CatalogHabits,
    seasons: StyleSeasons,
    today: date,
) -> tuple[Variant, ...]:
    """The first day's stock by what the owner has seen each shoe sell, and by what is in season."""
    there = [row for row in rows if row.opening_units]
    appeal = {
        (row.style_id, row.color): lifecycle(
            seed, store.store_id, row.style_id, row.color, spread=habits.appeal_spread
        ).appeal
        for row in there
    }
    asked = store.weekly_visits * preferences(seed, store).conversion
    seen = seen_to_sell(seed, store.store_id, appeal, 52 * asked * SOLD_OF_ASKED_NOW)
    wanted = wanted_by_the_owner(seasons, today, just_opened=False)
    now = {item: units * wanted[item] for item, units in seen.items()}
    return settled_mix(rows, now, store.size_weights)


def _made_by(seed: int, habits: CatalogHabits, rows: Sequence[Variant]) -> tuple[Variant, ...]:
    """The same shoes, with more of the wanted ones from the brands that are liked here."""
    rule, colors = brand_taste(seed), defaultdict(set)
    brands = habits.suppliers or tuple((f"supplier-{n}", 1.0) for n in range(4))
    for row in rows:
        colors[row.store_id, row.style_id].add(row.color)
    makers = {}
    for (store_id, style_id), each in colors.items():
        wanted = [lifecycle(seed, store_id, style_id, color).appeal for color in sorted(each)]
        # One colour differs so much from the next, and the middle of several differs less.
        liked = sum(map(math.log, wanted)) / (USUAL_DEMAND.appeal_spread * math.sqrt(len(each)))
        makers[style_id] = maker_of(rule, seed, store_id, style_id, liked, brands)
    return tuple(replace(row, supplier_id=makers[row.style_id]) for row in rows)


def world_store_id(
    seed: int, index: int, first_day: date, options: WorldOptions = WorldOptions()
) -> str:
    """The id world_store gives this store, without making the rest of it."""
    return _profile(seed, _number_of_the_shop(seed, index, first_day, options), options).store_id


def _written_street(seed: int, store_id: str, first_day: date, days: int) -> dict[str, object]:
    """What happens to the street of an older shop, from before the first day to the last."""
    found: dict[str, list[dict[str, object]]] = {"lost": [], "won": []}
    for stretch in range(-1, (days - 1) // STRETCH_DAYS + 1):
        both = changes(seed, store_id, first_day, stretch)
        for name, change in zip(found, both, strict=True):
            if change is not None:
                found[name].append(_written_loss(change))
    return dict(found)


def _written_loss(loss: LastingLoss) -> dict[str, object]:
    """For the manifest, which is JSON and has no dates."""
    ends = None if loss.ends is None else loss.ends.isoformat()
    return asdict(loss) | {"begins": loss.begins.isoformat(), "ends": ends}


def _plain(value: object) -> object:
    """The same with every date as text and every tuple as a list, for the manifest."""
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: _plain(one) for key, one in value.items()}
    if isinstance(value, (tuple, list)):
        return [_plain(one) for one in value]
    return value


def _expected_buying(opening: Sequence[Variant], weekly: float) -> dict[str, int]:
    """What the owner expects to buy in a week from each supplier, at cost and by its id.

    weekly is the units that the owner reckons with, at the average cost of the opening range,
    shared out by what each supplier has in it. A supplier that only comes later is not there, and
    gives none.
    """
    cost: dict[str, int] = {}
    for row in opening:
        cost[row.supplier_id] = cost.get(row.supplier_id, 0) + row.cost_cents
    return {name: int(weekly * cents / len(opening)) for name, cents in sorted(cost.items())}


def _goods_a_week(opening: Sequence[Variant], first_day: date, units: float) -> float:
    """What the goods cost that the owner expects to sell in a week: so many units, each at what
    the sizes on sale on the first day cost on average."""
    on_sale = [row.cost_cents for row in opening if row.launch <= first_day]
    return units * sum(on_sale) / len(on_sale) if on_sale else 0.0


def _planned_sales(opening: Sequence[Variant], first_day: date, units: float) -> float:
    """What the owner plans to take in a week, in cents: the goods of a week, at what the opening
    range is priced at over what it costs."""
    dearer = sum(row.price_cents for row in opening) / sum(row.cost_cents for row in opening)
    return _goods_a_week(opening, first_day, units) * dearer


def _record_at_first(
    seed: int,
    store: Store,
    first_day: date,
    on_sale: Sequence[Variant],
    units: Mapping[str, int],
    share: float,
    *,
    asks_a_week: float,
    lost_a_day: float,
) -> dict[str, int]:
    """What the stock system of a shop that exists already says on the first day.

    The numbers are the store's own. Only that they are wrong is hidden, and by how much.

    on_sale is what the shop has had until then, and units what is really there. share is that of
    its wrong boxes. What is not on sale yet nobody has touched, so there the record is right.
    """
    says = wrong_at_first(
        share,
        seed,
        store.store_id,
        {row.variant_id: units[row.variant_id] for row in on_sale},
        all_alike(on_sale),
        weeks=weeks_since_a_count(stock_counts(seed, store.store_id), first_day),
        asks_a_week=asks_a_week,
        lost_a_day=lost_a_day,
    )
    return {**units, **says}


def _beside(rows: Sequence[Variant]) -> dict[str, tuple[str, ...]]:
    """The sizes next to each one, in the same colour."""
    places = {(row.style_id, row.color, row.size_index): row.variant_id for row in rows}
    return {
        name: tuple(
            places[style, color, near]
            for near in (at - 1, at + 1)
            if (style, color, near) in places
        )
        for (style, color, at), name in places.items()
    }


def _tag(row: Variant, options: WorldOptions) -> Variant:
    """The variant at the price this run asks for it. What the shop planned with stays as it was."""
    if options.price_level == 1:
        return row
    return replace(row, price_cents=max(1, round(row.price_cents * options.price_level)))


def _new_price_lists(
    seed: int, store: Store, rows: Sequence[Variant], first_day: date, days: int
) -> dict[str, tuple[Rise, ...]]:
    """Every time that a style of this store gets dearer in the run, by style. Hidden."""
    # A style carries on once the shops have it, so the first of its colours says when that is.
    launch: dict[tuple[str, str], date] = {}
    for row in rows:
        style = row.style_id, row.supplier_id
        launch[style] = min(row.launch, launch.get(style, row.launch))
    drawn = {
        style: rises(seed, store.store_id, style, brand, day, first_day=first_day, days=days)
        for (style, brand), day in sorted(launch.items())
    }
    return {style: found for style, found in drawn.items() if found}


def _new_prices(row: Variant, found: Sequence[Rise], habits: CatalogHabits) -> tuple[NewPrice, ...]:
    """What one variant costs, and what its tag says, from each of these days on."""
    return tuple(
        NewPrice(
            rise.day,
            cost_on(row.cost_cents, found, rise.day),
            price_on(row.price_cents, found, rise.day, habits),
        )
        for rise in found
    )


# How much worse the owner of a shop that opens plans the shifts, who knows no year before.
PLANS_AT_FIRST = 0.5


def _staff(
    seed: int,
    wants: WorldDemand,
    first_day: date,
    days: int,
    options: WorldOptions,
    wages_a_week_cents: float,
    sells_a_week_cents: float,
) -> WorldStaff:
    """The people of one store, for the wages it pays.

    The owner plans by the year before the first day, and so do the mistakes of a usual year. What
    is to come is in neither, nor what made the street quieter for good.
    """
    store, shoes = wants.store, wants.store.segment != "apparel"
    usual_demand = replace(wants, loss=None, begins=None, past=False)

    def expected(day: date) -> tuple[float, ...]:
        return usual_demand._traffic(*business_days(store, day, 1))

    year = year_before(expected, first_day)
    usual = usual_week(year)
    crew = team(
        seed,
        store.store_id,
        wages_a_week_cents=wages_a_week_cents,
        would_pay_cents=sells_a_week_cents * math.sqrt(math.prod(STAFF)),
        open_hours=store.close_hour - store.open_hour,
        days_open=sum(any(hours) for hours in usual),
    )
    if wants.begins is not None:
        crew = replace(crew, plans_well=crew.plans_well * PLANS_AT_FIRST)
    last_day = first_day + timedelta(days=days - 1)
    floor = busy_floor(seed, store.store_id, shoes=shoes) if options.busy_floor else None
    by_hour = by_day = None
    asks_share = _share_who_ask(wants)
    days_there = max(0, sum(any(hours) for hours in usual) - crew.owner_days_off)
    owner_hours = crew.owner_there * (store.close_hour - store.open_hour) * days_there
    if floor is not None:
        floor = floor.with_hands(
            shoppers=sum(map(sum, usual)) * asks_share, hours=crew.hours + owner_hours
        )
    if options.stretched_mistakes:
        hours, whole = usual_loads(
            seed,
            store.store_id,
            crew,
            year,
            usual,
            open_hour=store.open_hour,
            asks_share=asks_share,
            minutes_each=floor.minutes_each,
        )
        by_hour = stretched(seed, store.store_id, hours)
        by_day = stretched(seed, store.store_id, whole)
    everybody = tuple(people(crew, seed, store.store_id, first_day, last_day))
    able, usually = None, 1.0
    if options.able_staff:
        able = able_staff(seed, store.store_id)
        at_first = [one.person_id for one in everybody if one.works_on(first_day)]
        hours_of = {name: crew.hours / len(at_first) for name in at_first} | {OWNER: owner_hours}
        usually = usual_skill(able, seed, store.store_id, hours_of, crew.leaves_a_year)
    thin, hours_a_day, can, covered = None, (), None, 0.0
    if options.thin_floor or options.paid_cover:
        a_year = shifts_of_a_year(
            seed, store.store_id, crew, year, usual, open_hour=store.open_hour
        )
    if options.thin_floor:
        thin, hours_a_day = thin_floor(seed, store.store_id), usual_hours(a_year)
    if options.paid_cover:
        can = owner_can(seed, store.store_id)
        whole = [min(a_year) + timedelta(n) for n in range((max(a_year) - min(a_year)).days + 1)]
        covered = cover_hours({day: a_year.get(day, ()) for day in whole}, can) / len(a_year)
    return WorldStaff(
        seed,
        store.store_id,
        store.open_hour,
        crew,
        usual,
        everybody,
        floor=floor,
        able=able,
        usual_skill=usually,
        thin=thin,
        usual_hours=hours_a_day,
        owner_can=can,
        usual_cover=covered,
        by_hour=by_hour,
        by_day=by_day,
        boxes=boxes_wait(seed, store.store_id) if options.boxes_wait else None,
        steady=steady_hours(seed, store.store_id) if options.steady_hours else None,
        tires=tired_owner(seed, store.store_id) if options.tired_owner else None,
    )


def _share_who_ask(wants: WorldDemand) -> float:
    """Of a store's visitors, the share who take somebody's time on a day without discounts."""
    if wants.types is None:
        return wants.policy.conversion
    kinds = wants.types.policies(wants.policy)
    shares = dict(zip(KINDS, wants.types.shares, strict=True))
    asks = sum(shares[kind] * min(1.0, rule.conversion) for kind, rule in kinds.items())
    return asks + (1 - asks) * wants.types.tries


def world_store(
    seed: int,
    index: int,
    first_day: date,
    days: int,
    options: WorldOptions = WorldOptions(),
    *,
    instead: Sequence[str] = (),
) -> StoreScenario:
    """Generate one store and everything a run needs to know about it.

    With line_sheets, instead has styles that this owner was shown and passed over, and that they
    now take for their place in the range. All else stays as it is.

    The same seed and index always give the same store. first_day matters too: the world
    builds the assortment, with its launch days, around the day the run starts.
    """
    if instead and not (options.line_sheets and options.collections):
        raise ValueError("only who is shown more than they take can take something else instead")
    place, index = index, _number_of_the_shop(seed, index, first_day, options)
    store = _profile(seed, index, options)
    informed_opening, demand, habits, range_rule = _range_rule(seed, store, options)
    winters = climate(seed, store) if options.departments else None
    closed = closed_days(seed, store, first_day, days, options)
    opening = catalog(seed, store, first_day, options.styles, **range_rule)
    if options.brand_taste:
        opening = _made_by(seed, habits, opening)
    # With steady_start a small shop has fewer shoes for the same money, and a whole style can be
    # missing from its range (catalog.py, _for_the_same_money). The others keep their numbers and
    # the collections are numbered and sized by the styles that were drawn. That number is the
    # one of the range without the setting.
    drawn = opening
    if options.steady_start:
        drawn = catalog(
            seed, store, first_day, options.styles, **(range_rule | {"steady_start": False})
        )
    rows = opening
    left: Sequence[Variant] = []  # shown for the collections and not taken
    # Without an owner nobody orders ahead, and the brands show their styles as they did.
    ahead = options.season_orders and options.buying
    if options.collections:
        # The same rows, and after them the styles that the store hears of during the run.
        days_of_news = _days_of_news(first_day, days, closed)
        rows = catalog(
            seed,
            store,
            first_day,
            options.styles,
            **range_rule,
            instead=instead,
            passed=left,
            # The earliest that a style is shown before it is on sale.
            days=days_of_news + (CLOSES_DAYS[1] + SHOWS_DAYS[1] if ahead else 0),
            collections=True,
            renews=_renews(seed, store.store_id, options),
            when_the_trade_delivers=options.trades_calendar,
            for_the_cold=winters.for_the_cold if options.trades_calendar and winters else 0.5,
        )
        if options.brand_taste:
            rows = _made_by(seed, habits, rows)
            left = _made_by(seed, habits, left)
        if ahead:
            left = _shown_before_the_book_closes(seed, left, first_day, days_of_news)
            rows = _shown_before_the_book_closes(seed, rows, first_day, days_of_news)
    opening_appeal = None
    if options.demand_habits:
        opening_appeal = range_appeal(seed, store, rows, first_day, demand)
    # What may go wrong in this store: what the run allows, less what its own rules take away.
    operations = OperationRules(
        returns=options.returns,
        shrinkage=options.shrinkage,
        receipt_errors=options.receipt_errors,
        late_entries=options.late_entries,
    )
    if options.store_operation_rules:
        # With exchanges a shop that swaps no size takes nothing back at all, so more of them do
        # not: the same ones as without it, and some more.
        own = operation_rules(seed, store.store_id, swaps=options.exchanges)
        operations = own.allowed_by(operations)
    breakages = writes_off(seed, store.store_id) if options.writes_off else None
    troubles = DrawnTroubles(
        seed=seed,
        store_id=store.store_id,
        **asdict(operations),
        sellable_share=demand.sellable_share,
        habits=record_habits(seed, store.store_id) if options.record_habits else None,
        to_the_moment=options.exchanges,
        writes_off=None
        if breakages is None
        else partial(is_written_off, breakages, seed, store.store_id),
    )
    interim = troubles.settings()
    # What the store really got, where the options alone do not say it.
    resolved: dict[str, object] = {
        # Of the opening range. What collections add is counted apart.
        "styles": len({row.style_id for row in opening}),
        "informed_opening": informed_opening,
        "trends": options.trends,
        "price_replay": options.price_replay,
    } | _range_settings(seed, index, store, options, habits)
    if options.steady_start:
        # The styles of the range as it was drawn. The shop opens with "styles" of them, and a
        # style number below this one is of the opening range.
        resolved["styles_drawn"] = len({row.style_id for row in drawn})
    if options.smallest_shop or options.largest_shop:
        resolved["shop_limits"] = {
            "smallest_year_cents": smallest_year_cents(seed) if options.smallest_shop else None,
            "largest_year_cents": largest_year_cents(seed) if options.largest_shop else None,
            # The place in the run. source["index"] is another number when it was drawn again.
            "place": place % AGAIN,
        }
    if options.collections:
        resolved["collections"] = _collections_settings(seed, store, rows[len(opening) :], options)
    if options.demand_habits:
        resolved["demand_habits"] = asdict(demand)
    if options.store_calendar and options.conditions:
        calendar = asdict(_calendar(seed, store, options))
        resolved["store_calendar"] = {
            name: list(value) if isinstance(value, tuple) else value
            for name, value in calendar.items()
            if value is not None or name not in ("months", "usual_months")
        }
    if options.place_year:
        of_the_place = place_year(seed, store, winters.winter)
        resolved["place_year"] = {
            name: list(value) if isinstance(value, tuple) else value
            for name, value in asdict(of_the_place).items()
        }
    if habits is not None:
        resolved["catalog_habits"] = _catalog_settings(habits)
    if options.line_sheets:
        resolved["line_sheets"] = asdict(range_rule["sheets"]) | {"instead": list(instead)}
    if options.brand_taste:
        resolved["brand_taste"] = asdict(brand_taste(seed)) | {
            "standing": {
                name: standing_of(seed, store.store_id, name)
                for name in sorted({row.supplier_id for row in rows})
            }
        }
    begins = None
    if options.new_openings:
        begins = new_opening(seed, store.store_id)
        # null for a shop that exists already. Hidden, as is everything here.
        resolved["new_openings"] = None if begins is None else asdict(begins)
    rules = _traffic_rules(seed, store, options)
    if rules is not None:
        resolved["traffic_rules"] = asdict(rules)
    # Drawn together, because both have a say in whether a discount moves anybody.
    shoppers, products = markdown_profile(
        seed,
        store,
        store_product_rules=options.store_product_rules,
        markdown_response_share=options.markdown_response_share,
    )
    if options.sound_returns:
        takes_back = return_rule(seed, store.store_id)
        shoppers = replace(shoppers, return_probability=takes_back.rate)
        resolved["sound_returns"] = asdict(takes_back)
    if products is not None:
        resolved["product_rules"] = asdict(products) | {"mix": list(products.mix)}
        # Either of the two can take trends away, and this says what the store really got.
        resolved["trends"] = options.trends and products.trends
    if options.store_operation_rules:
        resolved["operation_rules"] = asdict(operations)
    if options.record_habits:
        resolved["record_habits"] = troubles.habits_at_work()
    # Who comes in to buy. Whatever depends on how much the store sells still goes by shoppers.
    two, buyers = None, shoppers
    if options.baskets:
        two = baskets(seed, store)
        buyers = two.buyers(shoppers)
        resolved["baskets"] = asdict(two)
    makes_do_with = None
    if options.next_size:
        makes_do_with = next_size(seed, store, half_sizes=options.size_runs)
        resolved["next_size"] = asdict(makes_do_with)
    wall_rule = None
    if options.on_the_wall:
        wall_rule = on_the_wall(seed, store.store_id)
        resolved["on_the_wall"] = asdict(wall_rule)
    forgets = None
    if options.moves_on:
        forgets = moves_on(seed, store.store_id, demand.range_pull)
        resolved["moves_on"] = asdict(forgets)
    broken = None
    if options.broken_runs:
        broken = broken_runs(seed, store.store_id)
        resolved["broken_runs"] = asdict(broken)
    memory = None
    if options.lost_shoppers:
        rule = lost_shoppers(seed, store.store_id)
        memory = WorldMemory(seed, store.store_id, rule, store.weekly_visits * buyers.conversion)
        # In a store whose shoppers never stay away nobody asks how long that would last.
        resolved["lost_shoppers"] = asdict(rule) | (
            {} if rule.strength else {"half_life_days": None}
        )
    reasoned = None
    if options.reasoned_sales:
        reasoned = reasoned_sales(seed, store.store_id, ladder=options.sale_ladder)
    if options.reasoned_sales:
        # null for an owner who is always on sale.
        resolved["reasoned_sales"] = None if reasoned is None else asdict(reasoned)
    types = shopper_types(seed, store.store_id) if options.shopper_types else None
    if types is not None and options.sound_returns:
        types = return_rule(seed, store.store_id).types(types)
    if types is not None:
        shares = dict(zip(KINDS, types.shares, strict=True))
        resolved["shopper_types"] = asdict(types) | {"shares": shares}
    patience = None
    if options.patient_shoppers:
        waits = patient_shoppers(seed, store.store_id)
        resolved["patient_shoppers"] = asdict(waits)
        kinds = {None: shoppers} if types is None else types.policies(shoppers)
        patience = WorldPatience(
            seed,
            store.store_id,
            waits,
            moved={kind: moved_by_a_discount(rule, products) for kind, rule in kinds.items()},
            launches=tuple(row.launch for row in rows),
        )
    hope = None
    if options.comes_again:
        again = comes_again(seed, store.store_id)
        resolved["comes_again"] = asdict(again)
        hope = WorldHope(seed, store.store_id, again)
    fit_of = None
    if options.runs_small:
        how = fitting(seed, store.store_id)
        styles_fit = fits(seed, store, dict.fromkeys(row.style_id for row in rows))
        # All of it is hidden. A style that is true to size is not listed.
        resolved["runs_small"] = {
            "fitting": asdict(how),
            "fits": {name: asdict(fit) for name, fit in styles_fit.items() if fit.needs},
        }
        by_size = {row.variant_id: styles_fit[row.style_id] for row in rows}
        fit_of = WorldFits(seed, store.store_id, how, by_size, sizes_beside(rows))
    swaps = None
    if options.exchanges:
        for_the_size = exchanges(seed, store)
        resolved["exchanges"] = asdict(for_the_size)
        swaps = WorldExchanges(seed, store.store_id, for_the_size, sizes_beside(rows), fit_of)
    till = None
    if options.wrong_rings:
        share = wrong_share(seed, store.store_id)
        resolved["wrong_rings"] = share
        till = WorldTill(seed, store.store_id, share, all_alike(rows))
    shop_floor = opening_record = None
    if options.wrong_boxes:
        share = wrong_box_share(seed, store.store_id, shoes=store.segment != "apparel")
        resolved["wrong_boxes"] = share
        shop_floor = WorldFloor(seed, store.store_id, share, all_alike(rows))
    past = options.old_street and not is_new_opening(seed, store.store_id)
    loss = None
    if options.lasting_loss and not past:
        loss = lasting_loss(seed, store.store_id, first_day)
    if past:
        resolved["old_street"] = _written_street(seed, store.store_id, first_day, days)
    if options.lasting_loss:
        # Also when it begins after the run, so that a longer run says the same.
        resolved["lasting_loss"] = None if loss is None else _written_loss(loss)
    times = economy(seed, store.store_id, first_day) if options.economy else None
    if times is not None:
        resolved["economy"] = _plain(asdict(times)) | {
            "slumps": [
                _plain(asdict(slump))
                for slump in slumps(seed)
                if slump.ends + timedelta(days=slump.recovers_days) >= first_day
                and slump.begins <= first_day + timedelta(days=days)
            ]
        }
    around = neighbours(seed, store.store_id, first_day) if options.neighbours else None
    if around is not None:
        resolved["neighbours"] = _plain(asdict(around))
    window = sale_draws(seed, store.store_id) if options.sale_draws else None
    if window is not None:
        resolved["sale_draws"] = asdict(window)
    dates = known_dates(seed, store.store_id, store.currency) if options.known_dates else None
    if dates is not None:
        resolved["known_dates"] = _plain(asdict(dates))
    hours = None
    if options.opening_hours:
        kind = owner_type(seed, store.store_id) if options.owner_types else None
        hours = opening_hours(seed, store.store_id, kind)
    if hours is not None:
        resolved["opening_hours"] = asdict(hours)
    dearer: dict[str, tuple[Rise, ...]] = {}
    if options.price_rises and options.buying:
        dearer = _new_price_lists(seed, store, rows, first_day, days)
        resolved["price_rises"] = {
            style: [{"day": rise.day.isoformat(), "bps": rise.bps} for rise in found]
            for style, found in dearer.items()
        }

    def listed(row: Variant) -> VariantInfo:
        return VariantInfo(
            variant_id=row.variant_id,
            style_id=row.style_id,
            color=row.color,
            size=row.size,
            size_index=row.size_index,
            supplier_id=row.supplier_id,
            launch_day=row.launch,
            cost_cents=row.cost_cents,
            list_price_cents=_tag(row, options).price_cents,
            announced_day=row.announced,
            new_prices=_new_prices(
                _tag(row, options), dearer.get(row.style_id, ()), habits or USUAL_CATALOG
            ),
        )

    variants = tuple(listed(row) for row in rows)
    took = {place_of(row.style_id): row.style_id for row in rows} if options.line_sheets else {}
    # For how many days after the first one a launch is still of the opening range.
    launch_days = 0 if options.steady_start else LAUNCH_DAYS
    known_seasons, not_spent = None, 0
    if options.core_styles:
        profiles = {
            (row.style_id, row.color): product_lifecycle(
                seed,
                store.store_id,
                row.style_id,
                row.color,
                products.mix if products else None,
                spread=demand.appeal_spread,
                pace=demand.ageing_pace,
            )
            for row in rows
        }
        launches = {(row.style_id, row.color): row.launch for row in rows}
        until = first_day + timedelta(days=launch_days)
        known_seasons = style_seasons(seed, store.store_id, profiles, launches, first_day, until)
        if options.goods:
            known_seasons = in_the_trades_seasons(
                *(seed, store.store_id, known_seasons, launches, first_day),
                all_of_them=options.trades_calendar,
                for_the_cold=0.5 if winters is None else winters.for_the_cold,
            )
        styles = {style for style, _ in profiles}
        resolved["core_styles"] = asdict(known_seasons.rule) | {
            "core": len(known_seasons.core),
            "seasonal": len(styles - known_seasons.core),
            "called_core": len(known_seasons.called_core),
        }
        # Nobody opens with a full stock of what sells half a year later, and who opens today with
        # none of it. What it would have cost is still in the bank.
        just_opened = options.new_openings and is_new_opening(seed, store.store_id)
        drawn_rows = rows
        rows = stock_in_season(
            rows, wanted_by_the_owner(known_seasons, first_day, just_opened=just_opened)
        )
        not_spent = not_spent_cents(drawn_rows, rows)
        if options.settled_mix and not just_opened:
            rows = _where_it_sells(seed, store, rows, habits, known_seasons, first_day)
        opening = rows[: len(opening)]
    # What the shoppers go by. The owner has the seasons without what is hidden here.
    shoppers_seasons, carries = known_seasons, None
    if options.carry_over or options.next_versions:
        style_launches = {style: day for (style, _), day in launches.items()}
        replaced = {}
        if options.next_versions:
            brands = {row.style_id: row.supplier_id for row in rows}
            replaced = next_versions(
                *(seed, store.store_id, known_seasons.core, brands),
                *(style_launches, first_day, until),
            )
        if options.carry_over:
            carries = carry_rule(seed, store.store_id)
        shoppers_seasons = ageing_seasons(
            *(seed, store.store_id, known_seasons),
            {item: profile.shape for item, profile in profiles.items()},
            launches,
            first_day,
            rule=carries,
            replaced=replaced,
        )
        if options.older_range and not just_opened:
            # New shoes that go with a season, of all that do. The rest sells all year.
            seasonal = 1 - core_rule(seed, store.store_id).core_share
            new = _renews(seed, store.store_id, options).renewed_share
            years = years_there(
                seed,
                store.store_id,
                {i: k for i, k in shoppers_seasons.keeps.items() if launches[i] == first_day},
                min(1.0, new / seasonal) if seasonal else 1.0,
            )
            shoppers_seasons = with_older_ones(shoppers_seasons, years)
            resolved["older_range"] = {"/".join(item): n for item, n in years.items()}
        if carries is not None:
            resolved["carry_over"] = asdict(carries) | {
                "keeps": {"/".join(i): part for i, part in shoppers_seasons.keeps.items()}
            }
        if options.next_versions:
            resolved["next_versions"] = {
                style: asdict(gone) | {"day": gone.day.isoformat()}
                for style, gone in replaced.items()
            }
    stock_of = None
    if options.supplier_stock:
        stock_of = {
            name: supplier_stock(seed, name) for name in sorted({row.supplier_id for row in rows})
        }
        last_day = first_day + timedelta(days=days - 1)
        resolved["supplier_stock"] = _stock_settings(seed, stock_of, rows, last_day)
    if breakages is not None and operations.shrinkage:
        resolved["writes_off"] = asdict(breakages)
    # What is really there on the first morning, and what the record says of it.
    opening_units = {
        row.variant_id: round(row.opening_units * options.stock_multiplier) for row in rows
    }
    # The owner's side goes by the stock as it was drawn, before stock_multiplier.
    counted = {row.variant_id: row.opening_units for row in rows}
    if options.wrong_boxes and not is_new_opening(seed, store.store_id):
        lost_a_day = 0.0  # what never vanishes in the run has not vanished before it
        if operations.shrinkage:
            lost_a_day = (
                record_habits(seed, store.store_id).daily_loss_chance
                if options.record_habits
                else daily_loss_chance(seed, store.store_id)
            )
        says = partial(
            _record_at_first,
            seed,
            store,
            first_day,
            [row for row in rows if row.launch <= first_day],
            share=shop_floor.share,
            asks_a_week=store.weekly_visits * shoppers.conversion,
            lost_a_day=lost_a_day,
        )
        opening_record = says(opening_units)
        counted = opening_record if counted == opening_units else says(counted)
    ears = None
    if options.owner_hears:
        asks_a_day = store.weekly_visits * shoppers.conversion / 7
        hears = hears_rule(seed, store.store_id)
        if options.adviser == "notes":
            # The owner hears what they would have heard. Only now it is also written down.
            hears = replace(hears, notebook=True)
        near = _beside(rows)
        if options.size_runs:  # half sizes, and no step from the largest size to a wide one
            near = {
                name: tuple(size for size in (two.below, two.above) if size is not None)
                for name, two in sizes_beside(rows).items()
            }
        ears = Ears(seed, store.store_id, hears, near, asks_a_day)
    stock = None
    if options.stock_costs:
        there = [row for row in opening if row.launch <= first_day]
        stock = stock_rule(seed, store.store_id, sum(row.opening_units for row in there))
        usual_at_cost = sum(row.opening_units * row.cost_cents for row in there)
    back_office = costs = None
    if options.buying:
        owner = owner_type(seed, store.store_id) if options.owner_types else None
        # Both are worked out from the opening range, before stock_multiplier, so that asking about
        # another opening stock does not change what is in the bank or what suppliers agreed to.
        # A style that arrives later is not there yet when the store opens its account.
        opening_cash = opening_cash_cents(opening)
        if options.cash_for_range:
            floor = CASH_UNITS_OF_EACH_SIZE * sum(row.cost_cents for row in opening)
            opening_cash = max(opening_cash, floor)
            resolved["opening_cash_floor_cents"] = floor
        # An older shop has seen what it sells of all that is asked for, and with hopes_in_sales a
        # new one hopes for sales.
        plans = 1.0
        if options.hopes_in_sales or (
            options.plans_by_sales and not is_new_opening(seed, store.store_id)
        ):
            plans = SOLD_OF_ASKED_NOW
        planned_units = store.weekly_visits * shoppers.conversion * plans
        planned_units *= (habits or USUAL_CATALOG).traffic_guess
        shelves = first_units = None
        if options.level_shelves:
            shelves = level_shelves(seed, store.store_id, owner)
            first_units = usual_depth(opening, first_day)
            start = start_cents(shelves, opening, first_day, planned_units)
            opening_cash = max(opening_cash, start)
            resolved["start_money_cents"] = start
        spare = None
        if options.stocks_as_meant:
            spare = spare_pct(_place(seed, store, options))
            resolved["stocks_as_meant"] = {"place": _place(seed, store, options)}
        pack_limit = None
        if options.split_packs:
            pack_limit = opening_pack_limit(opening, first_day, cash_cents=opening_cash)
        others = takes = margin = breaks = None
        every_month = as_rent = 0
        deals = None
        if options.closeouts:
            deals = deal_habits(seed, store.store_id)
            resolved["closeouts"] = {
                "owner": asdict(deals),
                "brands": {
                    name: offer_habits(seed, name).closeouts_a_year
                    for name in sorted({row.supplier_id for row in rows})
                },
            }
        if options.booking_discount or options.brand_swaps:
            resolved["brand_deals"] = {
                "owner": asdict(deal_habits(seed, store.store_id)),
                "brands": {
                    name: asdict(offer_habits(seed, name))
                    for name in sorted({row.supplier_id for row in rows})
                },
            }
        leaving = None
        if options.owner_leaves:
            if not is_new_opening(seed, store.store_id):
                leaving = leaves(seed, store.store_id, first_day)
            resolved["owner_leaves"] = _plain(leaving and asdict(leaving))
        slow = None
        if options.slow_shoes:
            slow = slow_shoes(seed, store.store_id)
            resolved["slow_shoes"] = asdict(slow)
        remembers = None
        if options.year_memory:
            remembers = year_memory(seed, store.store_id)
            resolved["year_memory"] = asdict(remembers)
        planned_week_cents = goods = 0.0
        pay_plan = None
        if options.owner_pay or options.season_orders:
            # The goods of a usual week, by the owner's own plan.
            goods = _goods_a_week(opening, first_day, planned_units)
        if options.fixed_costs:
            # A share of what the owner expects to earn, so what will not come back counts in full.
            keep = shoppers if operations.returns else replace(shoppers, return_probability=0.0)
            costs = fixed_costs(seed, store, opening, keep, habits=habits or USUAL_CATALOG)
            # A new opening goes by what its owner hoped, and never saw a year of it.
            knows = 1.0
            if options.hopes_in_sales or (
                options.fits_its_sales and not is_new_opening(seed, store.store_id)
            ):
                knows = REALLY_SELLS
            if options.costs_of_sales:
                # The same shop with another rent and other wages. All that follows takes these:
                # the money kept back in the bank, the owner's pay and what an owner in trouble
                # tries. Which shops are new openings is hidden.
                costs = costs_of_sales(
                    seed, store, costs, opening, keep, habits=habits or USUAL_CATALOG
                )
            # A cheap place and few staff come off whatever rent and wages were drawn.
            if options.price_levels:
                asks = price_level(seed, store.store_id)
                resolved["price_levels"] = asdict(asks)
                costs = replace(
                    costs,
                    rent_cents=round(costs.rent_cents * asks.rent / 1000) * 1000,
                    wages_cents=round(costs.wages_cents * asks.wages),
                )
            if options.costs_of_sales:
                if options.hopes_in_sales and is_new_opening(seed, store.store_id):
                    costs = signed_for_sales(costs)
                if options.sound_shops and not is_new_opening(seed, store.store_id):
                    full = sum(row.opening_units * row.price_cents for row in opening)
                    paid = sum(row.opening_units * row.cost_cents for row in opening)
                    sells = usual_week_cents(store, opening, keep, hoped=False) * knows
                    on_top = 0
                    if options.overheads and not costs.wages_cents:
                        on_top = overheads(seed, store.store_id, week_cents=sells)
                    costs = sound_costs(
                        seed,
                        store.store_id,
                        costs,
                        week_cents=sells,
                        tag_margin=1 - paid / full if full else 0.5,
                        on_top_cents=on_top,
                    )
                resolved["costs_of_sales"] = {"new_opening": is_new_opening(seed, store.store_id)}
            if stock is not None:
                # Rent and wages were drawn to be all that it costs to be there. What a usual stock
                # costs to keep is part of that, so it comes off, or every shop would pay it twice.
                costs = without_keeping(costs, stock, usual_at_cost)
            if options.overheads:
                sells = usual_week_cents(store, opening, keep, hoped=False) * knows
                every_month = overheads(seed, store.store_id, week_cents=sells)
                costs = wages_without(costs, every_month)
                opening_cash += round(every_month * costs.months_in_bank)
                resolved["overheads"] = {"a_month_cents": every_month}
            if options.mishaps:
                breaks = mishaps(seed, store.store_id)
                if not costs.rent_cents:
                    sells = usual_week_cents(store, opening, keep, hoped=False) * knows
                    as_rent = round(A_USUAL_RENT * sells * 365 / 7 / 12)
                costs = replace(costs, rent_cents=rent_without(breaks, costs.rent_cents))
                resolved["mishaps"] = asdict(breaks)
            if (
                options.price_levels
                and options.sound_shops
                and not is_new_opening(seed, store.store_id)
            ):
                # Once all else is off it. A new opening signed for what its owner hoped.
                sells = usual_week_cents(store, opening, keep, hoped=False) * knows
                costs = real_rent(
                    seed,
                    store.store_id,
                    costs,
                    week_cents=sells,
                    cheap_place=asks.kind == "cheap place",
                )
            # Only now, or suppliers would agree to other packs because of the rent.
            opening_cash += costs.opening_reserve_cents
            margin = plans * expected_margin(store, opening, keep, habits=habits or USUAL_CATALOG)
            if options.other_costs:
                others = other_costs(seed, store.store_id, margin)
                if options.sound_shops:
                    sells = usual_week_cents(store, opening, keep, hoped=False) * knows
                    others = sound_loan(seed, store.store_id, others, week_cents=sells)
            if options.owner_pay:
                # Rent, wages and the loan of a usual week.
                loan_cents = 0 if others is None else others.loan_cents
                bills = weekly_cents(costs, loan_cents + every_month)
                left_by_plan = (margin - bills) / 7 * A_MONTH
                takes = owner_pay(seed, store.store_id, left_by_plan)
                if options.pay_by_books:
                    lives_on = lives_on_cents(seed, store.store_id)
                    pay_plan = PayPlan(lives_on_cents=lives_on, planned_cents=left_by_plan)
                    resolved["pay_by_books"] = asdict(pay_plan)
                # What the seasons to come will cost, at the depth of what is in season today.
                starts = {}
                if known_seasons is not None:
                    starts = {
                        item: season_of(day, known_seasons.rule.season_days, first_day)[0]
                        for item, day in known_seasons.begins.items()
                        if item[0] not in known_seasons.called_core
                    }
                in_season = [
                    row
                    for row in opening
                    if starts.get((row.style_id, row.color), first_day) <= first_day
                ]
                season_units = float(usual_depth(in_season, first_day) or 0)
                coming = goods_to_come(
                    rows, first_day, starts=starts, units=season_units, have=counted
                )
                # All that is in the bank, in the place of every sum above. The packs that
                # suppliers agreed to were worked out before, or they would go by the owner's pay.
                opening_cash = opening_cents(
                    takes,
                    first_day,
                    goods_cents=goods,
                    bills_cents=bills,
                    # By the record, for an owner knows nothing else.
                    stock_cents=sum(
                        counted[row.variant_id] * row.cost_cents
                        for row in opening
                        if row.launch <= first_day
                    ),
                    is_new=begins is not None,
                    coming_cents=season_cents(coming, goods_cents=goods),
                )
                planned_week_cents = goods + bills
        opening_cash += not_spent
        if options.stock_is_bought:
            more_cents = sum(
                (opening_units[row.variant_id] - row.opening_units) * row.cost_cents for row in rows
            )
            opening_cash -= more_cents
            resolved["stock_is_bought_cents"] = more_cents
        view = None
        if options.season_view:
            view = season_view(seed, store, _calendar(seed, store, options), owner)
        back_office = WorldBackOffice(
            seed=seed,
            store_id=store.store_id,
            currency=store.currency,
            first_day=first_day,
            rows=[_tag(row, options) for row in rows],
            opening_cash=opening_cash,
            pack_limit=pack_limit,
            markdowns=options.markdowns,
            campaigns=options.campaigns,
            stock_aware_buying=options.stock_aware_buying,
            adaptive_buying=options.adaptive_buying,
            seen_wait_buying=options.seen_wait_buying,
            wait_floor=options.wait_floor,
            buying_rule=options.buying_rule,
            owner_habits=options.owner_habits,
            supplier_habits=options.supplier_habits,
            first_buys_by_sales=options.first_buys_by_sales,
            flexible_launch=options.flexible_launch,
            partial_refills=options.partial_refills,
            sold_is_established=options.sold_is_established,
            cartons=options.cartons,
            supplier_bills=options.supplier_bills,
            pays_by_record=options.pays_by_record,
            range_drops=options.range_drops,
            late_patience=options.late_patience,
            style_markdowns=options.style_markdowns,
            markdown_steps=options.markdown_steps,
            careful_refills=options.careful_refills,
            style_seasons=known_seasons,
            last_years_sells=1.0 if carries is None else carries.owner_reckons,
            season_orders=options.season_orders,
            hits_again=options.hits_again,
            shared_shoppers=options.shared_shoppers,
            wanted_truly={item: profile.appeal for item, profile in profiles.items()}
            if options.seasonal_sells_out
            else None,
            size_runs=options.size_runs,
            level_shelves=shelves,
            one_back=options.one_back,
            owner=owner,
            first_units=first_units,
            spare_pct=spare,
            fixed_costs=costs,
            other_costs=others,
            breaks=breaks,
            rent_if_rented_cents=as_rent,
            every_month_cents=every_month,
            deals=deals,
            booking_discount=options.booking_discount,
            brand_swaps=options.brand_swaps,
            fills_gaps=options.fills_gaps,
            season_ends=options.season_ends,
            stock_rule=stock,
            sales_rule=reasoned,
            no_empty_signs=options.sale_draws,
            markdown_coin=options.markdown_coin,
            hears_as=0.0 if ears is None else ears.rule.taken_for,
            keeps_notebook=ears is not None and ears.notebook,
            adviser=options.adviser,
            always_follows=options.always_follows,
            expected_margin=margin,
            cuts_hours=options.cuts_hours,
            rescues=options.rescues,
            owner_pay=takes,
            new_opening=begins,
            planned_week_cents=planned_week_cents,
            planned_goods_cents=goods,
            pay_plan=pay_plan,
            slow_shoes=slow,
            year_memory=remembers,
            credit_line=options.credit_line,
            fair_beliefs=options.fair_beliefs,
            nearest_box=options.nearest_box,
            order_days=options.order_days,
            smallest_orders={
                name: smallest_order(seed, name, shoes=store.segment != "apparel")
                for name in sorted({row.supplier_id for row in rows})
            }
            if options.smallest_order
            else None,
            one_shipment=options.one_shipment,
            supplier_kinds=options.supplier_kinds,
            brand_turns=options.brand_turns,
            bad_spells=options.bad_spells,
            two_sellers=options.two_sellers,
            stock_counts=options.stock_counts,
            counts_are_work=options.counts_are_work,
            owner_evenings=options.owner_evenings,
            quiet_minutes_each=busy_floor(
                seed, store.store_id, shoes=store.segment != "apparel"
            ).minutes_each
            if options.quiet_hours
            else None,
            pays_first=options.pays_first,
            supplier_ends_it=options.supplier_ends_it,
            leaving=leaving,
            typed_in_later=options.boxes_wait
            and not boxes_wait(seed, store.store_id).booked_at_the_door,
            store=store,
            expected_buying=_expected_buying(opening, planned_units)
            if options.supplier_credit
            else None,
            # Not for a new opening: its suppliers do not know yet what it takes.
            planned_sales_cents=_planned_sales(opening, first_day, planned_units)
            if options.steady_start and begins is None
            else None,
            launch_days=launch_days,
            renews_its_range=options.collections
            and _renews(seed, store.store_id, options).a_year > 0,
            catalog_habits=habits,
            season_view=options.season_view,
            seasons=view,
            stock_of=stock_of,
            listed_later=listed_later(variants, first_day, closed),
            new_prices={v.variant_id: v.new_prices for v in variants if v.new_prices},
        )
        resolved |= back_office.settings()
        interim |= back_office.interim_settings()
    sorts = None
    if options.goods or options.tag_price:
        tags = {row.style_id: row.price_cents for row in rows}
        sorts = goods_of(
            seed,
            store,
            rows,
            shoppers_seasons if options.goods else None,
            first_day,
            {
                style: [
                    (rise.day, price_on(tags[style], found, rise.day, habits or USUAL_CATALOG))
                    for rise in found
                ]
                for style, found in dearer.items()
            },
            price_level=options.price_level,
            prices_matter=options.tag_price,
            price_elsewhere=options.price_elsewhere,
            own_label=(
                options.price_levels and price_level(seed, store.store_id).kind == "own label"
            ),
            appeal={
                (row.style_id, row.color): product_lifecycle(
                    seed,
                    store.store_id,
                    row.style_id,
                    row.color,
                    products.mix if products else None,
                    spread=demand.appeal_spread,
                    pace=demand.ageing_pace,
                ).appeal
                for row in rows
            },
            for_the_cold=0.5 if winters is None else winters.for_the_cold,
        )
        if winters is not None:
            minds = sorts.rule.weather * winters.minds_it
            sorts = replace(sorts, rule=replace(sorts.rule, weather=minds))
        if isinstance(shoppers_seasons, AgeingSeasons) and sorts.has_kinds:
            # Their seasons come from the goods then, and so does the one loss by age.
            sorts = replace(sorts, last_years=shoppers_seasons)
        sorts = replace(sorts, worn_range=options.worn_range)
        if options.winters:
            feels = {
                style: how_a_style_feels(seed, store.store_id, style, winters.winter)
                for style, kind in sorts.kinds.items()
                if kind == "cold"
            }
            sorts = replace(sorts, snow=feels, hard=winters.winter)
            resolved["winters"] = feels
        # All of it is hidden.
        resolved["goods"] = asdict(sorts.rule) | {"kinds": dict(sorts.kinds)}
        if sorts.elsewhere is not None:
            resolved["goods"]["elsewhere"] = dict(sorts.elsewhere)
    if options.able_staff:
        # More people come in who could be won and who would hear of something else. The staff win
        # and tell about as many as buy and hear of it without this.
        buyers = replace(
            buyers,
            conversion=could_be(buyers.conversion),
            substitution=could_be(buyers.substitution),
        )
        if types is not None:
            types = replace(types, swaps=could_be(types.swaps))
        if makes_do_with is not None:
            makes_do_with = replace(makes_do_with, takes_it=could_be(makes_do_with.takes_it))
        if two is not None and two.second_wish:
            # Who asks for a second thing anyway needs nobody to speak of it, so they stay as many.
            wish = could_be(two.second_wish)
            two = replace(two, second_wish=wish, anyway=two.anyway * two.second_wish / wish)
    school = None
    if winters is not None:
        sold = departments(seed, store)
        truly = {
            style: department_of(seed, store, sold, style, kind)
            for style, kind in sorts.kinds.items()
        }
        children = {row.style_id for row in rows if row.size.startswith("kids")}
        school = School(seed, store, sold, truly, frozenset(children))
        # Hidden too. What the clerk typed is in no table yet (DEPARTMENTS.md).
        resolved["departments"] = {
            "mix": dict(sold.mix),
            "for_school": dict(sold.for_school),
            "for_children": sold.for_children,
            "winter": winters.winter,
            "truly": truly,
        }
    if options.size_runs:
        resolved["size_runs"] = asdict(size_runs(seed, store))
    wants = WorldDemand(
        seed,
        store,
        # At the prices of the first day: no shopper minds a new list (PRICE-RISES.md).
        rows,
        buyers,
        options,
        rules,
        products,
        demand,
        opening_appeal,
        loss,
        types,
        shoppers_seasons,
        two,
        next_size=makes_do_with,
        past=past,
        beside={} if makes_do_with is None else sizes_beside(rows),
        fits=fit_of,
        stock_of=stock_of,
        begins=begins,
        first_day=first_day,
        goods=sorts,
        school=school,
        times=times,
        around=around,
        hours=hours,
        dates=dates,
        window=window,
    )
    if options.worn_range:
        wants = replace(wants, opening=wants.range_on(first_day))
    crew = None
    if options.staff_roster:
        sells = usual_week_cents(
            store,
            opening,
            shoppers if operations.returns else replace(shoppers, return_probability=0.0),
            habits=habits or USUAL_CATALOG,
            hoped=False,
        )
        if options.hopes_in_sales or (
            options.fits_its_sales and not is_new_opening(seed, store.store_id)
        ):
            sells *= REALLY_SELLS
        crew = _staff(
            seed, wants, first_day, days, options, weekly_cents(replace(costs, rent_cents=0)), sells
        )
        resolved |= crew.settings()
        if options.counts_are_work and crew.team.paid_hours:
            back_office = replace(back_office, hour_cents=crew.team.hour_costs_cents)
        if options.paid_cover:
            back_office = replace(back_office, cover=partial(crew.cover_cents, closed))
            resolved["paid_cover"] = {"owner_can": crew.owner_can, "usual_cover": crew.usual_cover}
    places = None
    if options.wall_room:
        shown = {shoe_of(row.variant_id) for row in rows if row.opening_units > 0}
        places = WorldPlaces(
            wall_room(seed, store.store_id, len(shown)),
            {row.variant_id: row.launch for row in rows},
        )
        resolved["wall_room"] = asdict(places.rule)
    source = {
        "generator": "world",
        "seed": seed,
        "index": index,
        "options": asdict(options),
        "resolved": resolved,
    }
    if interim:
        note = "INTERIM: chosen by the runtime until simulate/world/ generates them"
        source["interim"] = {"note": note, **interim}
    return StoreScenario(
        store=store,
        first_day=first_day,
        days=days,
        opening_units=opening_units,
        opening_record=opening_record,
        price_cents={row.variant_id: _tag(row, options).price_cents for row in rows},
        launch_day={row.variant_id: row.launch for row in rows},
        demand=wants,
        memory=memory,
        wall=None
        if wall_rule is None
        else WorldWall(*(seed, store.store_id, wall_rule, wants), broken=broken, forgets=forgets),
        wall_places=places,
        patience=patience,
        hope=hope,
        exchanges=swaps,
        till=till,
        floor=shop_floor,
        ears=ears,
        adviser_knows_all=options.adviser == DIAGNOSIS and back_office is not None,
        room=None if stock is None else BackRoom(seed, store.store_id, stock),
        crowd_loss=None if loss is None else CrowdLoss(**asdict(loss)),
        source=source,
        variants=variants,
        # Nobody has a place in mind for a shoe of a collection that the shop has not heard of.
        passed_over=tuple(
            (listed(row), took[place_of(row.style_id)])
            for row in left
            if place_of(row.style_id) in took
        ),
        back_office=back_office,
        closed_days=closed,
        troubles=troubles
        if troubles is None or not options.sound_returns
        else replace(troubles, takes_worn=return_rule(seed, store.store_id).takes_worn),
        crew=crew,
    )
