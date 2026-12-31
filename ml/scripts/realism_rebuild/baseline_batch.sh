#!/bin/zsh
# The paired runs of the audited world (the settings of commit b289c9c) for one seed, one after
# another: what the reality audits found, on the scorecard of the rebuild.
#
#     scripts/realism_rebuild/baseline_batch.sh SEED PREFIX
#
# Run from ml/, in a clean checkout, so that a run's code revision is not "-dirty".
cd "$(dirname "$0")/../.." || exit 1
seed=$1; prefix=$2
scripts/realism_rebuild/paired.sh EVERYTHING "$seed" "$prefix" c0 \
  -- nomarkdown markdowns=False campaigns=False \
  -- p080 price_times=0.8 -- p125 price_times=1.25 \
  -- stock3 stock_multiplier=3 \
  -- nocuts cuts_hours=False \
  -- noerrors shrinkage=False receipt_errors=False late_entries=False \
  -- weeks buying_rule=weeks_of_stock
