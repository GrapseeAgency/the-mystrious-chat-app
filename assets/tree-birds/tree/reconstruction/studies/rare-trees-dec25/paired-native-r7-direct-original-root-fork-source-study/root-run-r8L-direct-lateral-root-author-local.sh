#!/usr/bin/env bash
# Root-only one direct lateral-root native source slot. G is explicitly
# the source-proven young root composition plus new lateral forks on R7.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r7-direct-original-root-fork-source-study"
case "${1:-}" in
ginkgo) O="$B/autumn-gold-ginkgo-v52r8L-direct-lateral-root-native-author-first";;
sweetgum) O="$B/american-sweetgum-v41r8L-direct-lateral-root-native-author-first";;
*) exit 2;;
esac
T="$O-state";test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/direct_lateral_root_native_guard.py" --species "$1" --mode author --authorization rare-paired-direct-lateral-root-native-no-render-v1 --base "$B" --stage "$P" --out "$O" --state "$T"
