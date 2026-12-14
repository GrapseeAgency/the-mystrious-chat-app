#!/usr/bin/env bash
# Bash; official Blender 4.3.2, OpenImageDenoise 2.3. Do not run inside a frozen archive.
set -eu
cd "$(dirname "$0")/.."
target=${TARGET:-$PWD/Wisteria-Kasaneiro.blend}
export OMP_NUM_THREADS=${THREADS:-2} OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
prior(){
 : "${PREVIOUS:?provide directory with Wisteria-Fuji.blend}"
 target="$PREVIOUS/Wisteria-Fuji.blend"
 echo "2d534348312d1efce375a54907426a453fbae97088604925e5ebb41cb0591225  $target" | sha256sum -c -
 echo "d363aa7b31059d1cce5c142b8b01519c8c4eba152feafe78eec6aab2524b65a9  $PREVIOUS/SHA256SUMS" | sha256sum -c -
}
case "${1:-}" in
 audit)
  : "${PREVIOUS:?provide previous package}" "${READBACK:?provide scratch folder}"
  (prior; run petalcheck)
  run petalcheck
  python3 source/cross.py "$READBACK"
  run check
  python3 source/lineage.py "$PREVIOUS" ;;
 baseline)
  prior
  # 60:689:8:92:Fuji-Midpoint 60:696:8:92:Fuji-Lifting 60:706:8:92:Fuji-Open 61:741:8:92:Fuji-Tired
  for name in Midpoint Lifting Open Tired; do
   file=Fuji-$name.png
   entry=$(grep -F "  $file" "$PREVIOUS/SHA256SUMS")
   (cd "$PREVIOUS";echo "$entry"|sha256sum -c -)
   cp "$PREVIOUS/$file" .
   echo "$entry"|sha256sum -c -
  done ;;
 detail)
  run still 60:689:8:92:Kasaneiro-Midpoint 60:696:8:92:Kasaneiro-Lifting 60:706:8:92:Kasaneiro-Open 61:741:8:92:Kasaneiro-Tired 64:679:8:90:Kasaneiro-Rolled 64:686:8:90:Kasaneiro-Opening 65:699:8:90:Kasaneiro-Claws 63:715:8:92:Kasaneiro-Spray 39:726:8:88:Kasaneiro-Curtain 41:752:8:92:Kasaneiro-Release 41:755:8:92:Kasaneiro-Falling 64:1047:8:90:Kasaneiro-Second-Turn 64:1064:8:90:Kasaneiro-Second-Spring ;;
 adult)
  COMPACT=1 run still 20:726:8:94:Kasaneiro-Adult ;;
 profile)
  : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
  echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" | sha256sum -c -
  COMPACT=1 run still 21:726:8:100:Kasaneiro-Profile ;;
 close)
  folder=${FRAMES:?provide an empty frames folder}
  mapfile -t shots < source/close.txt
  run close "$folder" "${shots[@]}"
  python3 source/encode.py "$folder" close ;;
 *) echo "Choose audit, baseline, detail, adult, profile or close." >&2;exit 1 ;;
esac
