#!/usr/bin/env bash
# One root-only independent stock slot; exact earlier native author.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r7-grounded-trunk-flare-source-study"
case "${1:-}" in
ginkgo) A="$B/autumn-gold-ginkgo-v52r7f-broad-root-foot-native-author-first"; O="$B/autumn-gold-ginkgo-v52r7f-broad-root-foot-native-reopen-first"; M="Autumn-Gold-Ginkgo-Broad-Rooted-Foot-v5.2r7f"; H=d1f0af1cd69f5efae92b00d6a7e3349eb78e01dd5913412a5ad9ad2b726bd408; G=abcd934af6fba4712f6e20f4e3f1407c41ee1ed1b8d770a8682bb68591ae30e7;;
sweetgum) A="$B/american-sweetgum-v41r7f-broad-root-foot-native-author-first"; O="$B/american-sweetgum-v41r7f-broad-root-foot-native-reopen-first"; M="American-Sweetgum-Broad-Rooted-Foot-v4.1r7f"; H=ec720c5fb8ef5d944cdc0cac5ab1b3c3617e572d54e3bf58cee9e5685fbb495f; G=7237a93bac2431258cbde150e939ee6a1a927a9f8d9d2c9a6b075f961f7dc03a;;
*) exit 2;;
esac
T="$O-state";test ! -e "$O";test ! -e "$T";mkdir -m 700 "$O" "$T"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r7_broad_root_foot_native_guard.py" --species "$1" --mode reopen --authorization rare-paired-r7-broad-rooted-foot-native-no-render-v1 --base "$B" --stage "$P" --out "$O" --state "$T" --master "$A/$M.blend" --author "$A/$M.author.json" --author-sha "$H" --author-guard "$A-state/R7-Broad-Rooted-Foot-Native-Guard-Receipt.json" --author-guard-sha "$G"
