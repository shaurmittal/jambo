from dataclasses import asdict, replace
from importlib.util import find_spec
from itertools import product

import pytest

from jambo_ml.simulate.world.operations import OperationRules, final_sale, operation_rules

PROFILES = tuple(OperationRules(*values) for values in product((False, True), repeat=4))


def test_all_store_and_run_combinations() -> None:
    for store in PROFILES:
        assert store.allowed_by(OperationRules()) == store
        for controls in PROFILES:
            resolved = store.allowed_by(controls)
            assert resolved == controls.allowed_by(store)
            assert asdict(resolved) == {
                k: value and asdict(controls)[k] for k, value in asdict(store).items()
            }


def test_store_rules_stable_under_batch_order() -> None:
    first = {i: operation_rules(42, f"store-{i}") for i in range(1000)}
    assert first == {i: operation_rules(42, f"store-{i}") for i in reversed(range(1000))}
    assert len(set(first.values())) >= 14
    with pytest.raises(ValueError):
        operation_rules(42, "  ")
    for field in asdict(OperationRules()):
        with pytest.raises(ValueError):
            OperationRules(**{field: 1})


@pytest.mark.skipif(
    find_spec("jambo_ml.simulate.troubles") is None, reason="needs shared simulator"
)
def test_manifest_only_advertises_enabled_events() -> None:
    from jambo_ml.simulate.troubles import DrawnTroubles

    full = DrawnTroubles(42, "store-0").settings()
    for profile in PROFILES:
        flags = asdict(profile)
        runtime = DrawnTroubles(42, "store-0", **flags)
        assert runtime.settings() == {k: full[k] for k, enabled in flags.items() if enabled}


@pytest.mark.parametrize("seed", [42, 7])
def test_with_exchanges_more_stores_take_nothing_back_and_nothing_else_changes(seed: int) -> None:
    names = [f"store-{i}" for i in range(4000)]
    usual = [operation_rules(seed, name) for name in names]
    swaps = [operation_rules(seed, name, swaps=True) for name in names]
    share = final_sale(seed)
    assert sum(not rules.returns for rules in usual) / 4000 == pytest.approx(0.2, abs=0.02)
    assert sum(not rules.returns for rules in swaps) / 4000 == pytest.approx(share, abs=0.02)
    assert [replace(rules, returns=True) for rules in usual] == [
        replace(rules, returns=True) for rules in swaps
    ]
    # Whoever takes nothing back without exchanges takes nothing back with them.
    assert not any(b.returns for a, b in zip(usual, swaps, strict=True) if not a.returns)


def test_each_run_has_its_own_share_of_stores_with_final_sale() -> None:
    shares = [final_sale(seed) for seed in range(1000)]
    assert shares == [final_sale(seed) for seed in range(1000)]
    assert 0.2 <= min(shares) < 0.21 and 0.39 < max(shares) <= 0.4
    assert sum(shares) / 1000 == pytest.approx(0.3, abs=0.01)
