"""The named random streams: the same name always gives the same numbers, on any computer."""

from datetime import date

from jambo_ml.simulate.core.streams import stream


def test_the_same_name_and_parts_give_the_same_numbers() -> None:
    first = stream(42, "arrivals", "store-0", "2026-03-02")
    second = stream(42, "arrivals", "store-0", "2026-03-02")
    assert [first.random() for _ in range(5)] == [second.random() for _ in range(5)]


def test_a_stream_never_changes_between_runs_of_python() -> None:
    # Worked out once and written down. Python's own hash() differs from one run to the next,
    # so a stream that used it would fail here.
    numbers = stream(42, "arrivals", "store-0", "2026-03-02")
    assert [numbers.random(), numbers.random()] == [0.51442195954365, 0.3202916453716048]


def test_another_seed_name_or_part_gives_other_numbers() -> None:
    draws = {
        stream(42, "arrivals", "store-0", "2026-03-02").random(),
        stream(43, "arrivals", "store-0", "2026-03-02").random(),
        stream(42, "errors", "store-0", "2026-03-02").random(),
        stream(42, "arrivals", "store-1", "2026-03-02").random(),
        stream(42, "arrivals", "store-0", "2026-03-03").random(),
        stream(42, "arrivals", "store-0").random(),
        stream(42, "arrivals").random(),
    }
    assert len(draws) == 7


def test_using_one_stream_does_not_move_another() -> None:
    untouched = stream(42, "arrivals").random()
    other = stream(42, "errors")
    for _ in range(100):
        other.random()
    assert stream(42, "arrivals").random() == untouched


def test_parts_can_be_anything_with_a_steady_text_form() -> None:
    by_date = stream(42, "arrivals", date(2026, 3, 2), 7)
    by_text = stream(42, "arrivals", "2026-03-02", "7")
    assert by_date.random() == by_text.random()
