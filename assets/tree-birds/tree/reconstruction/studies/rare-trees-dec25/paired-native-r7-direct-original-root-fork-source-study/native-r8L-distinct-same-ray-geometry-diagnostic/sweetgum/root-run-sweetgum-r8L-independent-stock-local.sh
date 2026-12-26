#!/usr/bin/env bash
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r7-direct-original-root-fork-source-study"
A="$B/american-sweetgum-v41r8L-direct-lateral-root-native-author-first"
N=American-Sweetgum-Living-Lateral-Root-Forks-v4.1r8L
O="$B/american-sweetgum-v41r8L-direct-lateral-root-native-reopen-first"; T="$O-state"
test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/direct_lateral_root_native_guard.py" --species sweetgum --mode reopen --authorization rare-paired-direct-lateral-root-native-no-render-v1 --base "$B" --stage "$P" --out "$O" --state "$T" --master "$A/$N.blend" --author "$A/$N.author.json" --author-sha 0a1358fef0785c8e2d9297a8bb2c7961964c9d2b1361f36a8ebf8642f0a87048 --author-guard "$A-state/Direct-Lateral-Root-Native-Guard-Receipt.json" --author-guard-sha ef86c1356f5cbf025f19ec5eb75e11a1c72a01f79de926b48943f71d0aab69a6
