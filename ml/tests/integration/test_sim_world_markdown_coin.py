"""The coin for first markdowns, in a run (world/markdown_coin.py)."""

from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_batch, run_stores
from jambo_ml.simulate.storage.parquet import read_hidden, write_run
from jambo_ml.simulate.world.markdown_steps import shoe_of

FIRST, DAYS = date(2026, 1, 5), 240
# Without campaigns a price that is not the list price is a markdown.
OWNERS = {
    "each size by itself": {},
    "whole shoes, in steps": {"style_markdowns": True, "markdown_steps": True},
    "for a reason": {
        "core_styles": True,
        "goods": True,
        "reasoned_sales": True,
        "sale_ladder": True,
        "tag_price": True,
        "sale_draws": True,
    },
}


@lru_cache
def lived(owner: str, coin: bool = True):  # noqa: ANN201
    options = WorldOptions(campaigns=False, markdown_coin=coin, **OWNERS[owner])
    scenario = world_store(5003, 1, FIRST, DAYS, options)
    ((observed, hidden),) = run_stores(run_id="coin", scenarios=[scenario])
    return observed, hidden


def changes(observed) -> dict[str, list[tuple[date, int]]]:  # noqa: ANN001
    found = {}
    for row in observed.price_changes:
        found.setdefault(shoe_of(row.variant_id), []).append((row.day, row.discount_bps))
    return found


@pytest.mark.parametrize("owner", OWNERS)
def test_a_shoe_that_the_coin_lets_be_keeps_its_price_until_it_is_free(owner: str) -> None:
    observed, hidden = lived(owner)
    coins, found = hidden.markdown_coins, changes(observed)
    assert len({(c.style_id, c.color) for c in coins}) == len(coins) > 5
    item = {(r.style_id, r.color): shoe_of(r.variant_id) for r in observed.catalog}
    kept = [c for c in coins if not c.cut]
    cut = [c for c in coins if c.cut]
    assert kept and cut
    for coin in coins:
        assert (coin.free_on is None) == coin.cut
        mine = found.get(item[coin.style_id, coin.color], ())
        first = min((d for d, bps in mine if bps), default=None)
        if coin.cut:
            # Its season can begin that very morning, or its last pair was sold.
            assert first is None or first > coin.day
        else:
            assert first is None or first > coin.free_on
    at_once = [
        c
        for c in cut
        if (c.day + timedelta(1), c.markdown_bps) in found.get(item[c.style_id, c.color], ())
    ]
    there = [c for c in cut if c.day < FIRST + timedelta(DAYS - 2)]
    assert len(at_once) > 0.9 * len(there)


@pytest.mark.parametrize("owner", OWNERS)
def test_every_first_markdown_had_a_coin(owner: str) -> None:
    observed, hidden = lived(owner)
    item = {(r.style_id, r.color): shoe_of(r.variant_id) for r in observed.catalog}
    with_coin = {item[c.style_id, c.color] for c in hidden.markdown_coins}
    marked = {shoe for shoe, rows in changes(observed).items() if any(bps for _, bps in rows)}
    assert marked <= with_coin


@pytest.mark.parametrize("owner", OWNERS)
def test_nothing_changes_before_the_first_shoe_keeps_its_price(owner: str) -> None:
    observed, hidden = lived(owner)
    plain, none = lived(owner, coin=False)
    assert none.markdown_coins == ()
    day = min(c.day for c in hidden.markdown_coins if not c.cut)
    for table in ("sales", "receipts", "purchase_orders", "price_changes"):
        # By what the rows say and not by their number, which also counts the hidden rows.
        rows = [
            [
                {k: v for k, v in vars(r).items() if k not in ("event_id", "sequence")}
                for r in getattr(log, table)
                if r.day <= day
            ]
            for log in (observed, plain)
        ]
        assert rows[0] == rows[1], table
    assert observed.sales != plain.sales


def test_the_coins_are_saved_and_read_again(tmp_path: Path) -> None:
    scenario = world_store(5003, 1, FIRST, 60, WorldOptions(markdown_coin=True))
    result = run_batch(run_id="run-1", seed=5003, scenarios=[scenario], code_revision="test")
    assert result.hidden.markdown_coins
    assert read_hidden(write_run(result, tmp_path)).markdown_coins == result.hidden.markdown_coins


def test_the_store_is_told_nothing_of_it() -> None:
    observed, _ = lived("for a reason")
    assert not [name for name in vars(observed) if "coin" in name]
