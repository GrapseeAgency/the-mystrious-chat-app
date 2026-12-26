#!/usr/bin/env bash
# Root-only one exact species author, no native reopen or render.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/first-cycle-juvenile-r6-current-lineage-source-v2-clear-ground-study"
case "${1:-}" in
ginkgo) OUT="$B/autumn-gold-ginkgo-v52r6j2-first-cycle-living-leaf-native-author-first";;
sweetgum) OUT="$B/american-sweetgum-v41r6j2-first-cycle-living-leaf-native-author-first";;
*) exit 2;;
esac
STATE="$OUT-state";test ! -e "$OUT";test ! -e "$STATE";mkdir -m 700 "$OUT" "$STATE"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/juvenile_native_single_identity_r6_clear_ground_v2_guard.py" --species "$1" --mode author --authorization rare-paired-r6-single-identity-first-cycle-clear-ground-native-no-render-v2 --base "$B" --stage "$P" --out "$OUT" --state "$STATE"
