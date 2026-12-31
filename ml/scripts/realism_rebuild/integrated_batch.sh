#!/bin/zsh
# The paired runs of the integrated rebuild for one seed, one after another.
#
#     scripts/realism_rebuild/integrated_batch.sh SEED PREFIX [advisers]
#
# Run from ml/, in a clean checkout, so that a run's code revision is not "-dirty". With
# "advisers" the missed-demand runs too, which need the mended adviser rules.
cd "$(dirname "$0")/../.." || exit 1
seed=$1; prefix=$2
scripts/realism_rebuild/paired.sh INTEGRATED "$seed" "$prefix" c0 \
  -- nomarkdown markdowns=False campaigns=False \
  -- anysales reasoned_sales=False \
  -- p080 price_level=0.8 -- p125 price_level=1.25 \
  -- stock3 stock_multiplier=3 -- stock07 stock_multiplier=0.7 \
  -- deaf owner_hears=False \
  -- aged carry_over=True next_versions=True
[ "$3" = "advisers" ] || exit 0
scripts/realism_rebuild/paired.sh INTEGRATED "$seed" "$prefix" \
  as adviser=sales always_follows=True \
  -- an adviser=notes always_follows=True \
  -- aa adviser=all-requests always_follows=True \
  -- as_o adviser=sales \
  -- an_o adviser=notes \
  -- aa_o adviser=all-requests
