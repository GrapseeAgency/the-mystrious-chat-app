#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
target="${TARGET:-$PWD/Wisteria-Kasumi.blend}"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
case "${1:-}" in
 audit)
 run check
 if [[ -n "${PREVIOUS:-}" ]]; then python3 source/lineage.py "$PREVIOUS"; fi ;;
 detail) 
 run still 38:690:8:76:Kasumi-Buds 38:706:12:86:Kasumi-Opening 38:726:16:89:Kasumi-Banner 39:716:12:91:Kasumi-Cascade 40:733:12:76:Kasumi-Tip 41:before:9:87:Kasumi-Before 41:after:9:87:Kasumi-After ;;
 adult)
 COMPACT=1 run still 20:726:9:94:Kasumi-Adult ;;
 profile)
 : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
 echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" | sha256sum -c -
 COMPACT=1 run still 21:726:8:100:Kasumi-Profile ;;
 film)
 folder=${FRAMES:-motion-frames}
 mapfile -t shots < source/pacing.txt
 run film "$folder" "${shots[@]}"
 python3 source/encode.py "$folder" ;;
 *) echo "Choose audit, detail, adult, profile or film." >&2;exit 1 ;;
esac
