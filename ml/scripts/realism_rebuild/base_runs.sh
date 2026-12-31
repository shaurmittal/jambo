#!/bin/zsh
# Paired runs on the joined base (ishnoor/realism-rebuild), with the base's own tool.
#
#     /path/to/base_runs.sh SEED price|markdowns|advisers [JOBS]
#
# Run from ml/ in a clean checkout of the base, not of this branch: this file only holds the list
# of settings and of runs, so that the tables of 05-before-and-after.md can be made again. Every
# run has the joined settings on and one thing changed. The control is "j". A run that is there is
# skipped. The rows land in data/audit/paired/NAME-SEED.jsonl.
seed=$1; what=$2; jobs=${3:-4}
J=(goods=true tag_price=true local_trade=true stock_costs=true floor_staff=true owner_time=true
   owner_hears=true sound_shops=true sound_returns=true reasoned_sales=true stock_is_bought=true
   trades_calendar=true departments=true size_runs=true carry_over=true next_versions=true)
one() {  # one NAME [change ...]
  name=$1; shift
  [ -f data/audit/paired/$name-$seed.jsonl ] && { echo "skip $name-$seed"; return; }
  echo "=== $name-$seed $* $(date +%H:%M:%S)"
  uv run python -m jambo_ml.simulate.audit.paired run $name-$seed $J "$@" \
    --seed $seed --stores 12 --days 365 --jobs $jobs 2>&1 | tail -1
}
compare() {
  names=(); for name in "$@"; do names+=($name-$seed); done
  uv run python -m jambo_ml.simulate.audit.paired compare j-$seed $names
}
one j
case $what in
  price)
    one p080 price_level=0.8; one p090 price_level=0.9
    one p110 price_level=1.1; one p125 price_level=1.25
    compare p080 p090 p110 p125 ;;
  markdowns)
    one nomark markdowns=false campaigns=false
    one nomd markdowns=false; one nocamp campaigns=false
    compare nomark nomd nocamp ;;
  advisers)
    # Obeyed to the letter, and then with an owner who has a say. "all-requests" is a diagnosis:
    # it is told what no shop knows.
    one as 'adviser="sales"' always_follows=true
    one an 'adviser="notes"' always_follows=true
    one aa 'adviser="all-requests"' always_follows=true
    one as_o 'adviser="sales"'; one an_o 'adviser="notes"'; one aa_o 'adviser="all-requests"'
    compare as an aa as_o an_o aa_o ;;
  *) echo "price, markdowns or advisers"; exit 1 ;;
esac
