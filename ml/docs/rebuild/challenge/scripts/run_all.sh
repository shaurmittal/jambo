#!/bin/bash
# All plans of the report, the most telling first. From ml/:
#   bash docs/rebuild/challenge/scripts/run_all.sh
# About 25 minutes of one processor for 24 shops and a year, so 10 minutes with 4 of them, and some
# 8 hours for all of it. What is there already is not run again, so it can be stopped at any time.
# Rows go to data/audit/paired, which is not in git.
probe() { ${PY:-uv run python} docs/rebuild/challenge/scripts/probe.py "$@" --jobs "${JOBS:-4}" || echo "FAILED $*"; }
three() { plan=$1 stores=$2; shift 2
  for seed in 313 577 911; do probe "chk-$plan-$seed" "$plan" --seed "$seed" --stores "$stores" "$@"; done; }
for plan in none no_staff fake_sale no_markdowns clear_30 weeks_26 always_20_off; do three $plan 24; done
for seed in 313 577 911; do probe "chk-old-$seed" none --old --seed $seed; done
for plan in price_x100 weeks_6 half_staff full_staff price_up_10 price_down_10 stock_x3 clean_records weeks_2 fake_sale_half; do
  three $plan 12
done
for plan in none no_markdowns clear_30 no_staff; do probe "chk-2y-$plan-313" $plan --seed 313 --days 730; done
