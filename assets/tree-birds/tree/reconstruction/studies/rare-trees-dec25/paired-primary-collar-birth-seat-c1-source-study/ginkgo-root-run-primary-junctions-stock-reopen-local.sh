# Root only: one distinct Ginkgo original primary C1 stock independent native reopen.
set -eu
B=/workspace/shared/rare-trees-dec25
NEW="$B/paired-primary-collar-birth-seat-c1-source-study"
G="$B/grounded-cambial-pair-v52-v41-source"
ASYM="$B/asymmetric-grounded-root-bark-source-study"
GARDEN="$B/paired-fine-root-garden-r3-source-study"
M0="$B/autumn-gold-ginkgo-v52r3-garden-native-author-first"
R0="$B/autumn-gold-ginkgo-v52r3-garden-native-reopen-first"
N0="Autumn-Gold-Ginkgo-Fine-Root-Garden-v5.2r3"
M="$B/autumn-gold-ginkgo-v52r3c1-primary-junctions-native-author-first"
N="Autumn-Gold-Ginkgo-Living-Scaffold-Junctions-v5.2r3c1"
OUT="$B/autumn-gold-ginkgo-v52r3c1-primary-junctions-native-reopen-first"
STATE="$OUT-state"
test ! -e "$OUT"; test ! -e "$STATE"
mkdir "$OUT" "$STATE"
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$NEW/paired_primary_collar_native_guard.py" \
 --species ginkgo --mode reopen --authorization rare-paired-primary-living-junctions-native-no-render-v1 \
 --old-stage "$B/autumn-gold-ginkgo-v51-cambial-crown" --grounded-stage "$G" --asymmetric-stage "$ASYM" \
 --garden-stage "$GARDEN" --meadow-stage "$B/grounded-living-meadow-source-study" \
 --optional-ground-stage "$B/cambial-optional-ground-source-study" --new-stage "$NEW" \
 --cache "$B/autumn-gold-ginkgo-v51-exact-source-cache" --runtime-guard "$ASYM/asymmetric_root_bark_native_guard.py" \
 --old-source-proof "$G/Ginkgo-V52-Source-Proof.json" \
 --prior-author "$M0/$N0.author.json" --prior-author-guard "$M0-state/Fine-Root-Garden-Native-Guard-Receipt.json" \
 --prior-readback "$R0/Native-Lifecycle-Readback.json" --prior-reopen-guard "$R0-state/Fine-Root-Garden-Native-Guard-Receipt.json" \
 --master "$M/$N.blend" --master-sha 6be4ad2574863d9d95e2609dc051a0331a2d75e9b2253446c3e6c81abfdb61bd \
 --author-receipt "$M/$N.author.json" --author-receipt-sha 892462f97613fc75b194835332aa6578f522ee4736f89f927ef58b78f9446dfb \
 --author-guard "$M-state/Primary-Living-Junctions-Native-Guard-Receipt.json" --author-guard-sha 8bdd77cce2dded2f5f4905e46ebeecec10f123935d4834040130fa74675e15b1 \
 --out "$OUT" --state "$STATE"
