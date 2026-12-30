# Should the owner buy more mixed-size cartons at launch?

Keep the current rule. A store can buy a carton when it covers the requested
sizes and costs no more than the separate lines. These trials do not establish
how much a real owner is willing to pay. Keep examples of forced carton
purchases separate from ordinary store histories.

## What makes cartons rare

On seed 42, 32 stores over 365 days, the owner requested at least two sizes
together on 323 first buys and 4,074 other occasions. For this screen a
first buy requires every size in the supplier run to be announced, with no
previous launch order, recorded stock, outstanding order or recent sales.
Only 16 first buys and zero other groups qualified at the usual budget.
Allowing 10% more raised those counts to 23 and zero. The smallest pack fit
the original budget in 243 first buys if size coverage was ignored.

This screen prices one swap at a time with that evening's spare money.
It does not reserve money for a second swap or change future orders.
The replay below does both, so its counts can differ.

## Matched annual replays

Each of 128 stores was run three times with the same traffic and the owner's
usual purchasing rule. The two alternatives keep all existing carton choices
and require a first buy with every size ordered together. Neither changes
the rule for later refills.

- **Premium** buys the cheapest fully covering quote within 110% of the
  original spend, subject to remaining cash after other approved orders.
- **Different mix** buys as many whole cartons as fit the requested unit count.
  Skip the swap if it exceeds the original cost, falls below the supplier
  minimum or provides less than half of any requested size. Record short
  lines as deferred.

| Annual totals | Current | Premium | Different mix |
| --- | ---: | ---: | ---: |
| Carton orders | 76 | 105 | 815 |
| Stores using the alternative at least once | 0 | 17 | 114 |
| Requests | 1,658,430 | 1,658,441 | 1,658,444 |
| First choices missed | 247,628 | 247,856 | 249,733 |
| Walkaways | 164,991 | 165,024 | 166,672 |
| Walkaways per request | 9.949% | 9.951% | 10.050% |
| Empty records after 90 days | 235,636 | 235,785 | 239,259 |

The different mix produced 1,681 more walkaways, up 360, 907, 232 and
182 on seeds 42, 7, 11 and 23. The rate rose at 67 stores, fell at 37
and stayed the same at 24. Premium changed the rate at just 12 stores,
six in each direction. The alternatives directly added 28 and 737 orders.
Later purchases also changed, explaining why the total differences are
29 and 739. No store had a negative daily cash balance.

| Change from current | Currency and stores | Spend on swapped orders vs separate lines that day | Full-year order commitments | Full-year sales after refunds |
| --- | --- | ---: | ---: | ---: |
| Premium | USD, 56 | +4,109.70 | −9,792.73 | −829.53 |
| Premium | CAD, 72 | +3,599.40 | +29,206.15 | +8,570.60 |
| Different mix | USD, 56 | −134,946.48 | −107,314.77 | −61,908.51 |
| Different mix | CAD, 72 | −223,950.62 | −171,670.17 | −61,764.21 |

Misses include substitutions and shoppers who left without buying. Requests
can change as stock and prices evolve. The count of empty records measures
variant-days with nonpositive recorded stock from day 91 onward. It does
not measure how often a shopper saw an empty shelf. All other measures
include the launch period because that is when the intervention happens.
Sales are payments less refunds. Orders are purchase commitments. The
difference between them cannot establish profit without inventory valuation,
payment timing and other costs.

## Reproduce

Use the runtime from `406f9d5` with these trial scripts and the original
weekend draw. The scripts specify the twelve proposed options in `SWITCHES`.
They patch buying decisions within a worker process for one case and
reconcile each run. They write aggregate diagnostics only. No model consumes
these files. From `ml/` with the project's dependencies installed, run

```bash
export PYTHONPATH=src
out=$(mktemp -d)
for seed in 42 7 11 23; do
  python tests/world/launch_carton_trial.py --seed "$seed" --workers 5 > "$out/$seed.csv" || exit 1
done
python tests/world/summarize_launch_trial.py "$out/42.csv"
python tests/world/summarize_launch_trial.py "$out"/*.csv
```
