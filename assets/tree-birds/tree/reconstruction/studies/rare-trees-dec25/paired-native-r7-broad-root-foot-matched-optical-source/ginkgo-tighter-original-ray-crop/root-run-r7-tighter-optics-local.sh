#!/usr/bin/env bash
# Root-only one native matched R7 rooted-foot optical slot.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r7-broad-root-foot-matched-optical-source/ginkgo-tighter-original-ray-crop"
O="$B/ginkgo-v52r7f-native-tighter-root-crop-f0506-first"
T="$O-state";test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python -B "$P/r7_broad_foot_optical_guard.py" --species ginkgo --authorization rare-r7-broad-foot-tighter-root-crop-one-native-optical-shot --base "$B" --stage "$P" --out "$O" --state "$T"
