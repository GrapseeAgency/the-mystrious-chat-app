#!/usr/bin/env bash
# Root-only one source author slot, exact R7 parent (separate from R8L).
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r7-live-petiole-current-lineage-source-study"
case "${1:-}" in
ginkgo) O="$B/autumn-gold-ginkgo-v52r8P-live-petiole-native-author-first";;
sweetgum) O="$B/american-sweetgum-v41r8P-live-petiole-native-author-first";;
*) exit 2;;
esac
T="$O-state";test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r7_live_petiole_native_guard.py" --species "$1" --mode author --authorization rare-r7-physical-living-petiole-flight-return-no-render-v1 --base "$B" --stage "$P" --out "$O" --state "$T"
