#!/bin/bash
# The most telling plans again on the joined version (e273d4f), on seeds that nobody used before.
# Run from ml/ of a checkout of that commit, with CHECK = this folder:
#   CHECK=/path/to/challenge/scripts bash "$CHECK/run_joined.sh"
probe() { ${PY:-uv run python} "$CHECK/probe.py" "$@" --joined --jobs "${JOBS:-4}" || echo "FAILED $*"; }
for plan in none no_staff fake_sale no_markdowns clear_30 sale_in_turn half_staff price_x3 always_20_off full_staff; do
  for seed in 1409 1511 1613; do probe "chk-$plan-$seed" "$plan" --seed "$seed" --stores "${STORES:-12}"; done
done
# The pretend sale without the owner's own markdowns, to hold against no_markdowns.
for seed in 1409 1511 1613; do
  probe "chk-fake_sale_no_md-$seed" fake_sale markdowns=false campaigns=false --seed "$seed" --stores "${STORES:-12}"
done
