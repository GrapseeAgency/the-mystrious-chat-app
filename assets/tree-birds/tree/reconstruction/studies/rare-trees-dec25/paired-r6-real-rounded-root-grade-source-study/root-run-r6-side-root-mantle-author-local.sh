#!/usr/bin/env bash
# Root only, one distinct exact species R6 native author, no render/reopen.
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
 OUT="$B/autumn-gold-ginkgo-v52r6-living-crests-and-fissures-native-author-first"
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
 OUT="$B/american-sweetgum-v41r6-living-crests-and-fissures-native-author-first"
 ;;
*) exit 2;;
esac
STATE="$OUT-state"
test ! -e "$OUT";test ! -e "$STATE";mkdir -m 700 "$OUT" "$STATE"
exec env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$NEW/r6_side_body_mantle_native_guard.py"  --species "$1" --mode author --authorization rare-paired-r6-rounded-side-root-mantle-bark-native-no-render-v1  --old-stage "$O" --grounded-stage "$G" --asymmetric-stage "$ASYM" --garden-stage "$GARDEN" --r4-stage "$R4" --r5-stage "$R5" --r5-review-stage "$REVIEW5" --pure-read-stage "$PURE"  --meadow-stage "$MEADOW" --optional-ground-stage "$OPT" --new-stage "$NEW" --cache "$C"  --runtime-guard "$ASYM/asymmetric_root_bark_native_guard.py" --old-source-proof "$OLDPROOF"  --prior-author "$M/$N.author.json" --prior-author-guard "$M-state/R5-Rounded-Original-Root-Bark-Native-Guard-Receipt.json"  --prior-readback "$Q/Native-Lifecycle-Readback.json" --prior-reopen-guard "$Q-state/R5-Rounded-Original-Root-Bark-Native-Guard-Receipt.json"  --prior-optical-receipt "$PIC/Native-Cambial-Review-Receipt.json" --prior-optical-png "$PNG"  --master "$M/$N.blend" --master-sha "$MASTER" --out "$OUT" --state "$STATE"
