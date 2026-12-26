#!/usr/bin/env bash
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r10C-decisive-root-bark-same-rays-source"
O="$B/american-sweetgum-v41r10C-rooted-weathered-bark-native-root-crest-bark-diagnostic-f0506-first";T="$O-state"
test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r10C_native_root_crest_bark_guard.py" --config "$P/sweetgum-actual-R10C-root-crest-bark-config.json" --config-sha f41a672792b3a4da8f25313985937022571f444e63ce1d9d3c3078b54ccdc85f --authorization rare-r10C-exact-root-crest-weathered-bark-one-diagnostic-v1 --base "$B" --out "$O" --state "$T"
