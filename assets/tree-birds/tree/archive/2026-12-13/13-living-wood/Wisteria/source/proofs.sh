#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
target="${TARGET:-$PWD/Wisteria-Kioku.blend}"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
case "${1:-}" in
 audit)
 run check
 if [[ -n "${PREVIOUS:-}" ]]; then python3 source/lineage.py "$PREVIOUS"; fi ;;
 baseline)
 : "${PREVIOUS:?provide directory with Wisteria-Kasumi.blend}"
 target="$PREVIOUS/Wisteria-Kasumi.blend"
 echo "a4c726844cad2799d86adf5106a0fb04888a19303930ed31c4078420f2603e96  $target" | sha256sum -c -
 run still 26:401:8:92:Kasumi-Same-Camera ;;
 detail)
 run still 25:1:6:76:Kioku-Cutting 26:93:6:82:Kioku-Green 26:219:6:82:Kioku-Brown 47:228:7:76:Kioku-Lateral 42:232:8:88:Kioku-Uncut 42:233:12:88:Kioku-Cut 42:269:12:88:Kioku-Closing 42:325:12:88:Kioku-Trace 26:401:8:92:Kioku-Same-Camera 44:519:9:83:Kioku-Coils 26:527:8:92:Kioku-Silver ;;
 adult)
 COMPACT=1 run still 20:726:8:94:Kioku-Adult ;;
 profile)
 : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
 echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" | sha256sum -c -
 COMPACT=1 run still 21:726:8:100:Kioku-Profile ;;
 film)
 folder=${FRAMES:-motion-frames}
 mapfile -t shots < source/pacing.txt
 run film "$folder" "${shots[@]}"
 python3 source/encode.py "$folder" ;;
 *) echo "Choose audit, baseline, detail, adult, profile or film." >&2;exit 1 ;;
esac
