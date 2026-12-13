#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
target="${TARGET:-$PWD/Wisteria-Hikari.blend}"
export OMP_NUM_THREADS=${THREADS:-2} OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
case "${1:-}" in
 audit)
 run check
 if [[ -n "${PREVIOUS:-}" ]]; then python3 source/lineage.py "$PREVIOUS"; fi ;;
 baseline)
 : "${PREVIOUS:?provide directory with Wisteria-Nebari.blend}"
 target="$PREVIOUS/Wisteria-Nebari.blend"
 echo "15356d3fce363fe67a26bd8025a59ca7dc1010a33867d8a58001e4ef7235ebb5  $target" | sha256sum -c -
 blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P source/runnercheck.py -P source/still.py -- 55:527:8:100:Nebari-Same-Camera
 if [[ -f hikari-runners.json && -f verified.json ]];then python3 source/lineage.py "$PREVIOUS"; fi ;;
 detail)
 run still 55:425:8:89:Hikari-First 55:459:8:89:Hikari-Unfurling 55:527:8:100:Hikari-Same-Camera 56:527:10:100:Hikari-Axil 57:527:8:91:Hikari-Lower-Runner 58:527:8:91:Hikari-Reverse 59:527:8:91:Hikari-Upper-Runner ;;
 seasons)
 run still 55:570:8:90:Hikari-Ochre 55:594:8:90:Hikari-Landing 55:624:8:90:Hikari-Winter 55:686:8:90:Hikari-Return ;;
 adult)
 COMPACT=1 run still 20:726:8:94:Hikari-Adult ;;
 profile)
 : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
 echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" | sha256sum -c -
 COMPACT=1 run still 21:726:8:100:Hikari-Profile ;;
 close)
 folder=${FRAMES:-motion-frames}/close
 mapfile -t shots < source/close.txt
 run close "$folder" "${shots[@]}"
 python3 source/encode.py "$folder" close ;;
 film)
 folder=${FRAMES:-motion-frames}
 mapfile -t shots < source/pacing.txt
 run film "$folder" "${shots[@]}"
 python3 source/encode.py "$folder" ;;
 *) echo "Choose audit, baseline, detail, seasons, adult, profile, film or close." >&2;exit 1 ;;
esac
