"""The whole command, on two small generated stores with the settings proposed for training."""

from datetime import date
from pathlib import Path

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.check import as_table, attack_run, main
from jambo_ml.simulate.audit.tables import Result
from jambo_ml.simulate.storage.parquet import run_to_disk

THIRTEEN = dict.fromkeys(
    (
        "price_replay store_product_rules store_operation_rules store_traffic_rules cartons "
        "supplier_bills store_range low_traffic_floor cash_for_range flexible_launch "
        "partial_refills sold_is_established flat_weekends_27"
    ).split(),
    True,
)


@pytest.fixture(scope="module")
def run(tmp_path_factory: pytest.TempPathFactory) -> Path:
    options = WorldOptions(**THIRTEEN)
    monday = date(2026, 1, 5)
    return run_to_disk(
        run_id="small",
        seed=42,
        scenarios=[world_store(42, index, monday, 60, options) for index in (0, 2, 3)],
        root=tmp_path_factory.mktemp("runs"),
        code_revision="test",
    )


@pytest.fixture(scope="module")
def results(run: Path) -> dict[str, Result]:
    return {result.attack: result for result in attack_run(run)}


@pytest.mark.parametrize(
    "attack",
    [
        "row numbers",
        "order of rows in a file",
        "rows that know too much",
        "a cut at an awkward moment",
        "the stock record",
        "the bank balance",
        "words and columns",
    ],
)
def test_a_generated_run_has_no_open_door(results: dict[str, Result], attack: str) -> None:
    assert results[attack].verdict == "holds", results[attack].detail


def test_a_small_seed_is_found(results: dict[str, Result]) -> None:
    assert results["trying seeds"].score == 1


def test_every_result_is_in_the_table(results: dict[str, Result]) -> None:
    table = as_table(list(results.values()))
    assert all(f"| {name} |" in table for name in results)


def test_the_command_says_that_something_leaks(
    run: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["--run", str(run), "--no-fits"]) == 1
    assert "| trying seeds | cases | 1 | 0 | leaks |" in capsys.readouterr().out


def test_an_unknown_run_is_refused() -> None:
    with pytest.raises(SystemExit):
        main(["--run", "no-such-run"])
