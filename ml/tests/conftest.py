"""Helpers shared by all the tests. Pytest loads this file by itself."""

from collections.abc import Callable
from pathlib import Path

import pytest

from jambo_ml.paths import DATA_DIR


@pytest.fixture
def data_path() -> Callable[[str], Path]:
    """Find a file or folder in ml/data/, or skip the test when it is not there.

    Use it together with the needs_data marker:

        @pytest.mark.needs_data
        def test_something(data_path: Callable[[str], Path]) -> None:
            folder = data_path("m5")
    """

    def find(name: str) -> Path:
        path = DATA_DIR / name
        if not path.exists():
            pytest.skip(f"ml/data/{name} is not on this machine")
        return path

    return find
