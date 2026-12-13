#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
target="${TARGET:-$PWD/Wisteria-Shizuku.blend}"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
if [[ "${1:-}" == "audit" ]]; then
 run audit
 run gauge
 run attachment
elif [[ "${1:-}" == "stills" ]]; then
 COMPACT=1 run still 20:726:10:100:Shizuku-Bloom 27:726:9:82:Shizuku-Portrait 29:726:8:72:Shizuku-Curtain 30:726:8:72:Shizuku-Eye
 run still 28:817:8:85:Shizuku-Whip
elif [[ "${1:-}" == "profile" ]]; then
 : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
 echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" | sha256sum -c -
 COMPACT=1 run still 21:726:8:100:Shizuku-Profile
elif [[ "${1:-}" == "film" ]]; then
 folder=${FRAMES:-motion-frames}
 mapfile -t shots <source/pacing.txt
 run film "$folder" "${shots[@]}"
 python3 source/encode.py "$folder"
else
 echo 'Choose audit, stills, profile or film.' >&2; exit 1
fi
