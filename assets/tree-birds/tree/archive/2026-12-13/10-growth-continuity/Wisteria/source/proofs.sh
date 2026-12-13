#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
target="${TARGET:-$PWD/Wisteria-Ibuki.blend}"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
case "${1:-}" in
 audit)
 run check
 if [[ -n "${PREVIOUS:-}" ]]; then python3 source/lineage.py "$PREVIOUS"; fi ;;
 stills)
 run still 25:1:9:94:Ibuki-Cutting 31:12:10:88:Ibuki-Silk 25:76:9:94:Ibuki-Searching 25:121:8:90:Ibuki-First-Autumn 32:142:10:92:Ibuki-Leaf-Litter 25:206:9:94:Ibuki-Renewal 25:307:8:90:Ibuki-Training ;;
 adult)
 COMPACT=1 run still 20:726:9:94:Ibuki-Adult ;;
 profile)
 : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
 echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" | sha256sum -c -
 COMPACT=1 run still 21:726:8:100:Ibuki-Profile ;;
 film)
 folder=${FRAMES:-motion-frames}
 mapfile -t shots < source/pacing.txt
 run film "$folder" "${shots[@]}"
 python3 source/encode.py "$folder" ;;
 *) echo "Choose audit, stills, adult, profile or film." >&2;exit 1 ;;
esac
