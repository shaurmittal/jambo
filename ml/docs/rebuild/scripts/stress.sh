#!/bin/bash
# The auditors' stress tests, on the seeds given, with any setting changes given in $EXTRA.
# usage (from ml/):  TAG=old bash docs/rebuild/scripts/stress.sh 42 7
#                    TAG=new EXTRA="tag_price=true" bash docs/rebuild/scripts/stress.sh 42 7
set -euo pipefail
r() { name=$1; seed=$2; shift 2
  ${PY:-uv run python} -m jambo_ml.simulate.audit.paired run "${TAG:-old}-$name-$seed" ${EXTRA:-} "$@" --seed "$seed" --stores "${STORES:-12}" --days "${DAYS:-365}" --jobs "${JOBS:-6}"; }
for s in "$@"; do
  r base "$s"
  r nomark "$s" markdowns=false campaigns=false
  r nomarkdowns "$s" markdowns=false
  r stock3 "$s" stock_multiplier=3.0
  r weeks "$s" buying_rule=weeks_of_stock
  r hours "$s" cuts_hours=false
  r records "$s" shrinkage=false receipt_errors=false late_entries=false wrong_boxes=false wrong_rings=false
done
