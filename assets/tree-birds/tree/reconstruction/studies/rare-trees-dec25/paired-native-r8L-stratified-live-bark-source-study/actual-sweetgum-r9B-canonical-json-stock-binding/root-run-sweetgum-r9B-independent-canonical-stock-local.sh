#!/usr/bin/env bash
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r8L-stratified-live-bark-source-study/actual-sweetgum-r9B-canonical-json-stock-binding"
A="$B/american-sweetgum-v41r9B-stratified-living-bark-native-author-first"
N=American-Sweetgum-Stratified-Living-Bark-v4.1r9B
O="$B/american-sweetgum-v41r9B-stratified-living-bark-native-reopen-canonical-json-first";T="$O-state"
test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r8L_stratified_living_bark_canonical_stock_guard.py" --species sweetgum --mode reopen --authorization rare-sweetgum-r8L-stratified-bark-canonical-reopen-only-v2 --base "$B" --stage "$P" --out "$O" --state "$T" --master "$A/$N.blend" --author "$A/$N.author.json" --author-sha a697d1e4554e79d325936841d249a1e8fce53d836fba7b9d1467c8a8194324b6 --author-guard "$A-state/R8L-Stratified-Living-Bark-Native-Guard-Receipt.json" --author-guard-sha 1ce9c5503e9e36817045bb75dd78a667c5fd0a9ecf6096286e61d174d45bceeb
