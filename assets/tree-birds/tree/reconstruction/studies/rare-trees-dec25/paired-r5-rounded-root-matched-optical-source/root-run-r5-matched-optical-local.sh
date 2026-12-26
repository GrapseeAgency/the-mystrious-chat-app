#!/usr/bin/env bash
# Root's one separately assigned actual R5 matched optical slot only.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
R="$B/paired-r5-rounded-buttress-source-study"
V="$B/paired-r5-rounded-root-matched-optical-source"
case "${1:-}" in
ginkgo)
  S="$B/autumn-gold-ginkgo-v51-cambial-crown"
  A="$B/autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-author-first"
  Q="$B/autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-reopen-exact-scene-id-first"
  N=Autumn-Gold-Ginkgo-Rounded-Root-Bodies-v5.2r5
  P="$B/ginkgo-v52r4-native-root-crop-f0506-first"
  PNG="$P/Cambial-ginkgo-adult-root-front-cropped-f0506.png"
  W="$P/Native-Cambial-Review-Receipt.json"
  shot=adult-root-front-cropped
  O="$B/ginkgo-v52r5-native-root-crop-f0506-first"
  ;;
sweetgum)
  S="$B/american-sweetgum-v4-cambial-crown"
  A="$B/american-sweetgum-v41r5-rounded-root-bodies-native-author-first"
  Q="$B/american-sweetgum-v41r5-rounded-root-bodies-native-reopen-exact-scene-id-first"
  N=American-Sweetgum-Rounded-Root-Bodies-v4.1r5
  P="$B/sweetgum-v41r4-native-root-front-f0506-first"
  PNG="$P/Cambial-sweetgum-adult-root-front-f0506.png"
  W="$P/Native-Cambial-Review-Receipt.json"
  shot=adult-root-front
  O="$B/sweetgum-v41r5-native-root-front-f0506-first"
  ;;
*) exit 2;;
esac
test ! -e "$O" && test ! -e "$O-state"
mkdir -m 700 "$O" "$O-state"
exec python -B "$V/paired_root_r5_matched_guard.py" --root-approved-slot rare-r5-rounded-original-root-one-matched-optical-shot --species "$1" --shot "$shot" --source-stage "$S" --r4-stage "$R" --review-stage "$V" --runtime-guard "$B/pair-v3-native-film-stage/rare_v3_film_guard.py" --master "$A/$N.blend" --author-receipt "$A-state/R5-Rounded-Original-Root-Bark-Native-Guard-Receipt.json" --author-native-receipt "$A/$N.author.json" --reopen-receipt "$Q-state/R5-Rounded-Original-Root-Bark-Native-Guard-Receipt.json" --readback "$Q/Native-Lifecycle-Readback.json" --previous-png "$PNG" --previous-witness "$W" --out "$O" --state "$O-state"
