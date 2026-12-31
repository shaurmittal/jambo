"""Running a batch of stores.

Each store is run by itself, from its own scenario, so nothing one store does can reach
another. store_run.py takes one store through its days. This file puts the stores together and
writes down what is needed to make the run again.
"""

import platform
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, fields

from jambo_ml.leaderboard import current_commit
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.manifest import RunManifest
from jambo_ml.simulate.core.store_run import StoreRun
from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog


@dataclass(frozen=True)
class RunResult:
    manifest: RunManifest
    observed: ObservedLog
    hidden: HiddenLog


def run_batch(
    *,
    run_id: str,
    seed: int,
    scenarios: Sequence[StoreScenario],
    code_revision: str | None = None,
) -> RunResult:
    """Run every store in the batch and return both output layers, stores in id order.

    Everything is held in memory, which suits tests and small runs. For a large run use
    run_stores, or run_to_disk in simulate/storage/, which keep one store at a time.

    code_revision is read from git when it is not given.
    """
    observed: dict[str, list] = {table.name: [] for table in fields(ObservedLog)}
    hidden: dict[str, list] = {table.name: [] for table in fields(HiddenLog)}
    for store_observed, store_hidden in run_stores(run_id=run_id, scenarios=scenarios):
        for name, rows in observed.items():
            rows.extend(getattr(store_observed, name))
        for name, rows in hidden.items():
            rows.extend(getattr(store_hidden, name))
    return RunResult(
        manifest=run_manifest(
            run_id=run_id, seed=seed, scenarios=scenarios, code_revision=code_revision
        ),
        observed=ObservedLog(**{name: tuple(rows) for name, rows in observed.items()}),
        hidden=HiddenLog(**{name: tuple(rows) for name, rows in hidden.items()}),
    )


def run_stores(
    *, run_id: str, scenarios: Sequence[StoreScenario]
) -> Iterator[tuple[ObservedLog, HiddenLog]]:
    """Run the stores one at a time, in id order, handing over each store's rows as it ends.

    Nothing is kept from one store to the next, so the memory needed is that of the largest
    store, however many stores there are.
    """
    by_store = _by_store(scenarios)
    for store_id in sorted(by_store):
        yield StoreRun(run_id, by_store[store_id]).run()


def run_manifest(
    *,
    run_id: str,
    seed: int,
    scenarios: Sequence[StoreScenario],
    code_revision: str | None = None,
) -> RunManifest:
    """What is needed to make the run again. It can be written before or after the run."""
    by_store = _by_store(scenarios)
    return manifest_of_stores(
        run_id=run_id,
        seed=seed,
        stores=[store_settings(by_store[store_id]) for store_id in sorted(by_store)],
        code_revision=code_revision,
    )


def manifest_of_stores(
    *,
    run_id: str,
    seed: int,
    stores: Sequence[Mapping[str, object]],
    code_revision: str | None = None,
) -> RunManifest:
    """The manifest of a run whose stores were made one at a time and are no longer in memory.

    stores holds what store_settings gave for each of them. They must be in id order and no
    store may be there twice, as in every other manifest.
    """
    ids = [store["store_id"] for store in stores]
    if ids != sorted(set(ids)):
        raise ValueError("The stores of a manifest are in id order, each of them once")
    return RunManifest(
        run_id=run_id,
        seed=seed,
        python_version=platform.python_version(),
        code_revision=current_commit() if code_revision is None else code_revision,
        scenario={"stores": [dict(store) for store in stores]},
    )


def _by_store(scenarios: Sequence[StoreScenario]) -> dict[str, StoreScenario]:
    by_store: dict[str, StoreScenario] = {}
    for scenario in scenarios:
        store_id = scenario.store.store_id
        if store_id in by_store:
            raise ValueError(f"{store_id} is in the batch twice")
        by_store[store_id] = scenario
    return by_store


def store_settings(scenario: StoreScenario) -> dict[str, object]:
    """What the manifest says about one store."""
    store = scenario.store
    # A generated store has hundreds of variants. Its source is enough to make them again, so
    # only the counts are written next to it.
    stock: dict[str, object] = (
        {
            "source": dict(scenario.source),
            "variants": len(scenario.opening_units),
            "opening_units": sum(scenario.opening_units.values()),
        }
        if scenario.source
        else {
            "opening_units": dict(sorted(scenario.opening_units.items())),
            "price_cents": dict(sorted(scenario.price_cents.items())),
        }
    )
    return {
        "store_id": store.store_id,
        "currency": store.currency,
        "timezone": store.timezone,
        "open_hour": store.open_hour,
        "close_hour": store.close_hour,
        "first_day": scenario.first_day.isoformat(),
        "days": scenario.days,
        **stock,
        "requests": len(scenario.requests),
        "adjustments": len(scenario.adjustments),
        # Only for a store whose adviser was told what every shopper came for. Its orders and its
        # adviser's log give that away, so an export refuses the run (export.py).
        **({"diagnostic": "the adviser knows all"} if scenario.adviser_knows_all else {}),
    }
