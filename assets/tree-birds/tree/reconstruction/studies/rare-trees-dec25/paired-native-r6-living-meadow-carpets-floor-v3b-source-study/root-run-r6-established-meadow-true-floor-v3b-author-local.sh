#!/usr/bin/env bash
# Root-only one actual species author; no rendering or reopen.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r6-living-meadow-carpets-floor-v3b-source-study"
case "${1:-}" in
ginkgo) OUT="$B/autumn-gold-ginkgo-v52r6g3b-established-meadow-native-author-first";;
sweetgum) OUT="$B/american-sweetgum-v41r6g3b-established-meadow-native-author-first";;
*) exit 2;;
esac
STATE="$OUT-state"
test ! -e "$OUT";test ! -e "$STATE";mkdir -m 700 "$OUT" "$STATE"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r6_meadow_true_floor_v3b_native_guard.py" --species "$1" --mode author --authorization rare-paired-r6-established-living-meadow-true-floor-v3b-native-no-render-v1 --base "$B" --stage "$P" --out "$OUT" --state "$STATE"
