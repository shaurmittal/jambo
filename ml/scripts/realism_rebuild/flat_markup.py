"""A diagnostic, not a setting: every tag moved toward the shop's own middle markup on its cost.

    uv run python /path/to/flat_markup.py NAME SEED SHARE [--jobs N] [--stores N] [--days N]
                                          [--rebuilt]

Run from ml/ of a checkout of shaurya/mend-price-kink. An independent review of that mend found
that, by the rule alone, an owner who puts every tag at the shop's middle markup times the shoe's
cost wins margin in every shop. This tries the plan in whole shops. SHARE is how far each tag
goes: 1 is all the way, 0.5 half way on a ratio scale, 0 nowhere. With 0 the rows must equal the
paired tool's own, which is the check that this file changes nothing else.

It works as `price_level` does, one level for each style: the shoppers know the tags the shop was
drawn with, the back office and the till get the new ones. In this process only. Rows go where
the paired tool keeps its rows. Nothing in the simulator is changed.
"""

import json
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date

from jambo_ml.simulate import assembly
from jambo_ml.simulate.audit import paired
from jambo_ml.simulate.world import goods as goods_module

JOINED = (
    "goods tag_price local_trade stock_costs floor_staff owner_time owner_hears sound_shops "
    "sound_returns reasoned_sales stock_is_bought trades_calendar departments size_runs "
    "carry_over next_versions"
).split()


def given(flag: str, otherwise: int) -> int:
    return int(sys.argv[sys.argv.index(flag) + 1]) if flag in sys.argv else otherwise


NAME, SEED, SHARE = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
MARKUP = {"of_this_shop": 0.0}  # set for each shop before it is built: one shop at a time
theirs_tag, theirs_priced = assembly._tag, goods_module.Goods.priced


def moved(tag: float, usual: float) -> float:
    """The tag, SHARE of the way to the usual price on a ratio scale."""
    return tag * (usual / tag) ** SHARE


def flat_tag(row: assembly.Variant, options: assembly.WorldOptions) -> assembly.Variant:
    row = theirs_tag(row, options)
    usual = MARKUP["of_this_shop"] * row.cost_cents
    return replace(row, price_cents=max(1, round(moved(row.price_cents, usual))))


def flat_priced(
    self: goods_module.Goods,
    today: date,
    item: tuple[str, str],
    discount_bps: int,
    hunter: bool = False,
    *,
    used_to: dict | None = None,
) -> float:
    """`Goods.priced`, with this style's own level in the place of `price_level`."""
    style = item[0]
    known = self.tag(style, today)
    usual = self.usual_markup * self.costs[style]
    tag = self.price_level * known * moved(self.tags[style], usual) / self.tags[style]
    no_news = 0.0 if used_to is None else used_to.get(item, 0.0)
    known *= 1 - no_news / 10_000
    asked = goods_module.asked_factor(self.rule, tag, usual, discount_bps, known, hunter)
    return asked / self.at_first


def one_shop(job: tuple[int, int, int, assembly.WorldOptions]) -> dict[str, object]:
    seed, index, days, options = job
    assembly._tag, goods_module.Goods.priced = theirs_tag, theirs_priced
    drawn = assembly.world_store(seed, index, paired.FIRST_DAY, days, options)
    MARKUP["of_this_shop"] = drawn.demand.goods.usual_markup
    assembly._tag, goods_module.Goods.priced = flat_tag, flat_priced
    return paired.one_shop(job)


if __name__ == "__main__":
    if "--rebuilt" in sys.argv:  # the whole rebuilt world, on a base that has the name
        from jambo_ml.simulate.audit.dice import REBUILT

        options = paired.options_with([], REBUILT)
    else:
        options = paired.options_with([f"{x}=true" for x in JOINED])
    stores, days = given("--stores", 12), given("--days", 365)
    todo = [(SEED, i, days, options) for i in range(stores)]
    fork = multiprocessing.get_context("fork")
    with ProcessPoolExecutor(given("--jobs", 3), mp_context=fork) as pool:
        rows = list(pool.map(one_shop, todo))
    paired.FOLDER.mkdir(parents=True, exist_ok=True)
    (paired.FOLDER / f"{NAME}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(NAME, "share", SHARE, "units", sum(r["units"] for r in rows), "shops", len(rows))
