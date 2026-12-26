#!/usr/bin/env bash
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
Q="$B/paired-native-r7-direct-original-root-fork-source-study/native-r8L-distinct-same-ray-geometry-diagnostic"
O="$B/american-sweetgum-v41r8L-direct-lateral-root-native-root-geometry-diagnostic-f0506-first";T="$O-state"
test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$Q/r8l_geometry_diagnostic_guard.py" --config "$Q/sweetgum-actual-R8L-diagnostic-config.json" --config-sha 65a7257ae5b41f93a6f9e67d3bfa398d1f68bb83bbcd0a82c570fdb02a89f70b --authorization rare-r8L-distinct-new-root-geometry-one-optical-diagnostic-v1 --base "$B" --out "$O" --state "$T"
