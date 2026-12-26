# Root only: one exact current R5 native independent stock reopen.
set -eu
B=/workspace/shared/rare-trees-dec25
NEW="$B/paired-r5-rounded-buttress-source-study"
G="$B/grounded-cambial-pair-v52-v41-source"
ASYM="$B/asymmetric-grounded-root-bark-source-study"
GARDEN="$B/paired-fine-root-garden-r3-source-study"
R4="$B/paired-r4-curvilinear-root-source-study"
MEADOW="$B/grounded-living-meadow-source-study"
OPT="$B/cambial-optional-ground-source-study"
case "$1" in
ginkgo)
 O="$B/autumn-gold-ginkgo-v51-cambial-crown"
 C="$B/autumn-gold-ginkgo-v51-exact-source-cache"
 M0="$B/autumn-gold-ginkgo-v52r4-root-grain-native-author-first"
 R0="$B/autumn-gold-ginkgo-v52r4-root-grain-native-reopen-first"
 N0=Autumn-Gold-Ginkgo-Root-and-Grain-v5.2r4
 M="$B/autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-author-first"
 N=Autumn-Gold-Ginkgo-Rounded-Root-Bodies-v5.2r5
 MASTER=543a057960a4078ffee219d9c6519d8b7e45383f19030f349b004380f896c8aa
 AR=a5ed38417dfcc02cee7b24705b41d5bc4b754b4e19c978a8faf1251eb4ba22bd
 AG=3fd516a4fd618b14bb0f982ffe2b21694c9b40dcedd64c83105c921beb785717
 OLDPROOF="$G/Ginkgo-V52-Source-Proof.json"
 PIC="$B/ginkgo-v52r4-native-root-crop-f0506-first"
 PNG="$PIC/Cambial-ginkgo-adult-root-front-cropped-f0506.png"
 OUT="$B/autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-reopen-exact-scene-id-first"
 ;;
sweetgum)
 O="$B/american-sweetgum-v4-cambial-crown"
 C="$B/sweetgum-v41-exact-old-topology-inputs"
 M0="$B/american-sweetgum-v41r4-root-grain-native-author-first"
 R0="$B/american-sweetgum-v41r4-root-grain-native-reopen-first"
 N0=American-Sweetgum-Root-and-Grain-v4.1r4
 M="$B/american-sweetgum-v41r5-rounded-root-bodies-native-author-first"
 N=American-Sweetgum-Rounded-Root-Bodies-v4.1r5
 MASTER=625a90e9f5204d446470f1beeaa9828cdb56123c033b730a6e5c0e1d67b46cdd
 AR=696f525d61f66b6a6cb2c9baa41b3600b552493e19cc6be62251b0ccb9c224cf
 AG=ded22fd7b75f9ad83230a2b66d58a52c89a6eca97f22e17725b1fb009a306ddc
 OLDPROOF="$G/Sweetgum-V41-Source-Proof.json"
 PIC="$B/sweetgum-v41r4-native-root-front-f0506-first"
 PNG="$PIC/Cambial-sweetgum-adult-root-front-f0506.png"
 OUT="$B/american-sweetgum-v41r5-rounded-root-bodies-native-reopen-exact-scene-id-first"
 ;;
*) exit 2;;
esac
STATE="$OUT-state"
test ! -e "$OUT"; test ! -e "$STATE"; mkdir "$OUT" "$STATE"
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$B/paired-r5-rounded-root-matched-optical-source/r5_native_stock_guard_exact_scene_id.py" \
 --species "$1" --mode reopen --authorization rare-paired-r5-rounded-root-body-stock-exact-scene-id-v1 \
 --old-stage "$O" --grounded-stage "$G" --asymmetric-stage "$ASYM" --garden-stage "$GARDEN" --r4-stage "$R4" \
 --meadow-stage "$MEADOW" --optional-ground-stage "$OPT" --new-stage "$NEW" --cache "$C" \
 --runtime-guard "$ASYM/asymmetric_root_bark_native_guard.py" --old-source-proof "$OLDPROOF" \
 --prior-author "$M0/$N0.author.json" --prior-author-guard "$M0-state/R4-Root-Grain-Turf-Native-Guard-Receipt.json" \
 --prior-readback "$R0/Native-Lifecycle-Readback.json" --prior-reopen-guard "$R0-state/R4-Root-Grain-Turf-Native-Guard-Receipt.json" \
 --prior-optical-receipt "$PIC/Native-Cambial-Review-Receipt.json" --prior-optical-png "$PNG" \
 --master "$M/$N.blend" --master-sha "$MASTER" --author-receipt "$M/$N.author.json" --author-receipt-sha "$AR" \
 --author-guard "$M-state/R5-Rounded-Original-Root-Bark-Native-Guard-Receipt.json" --author-guard-sha "$AG" --out "$OUT" --state "$STATE"
