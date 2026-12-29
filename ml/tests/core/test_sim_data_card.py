"""The data card has to describe the data as it is today.

Nobody remembers to update a document. So these tests read the card and compare it with the
code: every table, every column, every setting, and the list of what a model may see.
"""

import re
from dataclasses import fields
from typing import get_args, get_type_hints

import pytest

from jambo_ml.paths import ML_ROOT
from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.export import EXPORTED, EXPORTED_WITH_ROWS, LEFT_OUT
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog

CARD = (ML_ROOT / "docs" / "data-card-synthetic-v1.md").read_text(encoding="utf-8")
LAYERS = {"observed": ObservedLog, "hidden": HiddenLog}
TABLES = [
    (layer, table.name, get_args(get_type_hints(log)[table.name])[0])
    for layer, log in LAYERS.items()
    for table in fields(log)
]
TABLE_IDS = [f"{layer} {table}" for layer, table, _ in TABLES]


def section(heading: str, text: str = CARD) -> str:
    """What stands under a heading, up to the next heading of the same level or a higher one."""
    level = len(heading) - len(heading.lstrip("#"))
    lines = text.splitlines()
    assert lines.count(heading) == 1, f"the card needs the heading {heading!r} exactly once"
    start = lines.index(heading) + 1
    inside = []
    for line in lines[start:]:
        if re.match(rf"#{{1,{level}}} ", line):
            break
        inside.append(line)
    return "\n".join(inside)


def named_in_tables(text: str) -> list[str]:
    """The first cell of every table row that starts with a name in backticks."""
    return re.findall(r"^\| `([^`]+)` \|", text, flags=re.MULTILINE)


def explained(text: str, name: str) -> list[str]:
    """The other cells of the row about this name."""
    (row,) = [line for line in text.splitlines() if line.startswith(f"| `{name}` |")]
    return [cell.strip() for cell in row.strip("|").split("|")[1:]]


@pytest.mark.parametrize(("layer", "table", "row_type"), TABLES, ids=TABLE_IDS)
def test_every_column_of_every_table_is_explained(layer: str, table: str, row_type: type) -> None:
    in_layer = section(f"### The {layer} layer")
    shared = section(f"#### Columns every {layer} table has", in_layer)
    own = section(f"#### `{table}`", in_layer)
    columns = {field.name for field in fields(row_type)}

    named = [*named_in_tables(shared), *named_in_tables(own)]
    assert columns - set(named) == set(), "the card does not explain these columns"
    assert set(named) - columns == set(), "the card explains columns that do not exist"
    assert len(named) == len(set(named)), "a column is explained twice"
    for text, names in ((shared, named_in_tables(shared)), (own, named_in_tables(own))):
        for name in names:
            meaning, may_a_model_see_it = explained(text, name)
            assert meaning, name
            assert may_a_model_see_it, name
            if layer == "hidden":
                assert may_a_model_see_it == "Never", name


@pytest.mark.parametrize("layer", LAYERS)
def test_the_card_has_no_table_that_no_longer_exists(layer: str) -> None:
    headings = re.findall(r"^#### `([^`]+)`$", section(f"### The {layer} layer"), re.MULTILINE)
    assert headings == [table.name for table in fields(LAYERS[layer])]


def test_the_allowed_model_inputs_are_the_allowlist_and_nothing_else() -> None:
    allowed = section("### What a model may see")
    assert named_in_tables(allowed) == list(FEATURE_ALLOWLIST)


def test_ids_and_the_run_itself_are_never_a_model_input() -> None:
    in_layer = section("### The observed layer")
    shared = section("#### Columns every observed table has", in_layer)
    for name in ("run_id", "event_id", "sequence"):
        assert explained(shared, name)[-1] == "Never"


def test_every_setting_of_the_generator_is_in_the_card() -> None:
    settings = named_in_tables(section("### Settings you can change"))
    assert set(settings) == {field.name for field in fields(WorldOptions)}


def test_the_card_says_what_an_export_has_and_leaves_out() -> None:
    export = section("### The export: what a model is given")
    assert "python -m jambo_ml.simulate.export --run" in export
    assert f"all {len(EXPORTED)} observed tables" in export
    for table in EXPORTED_WITH_ROWS:
        assert f"`{table}`" in export, table
    for column in {column for columns in LEFT_OUT.values() for column in columns}:
        assert f"`{column}`" in export, column


def test_the_card_warns_about_seeds_and_about_style_numbers() -> None:
    export = section("### The export: what a model is given")
    for part in ("two runs made from one seed", "train and test split", "128 random bits"):
        assert part in export, part
    meaning, _ = explained(section("#### `catalog`", section("### The observed layer")), "style_id")
    assert "never use it as a feature across stores" in meaning


def test_the_card_never_calls_the_data_realistic() -> None:
    # Saying that it is NOT these things is the only way the words may be used.
    for word in ("realistic", "representative"):
        for sentence in re.split(r"(?<=[.:])\s", CARD):
            if word in sentence.lower():
                assert re.search(r"\b(not|never|no)\b", sentence.lower()), sentence
