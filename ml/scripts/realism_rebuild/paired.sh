#!/bin/zsh
# One paired run after another, never two at once. Each is summarised and then its folder deleted.
#
#     scripts/realism_rebuild/paired.sh PRESET SEED PREFIX name [key=value ...] -- name [...] -- ...
#
# Run from ml/. A run whose summary exists is skipped, so the batch can be started again.
cd "$(dirname "$0")/../.." || exit 1
preset=$1; seed=$2; prefix=$3; shift 3
stores=${STORES:-12}; days=${DAYS:-365}; jobs=${JOBS:-4}
one() {
  n="${prefix}_$1"; shift
  if [ -f "data/rebuild/summaries/${n}_stores.parquet" ]; then echo "skip $n"; return; fi
  echo "=== $n $* $(date +%H:%M:%S)"
  uv run python scripts/realism_rebuild/run.py "$preset" "$seed" "$stores" "$days" "$jobs" "$n" "$@" 2>&1 | tail -2
  if [ -d "data/rebuild/$n" ]; then
    uv run python scripts/realism_rebuild/summarise.py "$n" 2>&1 | tail -1
    [ -f "data/rebuild/summaries/${n}_stores.parquet" ] && rm -rf "data/rebuild/$n"
  fi
}
args=()
for a in "$@"; do
  if [ "$a" = "--" ]; then one "${args[@]}"; args=(); else args+=("$a"); fi
done
[ ${#args[@]} -gt 0 ] && one "${args[@]}"
echo "BATCH DONE $(date +%H:%M:%S)"
