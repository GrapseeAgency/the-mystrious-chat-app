#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
target="${TARGET:-$PWD/Wisteria-Nebari.blend}"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
case "${1:-}" in
 audit)
 run check
 if [[ -n "${PREVIOUS:-}" ]]; then python3 source/lineage.py "$PREVIOUS"; fi ;;
 baseline)
 : "${PREVIOUS:?provide directory with Wisteria-Kioku.blend}"
 target="$PREVIOUS/Wisteria-Kioku.blend"
 echo "83e4086cb42cfd8038d27b4c4b1cb348d35d32b5027ff04767057ae7e4a7dc33  $target" | sha256sum -c -
 blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P source/checkbase.py -P source/still.py -- 26:219:6:82:Kioku-Same-Camera 43:357:7:79:Kioku-Shoulder ;;
 detail)
 run still 25:1:6:76:Nebari-Cutting 51:1:8:89:Nebari-First-Roots 51:110:8:89:Nebari-Establishing 26:219:6:82:Nebari-Same-Camera 52:265:8:88:Nebari-Fork 43:357:7:79:Nebari-Shoulder 49:401:8:89:Nebari-Broadening 50:519:10:94:Nebari-Underground 49:527:9:92:Nebari-Flare 53:526:8:80:Nebari-Before 53:527:8:80:Nebari-After ;;
 adult)
 COMPACT=1 run still 20:726:8:94:Nebari-Adult ;;
 profile)
 : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
 echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" | sha256sum -c -
 COMPACT=1 run still 21:726:8:100:Nebari-Profile ;;
 film)
 folder=${FRAMES:-motion-frames}
 mapfile -t shots < source/pacing.txt
 run film "$folder" "${shots[@]}"
 python3 source/encode.py "$folder" ;;
 *) echo "Choose audit, baseline, detail, adult, profile or film." >&2;exit 1 ;;
esac
