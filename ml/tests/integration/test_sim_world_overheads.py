"""The bills of every month are in the books, and an owner reckons with them."""

from dataclasses import replace
from datetime import date

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.overheads import wages_without

FIRST = date(2026, 1, 5)
OFF = WorldOptions(fixed_costs=True, buying=True, costs_of_sales=True)
ON = replace(OFF, overheads=True)


def test_each_first_of_the_month_has_its_bill() -> None:
    for index in range(4):
        before, now = (world_store(42, index, FIRST, 90, options) for options in (OFF, ON))
        every_month = now.back_office.every_month_cents
        assert every_month > 0 == before.back_office.every_month_cents
        assert now.back_office.fixed_costs == wages_without(
            before.back_office.fixed_costs, every_month
        )
        ((observed, _),) = run_stores(run_id="overheads", scenarios=[now])
        booked = {
            row.day: row.cents
            for row in observed.postings
            if row.kind == "invoice" and row.reference.startswith("premises/overheads")
        }
        open_until = observed.store_days[-1].day
        firsts = [date(2026, month, 1) for month in (2, 3, 4)]
        assert booked == {day: every_month for day in firsts if day <= open_until}
