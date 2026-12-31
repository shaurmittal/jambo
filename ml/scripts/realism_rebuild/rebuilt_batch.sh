#!/bin/zsh
# The paired runs of the rebuilt world for one seed, one after another.
#
#     scripts/realism_rebuild/rebuilt_batch.sh SEED PREFIX [short]
#
# Run from ml/, in a clean checkout, so that a run's code revision is not "-dirty". With "short"
# only the runs that the before-and-after table needs.
cd "$(dirname "$0")/../.." || exit 1
seed=$1; prefix=$2
books="request_books=1.0"
obeys="advice_adoption=False"
# Price and markdowns, stock at equal wealth, and what the owner's own hearing is worth.
scripts/realism_rebuild/paired.sh REBUILT "$seed" "$prefix" c0 \
  -- nomarkdown markdowns=False campaigns=False \
  -- p080 price_times=0.8 -- p125 price_times=1.25 \
  -- stock15 stock_multiplier=1.5 -- stock07 stock_multiplier=0.7 -- stock3 stock_multiplier=3 \
  -- deaf owner_hears=False \
  -- nocuts cuts_hours=False
# The missed-demand test of the brief. Every shop keeps a book, so that the book's worth is asked
# where there is one. First with rules that are obeyed to the unit, then with an owner who has a say.
scripts/realism_rebuild/paired.sh REBUILT "$seed" "$prefix" books $books \
  -- weeks $books $obeys buying_rule=weeks_of_stock \
  -- as $books $obeys buying_rule=assist_sales \
  -- ar $books $obeys buying_rule=assist_requests \
  -- at $books $obeys buying_rule=assist_truth
[ "$3" = "short" ] && exit 0
scripts/realism_rebuild/paired.sh REBUILT "$seed" "$prefix" \
  as_a $books buying_rule=assist_sales \
  -- ar_a $books buying_rule=assist_requests \
  -- at_a $books buying_rule=assist_truth
