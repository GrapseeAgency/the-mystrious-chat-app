# Root-run only, one separately coordinated native author slot.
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
  N="Autumn-Gold-Ginkgo-Root-and-Grain-v5.2r4"
  MASTER="4a98be675bbcfb4cc24d778a724f573fec9d22049a7f74b1eb379e8db78de72e"
  OLDPROOF="$G/Ginkgo-V52-Source-Proof.json"
  PIC="$B/ginkgo-v52r4-native-root-crop-f0506-first"
  PNG="$PIC/Cambial-ginkgo-adult-root-front-cropped-f0506.png"
  OUT="$B/autumn-gold-ginkgo-v52r5-rounded-root-bodies-native-author-first"
  ;;
sweetgum)
  O="$B/american-sweetgum-v4-cambial-crown"
  C="$B/sweetgum-v41-exact-old-topology-inputs"
  M0="$B/american-sweetgum-v41r4-root-grain-native-author-first"
  R0="$B/american-sweetgum-v41r4-root-grain-native-reopen-first"
  N="American-Sweetgum-Root-and-Grain-v4.1r4"
  MASTER="013fe0820ab4f9345fb704efdef22e08112a0ded44fa879e18a6c00f77a04a79"
  OLDPROOF="$G/Sweetgum-V41-Source-Proof.json"
  PIC="$B/sweetgum-v41r4-native-root-front-f0506-first"
  PNG="$PIC/Cambial-sweetgum-adult-root-front-f0506.png"
  OUT="$B/american-sweetgum-v41r5-rounded-root-bodies-native-author-first"
  ;;
*) echo "choose exactly one species" >&2; exit 2;;
esac
STATE="$OUT-state"
test ! -e "$OUT"; test ! -e "$STATE"
mkdir "$OUT" "$STATE"
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$NEW/r5_native_guard.py" \
 --species "$1" --mode author --authorization rare-paired-r5-rounded-root-body-bark-native-no-render-v1 \
 --old-stage "$O" --grounded-stage "$G" --asymmetric-stage "$ASYM" --garden-stage "$GARDEN" --r4-stage "$R4" \
 --meadow-stage "$MEADOW" --optional-ground-stage "$OPT" --new-stage "$NEW" --cache "$C" \
 --runtime-guard "$ASYM/asymmetric_root_bark_native_guard.py" --old-source-proof "$OLDPROOF" \
 --prior-author "$M0/$N.author.json" --prior-author-guard "$M0-state/R4-Root-Grain-Turf-Native-Guard-Receipt.json" \
 --prior-readback "$R0/Native-Lifecycle-Readback.json" --prior-reopen-guard "$R0-state/R4-Root-Grain-Turf-Native-Guard-Receipt.json" \
 --prior-optical-receipt "$PIC/Native-Cambial-Review-Receipt.json" --prior-optical-png "$PNG" \
 --master "$M0/$N.blend" --master-sha "$MASTER" --out "$OUT" --state "$STATE"
