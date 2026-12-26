#!/usr/bin/env bash
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r7-direct-original-root-fork-source-study"
A="$B/autumn-gold-ginkgo-v52r8L-direct-lateral-root-native-author-first"
N=Autumn-Gold-Ginkgo-Living-Lateral-Root-Forks-v5.2r8L
O="$B/autumn-gold-ginkgo-v52r8L-direct-lateral-root-native-reopen-first"; T="$O-state"
test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/direct_lateral_root_native_guard.py" --species ginkgo --mode reopen --authorization rare-paired-direct-lateral-root-native-no-render-v1 --base "$B" --stage "$P" --out "$O" --state "$T" --master "$A/$N.blend" --author "$A/$N.author.json" --author-sha 062a416ed3dac23a279211e2a9e816e9040c83e5e4d8f26e2ef146a7d8405177 --author-guard "$A-state/Direct-Lateral-Root-Native-Guard-Receipt.json" --author-guard-sha d621c75614a79120b83d24c875af87038133214318d1a32f76dd8d7e331e6227
