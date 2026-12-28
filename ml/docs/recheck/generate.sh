#!/usr/bin/env bash
# From ml on cad3466, with the project dependencies installed.
set -euo pipefail
mkdir -p data/recheck
FLAGS="--store-product-rules --store-traffic-rules --store-operation-rules --store-range --low-traffic-floor --cash-for-range --flexible-launch --partial-refills --sold-is-established --cartons --supplier-bills --price-replay --flat-weekends-27 --collections --catalog-habits --demand-habits --drawn-spells --owner-habits --supplier-habits --store-calendar --season-view --first-buys-by-sales --shop-sizes --many-suppliers --range-drops --style-markdowns --record-habits --fixed-costs --lost-shoppers --supplier-credit --lasting-loss --other-costs --level-shelves --late-patience --shopper-types"
for SEED in 42 7 11 23; do
 for arm in without with; do
   label=$SEED-$arm
   extra=""
   if [[ "$arm" = with ]]; then extra="--careful-refills"; fi
   if test -f data/recheck/$label.done; then continue; fi
   date -u >> data/recheck/status
   echo "$label start" >>data/recheck/status
   uv run python -m jambo_ml.simulate.generate --seed $SEED --stores 32 --days 365 --first-day 2026-01-05 --jobs 4 $FLAGS $extra --out data/recheck/$label >data/recheck/$label.log 2>&1
   touch data/recheck/$label.done
   echo "$label done" >>data/recheck/status
 done
done
