#!/usr/bin/env bash
# Root-only one actual species native author, same bounded isolated slot.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r6-actual-all-autumns-physical-continuity-source-study"
case "${1:-}" in
ginkgo) OUT="$B/autumn-gold-ginkgo-v52r6L-all-annual-continuity-native-author-first";;
sweetgum) OUT="$B/american-sweetgum-v41r6L-all-annual-continuity-native-author-first";;
*) exit 2;;
esac
STATE="$OUT-state";test ! -e "$OUT";test ! -e "$STATE";mkdir -m 700 "$OUT" "$STATE"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/annual_true_leaf_cohort_native_guard.py" --species "$1" --mode author --authorization rare-paired-r6-all-annual-physical-continuity-native-no-render-v1 --base "$B" --stage "$P" --out "$OUT" --state "$STATE"
