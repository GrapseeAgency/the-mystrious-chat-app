#!/usr/bin/env bash
# Root-only one actual native original young Ginkgo root author slot.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-young-root-birth-physical-source-study"
O="$B/autumn-gold-ginkgo-v52r8y-physical-young-root-birth-native-author-first"
T="$O-state";test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r8_young_root_birth_native_guard.py" --species ginkgo --mode author --authorization rare-ginkgo-r8-physical-young-root-birth-native-no-render-v1 --base "$B" --stage "$P" --out "$O" --state "$T"
