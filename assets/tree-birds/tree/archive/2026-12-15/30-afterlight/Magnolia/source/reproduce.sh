#!/bin/bash
set -euo pipefail
R=$(cd "$(dirname "$0")/.." && pwd)
cd "$R"
sha256sum -c SHA256SUMS
B=${B:-blender}
PARENT=${PARENT:?Set the folder with the exact older Magnolia-Forkline.blend}
OUT=${OUT:?Set a new scratch output folder}
MASTER="$PARENT/Magnolia-Forkline.blend"
echo "061577bf4fed25ef280e721e75fe1d283b9f5c08badbe226250df0f0574d21b3  $MASTER" | sha256sum -c -
test ! -e "$OUT"
mkdir -p "$OUT/proof"
b() { "$B" -b -t "${BLENDER_THREADS:-6}" --disable-autoexec "$1" --python-exit-code 1 -P "$2" -- "${@:3}"; }
if [ "${BUILD_EDITABLE:-0}" = 1 ]; then
  # The compact source record already pins sampled Blender output and
  # previous mesh ownership by exact parent bytes. An additional capture
  # example below shows how to obtain those survey bytes again.
  b "$MASTER" "$R/source/afterlight.py" "$OUT/editable" "$R/landings"
  # Blender may use different compression across builds; archive SHA
  # only applies to the delivered bytes. The live proofs accept the
  # independently computed SHA of this reopened save.
  NEW="$OUT/editable/Magnolia-Afterlight.blend"
else
  NEW="$R/Magnolia-Afterlight.blend"
fi
b "$NEW" "$R/source/check-rest.py" "$OUT/proof" "$R/landings"
b "$MASTER" "$R/source/check-lineage.py" "$OUT/proof" "$NEW"
# Native capture + lens example:
# b "$MASTER" "$R/source/capture-annual.py" "$OUT/capture" 01 2 24 25
# b "$NEW" "$R/source/photo.py" "$OUT/photos" "$R/ground-lenses.json" close First-winter Second-day
