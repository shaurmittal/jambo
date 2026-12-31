#!/bin/bash
# Every plan on seeds 313, 577 and 911, 24 shops each, 365 days. From ml/:
#   bash docs/rebuild/challenge/scripts/run_all.sh
# About a minute of one processor for each shop and year. Rows go to data/audit/paired (not in git).
probe() { ${PY:-uv run python} docs/rebuild/challenge/scripts/probe.py "$@" --jobs "${JOBS:-4}" || echo "FAILED $*"; }
for plan in ${PLANS:-none fake_sale no_staff no_markdowns price_x100 always_20_off weeks_26 clear_30 weeks_6 half_staff price_up_10 price_down_10 full_staff stock_x3 price_x30 fake_sale_half weeks_2 clean_records}; do
  for seed in ${SEEDS:-313 577 911}; do
    probe "chk-$plan-$seed" "$plan" --seed "$seed" --stores "${STORES:-24}" --days "${DAYS:-365}"
  done
done
for seed in ${SEEDS:-313 577 911}; do probe "chk-old-$seed" none --old --seed "$seed"; done
