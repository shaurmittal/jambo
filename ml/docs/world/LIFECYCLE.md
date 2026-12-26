# V2 style weights for the demand engine

Import from `jambo_ml.simulate.world.lifecycle`. Call `state = market(seed, store.timezone, day)` once per local day. For each launched variant compute `weight(seed, variant, day, state)`. Normalize within a shopper's requested size across all ranged choices, including empty shelves. Recompute when the selection changes. Keep V1 for a uniform-choice control. This is hidden simulator state, never a forecast feature.

Use one size draw from store.size_weights. Each style-colour gets a shared appeal across sizes. A prelaunch item scores zero. These scores change mix only. Do not multiply expected store visits or apply price effects twice. Use Market(0, 0, 1) to disable regional effects. When using V2's prepared shopper API it handles all these weights internally.

Experimental assumptions, deliberately uncalibrated:

* Equal choice of flat, fad, gradual adoption and annual profiles. Appeal is a lognormal draw with log mean 0 and log standard deviation 1.1, clipped to 0.05–15. Fads have a 7–90 day half-life and a 0.04 floor under a 3-unit launch boost. Gradual adoption uses a 7–90 day time constant rising from 0.08 to 1. Seasonal amplitude is 0.88 with peak day 1–365.
* A timezone is a crude synthetic region. Shared 91-day blocks draw price pressure from 0, 0, −0.5, 0.6 or 1. Appeal scales by (list price in currency units / 100) to the negative pressure power. Fourteen-day blocks select one of eight style groups with a factor drawn from 1, 1, 1, 0.2, 5 or 12. Style numbers proxy trend groups across shops. These blocks do not model actual historical events.
* This does not estimate causal discounts, local demand or price sensitivity. Use matched seeds with effects disabled and compare held-out scenarios later.
