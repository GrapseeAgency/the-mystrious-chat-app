#!/usr/bin/env bash
# Bash, official Blender 4.3.2 and CPU OpenImageDenoise 2.3.
# Supply PREVIOUS, FRAMES and GROUND via absolute paths.
set -eu
cd "$(dirname "$0")/.."
target=${TARGET:-$PWD/Wisteria-Fuji.blend}
export OMP_NUM_THREADS=${THREADS:-2} OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
prior(){ : "${PREVIOUS:?provide directory with Wisteria-Hikari.blend}"
 target="$PREVIOUS/Wisteria-Hikari.blend"
 echo "8894c3e2bee52ced989f1d35f4b135e53e8062f0b56ca966af08a5e54faa19a5  $target" | sha256sum -c -; }
case "${1:-}" in
 audit)
  : "${PREVIOUS:?provide previous package}"
  (prior; run petalcheck)
  run petalcheck
  run check
  python3 source/lineage.py "$PREVIOUS" ;;
 baseline)
  prior;run still 60:689:8:92:Hikari-Midpoint 60:706:8:92:Hikari-Open ;;
 detail)
  run still 60:679:8:92:Fuji-Rolled 60:689:8:92:Fuji-Midpoint 61:689:8:92:Fuji-Fold 60:696:8:92:Fuji-Lifting 60:706:8:92:Fuji-Open 63:715:8:92:Fuji-Spray 39:726:8:88:Fuji-Curtain 61:741:8:92:Fuji-Tired 41:752:8:92:Fuji-Release 41:755:8:92:Fuji-Falling 60:1047:8:92:Fuji-Second-Turn 60:1064:8:92:Fuji-Second-Spring ;;
 adult)
  COMPACT=1 run still 20:726:8:94:Fuji-Adult ;;
 profile)
  : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
  echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" | sha256sum -c -
  COMPACT=1 run still 21:726:8:100:Fuji-Profile ;;
 close)
  folder=${FRAMES:?provide an empty frames folder}
  mapfile -t shots < source/close.txt
  run close "$folder" "${shots[@]}"
  python3 source/encode.py "$folder" close ;;
 *) echo "Choose audit, baseline, detail, adult, profile or close." >&2;exit 1 ;;
esac

