"""Recount the 800 synthetic catalogs in the checks session's 28 December panel."""

from datetime import date
from math import log
from statistics import correlation, median, quantiles

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog, drawn_range
from jambo_ml.simulate.world.catalog_habits import catalog_habits
from jambo_ml.simulate.world.shopper import preferences


def measure() -> None:
    cover, stock, traffic, styles = [], [], [], []
    for seed in (42, 7, 11, 23, 101, 102, 103, 104):
        for index in range(100):
            store = business(seed, index, floor_requests=(4, 6), flat_weekends_27=True)
            habits = catalog_habits(seed, store.store_id)
            rows = catalog(seed, store, date(2026, 1, 5), None, own_range=True, habits=habits)
            units = sum(row.opening_units for row in rows)
            weekly = store.weekly_visits * preferences(seed, store).conversion
            n = len({row.style_id for row in rows})
            if n != drawn_range(seed, store, habits=habits).styles:
                raise ValueError("range and catalog disagree")
            cover.append(units / weekly)
            stock.append(log(max(1, units)))
            traffic.append(log(weekly))
            styles.append(log(n))
    limits = quantiles(cover, n=20, method="inclusive")
    print("stores", len(cover), "over one year", sum(v > 52 for v in cover))
    print("weeks p05, median, p95, max", limits[0], median(cover), limits[-1], max(cover))
    a, b, c = correlation(stock, traffic), correlation(styles, traffic), correlation(stock, styles)
    print("log correlations, units and styles with weekly requests", a, b)
    print("joint in-sample R squared", (a * a + b * b - 2 * a * b * c) / (1 - c * c))


if __name__ == "__main__":
    measure()
