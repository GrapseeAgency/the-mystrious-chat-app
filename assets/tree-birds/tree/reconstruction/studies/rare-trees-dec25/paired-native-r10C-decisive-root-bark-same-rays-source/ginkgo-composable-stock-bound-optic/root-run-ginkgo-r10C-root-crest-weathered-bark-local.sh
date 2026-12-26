#!/usr/bin/env bash
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r10C-decisive-root-bark-same-rays-source/ginkgo-composable-stock-bound-optic"
O="$B/autumn-gold-ginkgo-v52r10C-rooted-weathered-bark-native-root-crest-bark-diagnostic-f0506-first";T="$O-state"
test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r10C_ginkgo_composable_root_crest_bark_guard.py" --config "$P/ginkgo-actual-R10C-root-crest-bark-config.json" --config-sha dcaa578607838231b1a080d7f3de792edcc7573c4b29263f8c019b6ad338e956 --authorization rare-r10C-exact-root-crest-weathered-bark-one-diagnostic-v1 --base "$B" --out "$O" --state "$T"
