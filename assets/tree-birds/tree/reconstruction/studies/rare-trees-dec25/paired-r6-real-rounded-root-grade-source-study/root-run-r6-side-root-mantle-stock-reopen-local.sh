#!/usr/bin/env bash
# Root only, one distinct exact R6 independent native readback, no render/author.
set -euo pipefail
B=/workspace/shared/rare-trees-dec25
NEW="$B/paired-r6-real-rounded-root-grade-source-study"
G="$B/grounded-cambial-pair-v52-v41-source"
ASYM="$B/asymmetric-grounded-root-bark-source-study"
GARDEN="$B/paired-fine-root-garden-r3-source-study"
R4="$B/paired-r4-curvilinear-root-source-study"
R5="$B/paired-r5-rounded-buttress-source-study"
REVIEW5="$B/paired-r5-rounded-root-matched-optical-source"
PURE="$B/paired-petiole-living-seats-variable-source-study"
MEADOW="$B/grounded-living-meadow-source-study"
OPT="$B/cambial-optional-ground-source-study"
case "${1:-}" in
ginkgo)
 O="$B/autumn-gold-ginkgo-v51-cambial-crown"
 C="$B/autumn-gold-ginkgo-v51-exact-source-cache"
 M="$B/autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-author-first"
 Q="$B/autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-reopen-exact-scene-id-first"
 N=Autumn-Gold-Ginkgo-Rounded-Root-Bodies-v5.2r5
 MASTER=543a057960a4078ffee219d9c6519d8b7e45383f19030f349b004380f896c8aa
 OLDPROOF="$G/Ginkgo-V52-Source-Proof.json"
 PIC="$B/ginkgo-v52r5-native-root-crop-f0506-first"
 PNG="$PIC/Cambial-ginkgo-adult-root-front-cropped-f0506.png"
 CUR="$B/autumn-gold-ginkgo-v52r6-living-crests-and-fissures-native-author-first"
 CN=Autumn-Gold-Ginkgo-Living-Crests-and-Fissures-v5.2r6
 CURRENT=ebba271bc7ca4c4fb53a4a7ff472b569d80dab34e1052df2e2d1d1caf66509fa
 AR=2f03d425b7347a5bc8ae9f8f984d6b6513d590a71d1c26179ca17b7723919131
 AG=b7a518c0034b7d8464796d0110c6f703d2678ea85c76799227041e96395c0ae8
 OUT="$B/autumn-gold-ginkgo-v52r6-living-crests-and-fissures-native-reopen-first"
 ;;
sweetgum)
 O="$B/american-sweetgum-v4-cambial-crown"
 C="$B/sweetgum-v41-exact-old-topology-inputs"
 M="$B/american-sweetgum-v41r5-rounded-root-bodies-native-author-first"
 Q="$B/american-sweetgum-v41r5-rounded-root-bodies-native-reopen-exact-scene-id-first"
 N=American-Sweetgum-Rounded-Root-Bodies-v4.1r5
 MASTER=625a90e9f5204d446470f1beeaa9828cdb56123c033b730a6e5c0e1d67b46cdd
 OLDPROOF="$G/Sweetgum-V41-Source-Proof.json"
 PIC="$B/sweetgum-v41r5-native-root-front-f0506-first"
 PNG="$PIC/Cambial-sweetgum-adult-root-front-f0506.png"
 CUR="$B/american-sweetgum-v41r6-living-crests-and-fissures-native-author-first"
 CN=American-Sweetgum-Living-Crests-and-Fissures-v4.1r6
 CURRENT=52f6203dbdf174651d756acb8946e7a0d5a1878ac6bb0e7e67caa8b243c65064
 AR=7097433fa80ec06fe4e02fc4f1d5c9813de8db05bb997cf04e455c9f9146dd44
 AG=5a50edecf1ebd14ca12d3e41357a045c3a7fdf1456c7d4e21b34e0593f82e7ac
 OUT="$B/american-sweetgum-v41r6-living-crests-and-fissures-native-reopen-first"
 ;;
*) exit 2;;
esac
STATE="$OUT-state"
test ! -e "$OUT";test ! -e "$STATE";mkdir -m 700 "$OUT" "$STATE"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$NEW/r6_side_body_mantle_native_guard.py"  --species "$1" --mode reopen --authorization rare-paired-r6-rounded-side-root-mantle-bark-native-no-render-v1  --old-stage "$O" --grounded-stage "$G" --asymmetric-stage "$ASYM" --garden-stage "$GARDEN" --r4-stage "$R4" --r5-stage "$R5" --r5-review-stage "$REVIEW5" --pure-read-stage "$PURE"  --meadow-stage "$MEADOW" --optional-ground-stage "$OPT" --new-stage "$NEW" --cache "$C"  --runtime-guard "$ASYM/asymmetric_root_bark_native_guard.py" --old-source-proof "$OLDPROOF"  --prior-author "$M/$N.author.json" --prior-author-guard "$M-state/R5-Rounded-Original-Root-Bark-Native-Guard-Receipt.json"  --prior-readback "$Q/Native-Lifecycle-Readback.json" --prior-reopen-guard "$Q-state/R5-Rounded-Original-Root-Bark-Native-Guard-Receipt.json"  --prior-optical-receipt "$PIC/Native-Cambial-Review-Receipt.json" --prior-optical-png "$PNG"  --master "$CUR/$CN.blend" --master-sha "$CURRENT" --author-receipt "$CUR/$CN.author.json" --author-receipt-sha "$AR" --author-guard "$CUR-state/R6-Side-Root-Mantle-Native-Guard-Receipt.json" --author-guard-sha "$AG" --out "$OUT" --state "$STATE"
