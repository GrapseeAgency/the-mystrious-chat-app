# Root only: one distinct Sweetgum original primary C1 stock independent native reopen.
set -eu
B=/workspace/shared/rare-trees-dec25
NEW="$B/paired-primary-collar-birth-seat-c1-source-study"
G="$B/grounded-cambial-pair-v52-v41-source"
ASYM="$B/asymmetric-grounded-root-bark-source-study"
GARDEN="$B/paired-fine-root-garden-r3-source-study"
M0="$B/american-sweetgum-v41r3-garden-native-author-first"
R0="$B/american-sweetgum-v41r3-garden-native-reopen-first"
N0="American-Sweetgum-Fine-Root-Garden-v4.1r3"
M="$B/american-sweetgum-v41r3c1-primary-junctions-native-author-first"
N="American-Sweetgum-Living-Scaffold-Junctions-v4.1r3c1"
OUT="$B/american-sweetgum-v41r3c1-primary-junctions-native-reopen-first"
STATE="$OUT-state"
test ! -e "$OUT"; test ! -e "$STATE"
mkdir "$OUT" "$STATE"
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$NEW/paired_primary_collar_native_guard.py" \
 --species sweetgum --mode reopen --authorization rare-paired-primary-living-junctions-native-no-render-v1 \
 --old-stage "$B/american-sweetgum-v4-cambial-crown" --grounded-stage "$G" --asymmetric-stage "$ASYM" \
 --garden-stage "$GARDEN" --meadow-stage "$B/grounded-living-meadow-source-study" \
 --optional-ground-stage "$B/cambial-optional-ground-source-study" --new-stage "$NEW" \
 --cache "$B/sweetgum-v41-exact-old-topology-inputs" --runtime-guard "$ASYM/asymmetric_root_bark_native_guard.py" \
 --old-source-proof "$G/Sweetgum-V41-Source-Proof.json" \
 --prior-author "$M0/$N0.author.json" --prior-author-guard "$M0-state/Fine-Root-Garden-Native-Guard-Receipt.json" \
 --prior-readback "$R0/Native-Lifecycle-Readback.json" --prior-reopen-guard "$R0-state/Fine-Root-Garden-Native-Guard-Receipt.json" \
 --master "$M/$N.blend" --master-sha 08c90a2c713842262abe9b0c3c5737002791752a3f46ff966ece31808d679311 \
 --author-receipt "$M/$N.author.json" --author-receipt-sha 1f26bd339c14a67210e3c5a616b26e284a30c7ea5775d9025247c8794aafc95e \
 --author-guard "$M-state/Primary-Living-Junctions-Native-Guard-Receipt.json" --author-guard-sha 4e483a3512a03a4265f2658db36bd3e23e392a5014d895096313d2ce809e3a3a \
 --out "$OUT" --state "$STATE"
