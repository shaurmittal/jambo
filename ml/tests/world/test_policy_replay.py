"""Smoke test the development-only comparison adapter when the shared simulator is present."""

import csv
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

import pytest


@pytest.mark.skipif(
    find_spec("jambo_ml.simulate.assembly") is None, reason="needs shared simulator"
)
def test_replay_modes_are_independent_of_worker_order() -> None:
    script = Path(__file__).with_name("compare_policies.py")

    def records(workers: int, modes: list[str]) -> dict[str, dict[str, str]]:
        output = subprocess.check_output(
            [
                sys.executable,
                str(script),
                "--workers",
                str(workers),
                "--stores",
                "1",
                "--days",
                "7",
                "--modes",
                *modes,
            ],
            text=True,
        )
        rows = list(csv.DictReader(output.splitlines()))
        assert [r["mode"] for r in rows] == modes
        assert all(r["window_days"] == "7" and r["start"] == "2026-01-05" for r in rows)
        assert all(int(r["walks"]) <= int(r["misses"]) <= int(r["requests"]) for r in rows)
        return {r["mode"]: r for r in rows}

    modes = [
        "original",
        "range",
        "floor",
        "mix",
        "packs",
        "combined",
        "fixed",
        "negotiated",
        "calm",
        "flexible",
        "both",
        "informed_range",
        "capped",
        "capped_packs",
    ]
    first = records(1, modes)
    assert first == records(2, modes[::-1])
    assert first["fixed"]["variants"] == first["original"]["variants"]
    assert int(first["range"]["variants"]) < int(first["original"]["variants"])
