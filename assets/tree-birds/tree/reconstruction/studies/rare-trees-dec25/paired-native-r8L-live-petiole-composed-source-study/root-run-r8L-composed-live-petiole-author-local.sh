#!/usr/bin/env bash
# Root-only one actual exact native R8L parent plus separately proven live petiole source.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r8L-live-petiole-composed-source-study"
case "${1:-}" in
ginkgo) O="$B/autumn-gold-ginkgo-v52r9P-rooted-living-petioles-native-author-first";;
sweetgum) O="$B/american-sweetgum-v41r9P-rooted-living-petioles-native-author-first";;
*) exit 2;;
esac
T="$O-state";test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r8L_combined_live_petiole_native_guard.py" --species "$1" --mode author --authorization rare-r8L-physical-living-petiole-convergence-no-render-v1 --base "$B" --stage "$P" --out "$O" --state "$T"
