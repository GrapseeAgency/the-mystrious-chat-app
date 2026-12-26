# Root-run only, one separately coordinated native slot. Do not execute both.
set -eu
B=/workspace/shared/rare-trees-dec25
NEW="$B/paired-primary-collar-birth-seat-c1-source-study"
G="$B/grounded-cambial-pair-v52-v41-source"
ASYM="$B/asymmetric-grounded-root-bark-source-study"
GARDEN="$B/paired-fine-root-garden-r3-source-study"
MEADOW="$B/grounded-living-meadow-source-study"
OPT="$B/cambial-optional-ground-source-study"
case "$1" in
ginkgo)
  O="$B/autumn-gold-ginkgo-v51-cambial-crown"
  C="$B/autumn-gold-ginkgo-v51-exact-source-cache"
  M0="$B/autumn-gold-ginkgo-v52r3-garden-native-author-first"
  R0="$B/autumn-gold-ginkgo-v52r3-garden-native-reopen-first"
  N="Autumn-Gold-Ginkgo-Fine-Root-Garden-v5.2r3"
  MASTER="58a5302b56d16a2502281ccec23a930b5e3fdd624ffc2f3f45ae008c2a663201"
  OLDPROOF="$G/Ginkgo-V52-Source-Proof.json"
  OUT="$B/autumn-gold-ginkgo-v52r3c1-primary-junctions-native-author-first"
  ;;
sweetgum)
  O="$B/american-sweetgum-v4-cambial-crown"
  C="$B/sweetgum-v41-exact-old-topology-inputs"
  M0="$B/american-sweetgum-v41r3-garden-native-author-first"
  R0="$B/american-sweetgum-v41r3-garden-native-reopen-first"
  N="American-Sweetgum-Fine-Root-Garden-v4.1r3"
  MASTER="18af429ff92c0146223255be5d71261286950eb10746e64aadb37e19721cb703"
  OLDPROOF="$G/Sweetgum-V41-Source-Proof.json"
  OUT="$B/american-sweetgum-v41r3c1-primary-junctions-native-author-first"
  ;;
*) echo "choose exactly one species" >&2; exit 2;;
esac
STATE="$OUT-state"
test ! -e "$OUT"; test ! -e "$STATE"
mkdir "$OUT" "$STATE"
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$NEW/paired_primary_collar_native_guard.py" \
  --species "$1" --mode author --authorization rare-paired-primary-living-junctions-native-no-render-v1 \
  --old-stage "$O" --grounded-stage "$G" --asymmetric-stage "$ASYM" --garden-stage "$GARDEN" \
  --meadow-stage "$MEADOW" --optional-ground-stage "$OPT" --new-stage "$NEW" --cache "$C" \
  --runtime-guard "$ASYM/asymmetric_root_bark_native_guard.py" --old-source-proof "$OLDPROOF" \
  --prior-author "$M0/$N.author.json" --prior-author-guard "$M0-state/Fine-Root-Garden-Native-Guard-Receipt.json" \
  --prior-readback "$R0/Native-Lifecycle-Readback.json" --prior-reopen-guard "$R0-state/Fine-Root-Garden-Native-Guard-Receipt.json" \
  --master "$M0/$N.blend" --master-sha "$MASTER" --out "$OUT" --state "$STATE"
