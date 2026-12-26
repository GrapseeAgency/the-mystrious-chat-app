#!/usr/bin/env bash
# Root-only one actual R8L rooted native species bark author; no rendering.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r8L-stratified-live-bark-source-study"
case "${1:-}" in
ginkgo) O="$B/autumn-gold-ginkgo-v52r9B-stratified-living-bark-native-author-first";;
sweetgum) O="$B/american-sweetgum-v41r9B-stratified-living-bark-native-author-first";;
*) exit 2;;
esac
T="$O-state";test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r8L_stratified_living_bark_native_guard.py" --species "$1" --mode author --authorization rare-paired-r8L-stratified-living-bark-native-no-render-v1 --base "$B" --stage "$P" --out "$O" --state "$T"
