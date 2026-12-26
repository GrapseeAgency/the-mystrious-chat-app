#!/usr/bin/env bash
# Root-only one explicit species author, no independent reopen or render.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
P="$B/paired-native-r7-living-stratified-bark-source-study"
case "${1:-}" in
ginkgo) OUT="$B/autumn-gold-ginkgo-v52r7-stratified-living-bark-native-author-first";;
sweetgum) OUT="$B/american-sweetgum-v41r7-stratified-living-bark-native-author-first";;
*) exit 2;;
esac
STATE="$OUT-state"
test ! -e "$OUT"; test ! -e "$STATE"; mkdir -m 700 "$OUT" "$STATE"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P/r7_stratified_bark_native_guard.py" --species "$1" --mode author --authorization rare-paired-r7-stratified-living-bark-native-no-render-v1 --base "$B" --stage "$P" --out "$OUT" --state "$STATE"
