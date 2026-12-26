#!/usr/bin/env bash
# Root-only one actual species native author, same bounded isolated slot.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r6-actual-first-autumn-adult-seat-v2-clear-ground-study"
case "${1:-}" in
ginkgo) OUT="$B/autumn-gold-ginkgo-v52r6a2-actual-first-autumn-native-author-first";;
sweetgum) OUT="$B/american-sweetgum-v41r6a2-actual-first-autumn-native-author-first";;
*) exit 2;;
esac
STATE="$OUT-state";test ! -e "$OUT";test ! -e "$STATE";mkdir -m 700 "$OUT" "$STATE"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/first_autumn_native_mature_identity_clear_ground_v2_guard.py" --species "$1" --mode author --authorization rare-paired-r6-actual-first-autumn-clear-ground-native-no-render-v2 --base "$B" --stage "$P" --out "$OUT" --state "$STATE"
