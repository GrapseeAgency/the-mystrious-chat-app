#!/usr/bin/env bash
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
C="$B/paired-native-r10C-composable-stock-source-study"
P="$B/paired-native-r9B-rooted-weathered-bark-convergence-source"
A="$B/autumn-gold-ginkgo-v52r10C-rooted-weathered-bark-native-author-first"
O="$B/autumn-gold-ginkgo-v52r10C-composable-static-native-reopen-first";T="$O-state"
test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$C/r10C_composable_stock_guard.py" --phase static --species ginkgo --mode reopen --authorization rare-r10C-composable-independent-native-stock-v2 --base "$B" --stage "$P" --out "$O" --state "$T" --master "$A/Autumn-Gold-Ginkgo-Rooted-Weathered-Bark-v5.2r10C.blend" --author "$A/Autumn-Gold-Ginkgo-Rooted-Weathered-Bark-v5.2r10C.author.json" --author-guard "$A-state/R10C-Rooted-Weathered-Bark-Native-Guard-Receipt.json" --author-sha 20013a921933550d4564c628447c149f49f9432551457c9c1546d4b67a1af57d --author-guard-sha 719a599e2fa59d7e4718bb21771f579c370e21d1143244840b34ac0a345848a4
