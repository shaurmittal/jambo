#!/bin/zsh
# The missed-demand test at several depths of stock, for one seed, one run after another.
#
#     scripts/realism_rebuild/cover_batch.sh SEED PREFIX
#
# Run from ml/, in a clean checkout, after rebuilt_batch.sh, which makes the control (books) and
# each rule at six weeks. A rule that believes a higher pace orders deeper at the same number of
# weeks, so at one depth a rule is judged on its depth as much as on what it reads. Here each rule
# keeps two, three, four and eight weeks too, to be compared with the others at its own best.
cd "$(dirname "$0")/../.." || exit 1
seed=$1; prefix=$2
books="request_books=1.0"
obeys="advice_adoption=False"
for weeks in 3 4 2 8; do
  scripts/realism_rebuild/paired.sh REBUILT "$seed" "$prefix" \
    weeks_w$weeks $books $obeys buying_rule=weeks_of_stock rule_weeks=$weeks \
    -- as_w$weeks $books $obeys buying_rule=assist_sales rule_weeks=$weeks \
    -- ar_w$weeks $books $obeys buying_rule=assist_requests rule_weeks=$weeks \
    -- at_w$weeks $books $obeys buying_rule=assist_truth rule_weeks=$weeks
done
