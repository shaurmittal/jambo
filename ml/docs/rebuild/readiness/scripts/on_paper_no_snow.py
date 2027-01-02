# ruff: noqa
"""What a December without snow takes from a shoe for the cold, with the day's weather on top. Needs 19c3b6eb or later."""

from datetime import date
from math import exp
from random import Random
from statistics import mean

from jambo_ml.simulate.world.climate import MINDS_IT, _between

from jambo_ml.simulate.world import winters as W
from jambo_ml.simulate.world.goods import DAY_SWING
from jambo_ml.simulate.world.place import warm_spell

rng, hard = Random(1), 0.85
for feels in (1.0, 0.6, 0.2):
    fewer = []
    for seed in range(9201, 9301):
        for year in range(2026, 2066):
            minds = rng.uniform(*DAY_SWING) * _between(MINDS_IT, hard)
            if W.winter_of(seed, "Ontario", year).first.year == year:
                continue
            days = [date(year, 12, n) for n in range(1, 32, 2)]
            left = mean(
                exp(-minds * warm_spell(seed, "Ontario", day))
                * W.snow_factor(seed, "Ontario", day, feels, hard)
                for day in days
            )
            fewer.append(1 - left)
    fewer.sort()
    print(feels, len(fewer), [round(fewer[int(len(fewer) * p)], 2) for p in (0.05, 0.5, 0.95)])
