#!/usr/bin/env bash
# Root's one separately assigned actual R6 matched optical slot only.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
R="$B/paired-r6-real-rounded-root-grade-source-study"
V="$B/paired-r6-side-root-mantle-matched-optical-source"
case "${1:-}" in
ginkgo)
  S="$B/autumn-gold-ginkgo-v51-cambial-crown"
  A="$B/autumn-gold-ginkgo-v52r6-living-crests-and-fissures-native-author-first"
  Q="$B/autumn-gold-ginkgo-v52r6-living-crests-and-fissures-native-reopen-first"
  N=Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6
  P="$B/ginkgo-v52r5-native-root-crop-f0506-first"
  PNG="$P/Cambial-ginkgo-adult-root-front-cropped-f0506.png"
  W="$P/Native-Cambial-Review-Receipt.json"
  shot=adult-root-front-cropped
  O="$B/ginkgo-v52r6-native-root-crop-f0506-first"
  ;;
sweetgum)
  S="$B/american-sweetgum-v4-cambial-crown"
  A="$B/american-sweetgum-v41r6-living-crests-and-fissures-native-author-first"
  Q="$B/american-sweetgum-v41r6-living-crests-and-fissures-native-reopen-first"
  N=American-Sweetgum-Living-Crests-and-Fissures-v4.1r6
  P="$B/sweetgum-v41r5-native-root-front-f0506-first"
  PNG="$P/Cambial-sweetgum-adult-root-front-f0506.png"
  W="$P/Native-Cambial-Review-Receipt.json"
  shot=adult-root-front
  O="$B/sweetgum-v41r6-native-root-front-f0506-first"
  ;;
*) exit 2;;
esac
test ! -e "$O" && test ! -e "$O-state"
mkdir -m 700 "$O" "$O-state"
exec python -B "$V/paired_root_r6_matched_guard.py" --root-approved-slot rare-r6-rounded-side-root-mantle-one-matched-optical-shot --species "$1" --shot "$shot" --source-stage "$S" --r4-stage "$R" --review-stage "$V" --runtime-guard "$B/pair-v3-native-film-stage/rare_v3_film_guard.py" --master "$A/$N.blend" --author-receipt "$A-state/R6-Side-Root-Mantle-Native-Guard-Receipt.json" --author-native-receipt "$A/$N.author.json" --reopen-receipt "$Q-state/R6-Side-Root-Mantle-Native-Guard-Receipt.json" --readback "$Q/Native-Lifecycle-Readback.json" --previous-png "$PNG" --previous-witness "$W" --out "$O" --state "$O-state"
