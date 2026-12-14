#!/usr/bin/env bash
# Bash; official Blender 4.3.2, OpenImageDenoise 2.3. Do not run inside a frozen archive.
set -eu
cd "$(dirname "$0")/.."
target=${TARGET:-$PWD/Wisteria-Aoba.blend}
export OMP_NUM_THREADS=${THREADS:-2} OPENBLAS_NUM_THREADS=1
run(){ blender -t "${THREADS:-2}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"; }
prior(){
 : "${PREVIOUS:?provide directory with Wisteria-Kasaneiro.blend}"
 target="$PREVIOUS/Wisteria-Kasaneiro.blend"
 echo "3c61d12b805d1f6c6096646a0cb4fa745332efeb2d51c8565eb1813a2e8388d8  $target" | sha256sum -c -
 echo "d9a09882c592317d2595482710cfe1770686b89368acbc6817949e16211065b1  $PREVIOUS/SHA256SUMS" | sha256sum -c -
}
case "${1:-}" in
 audit)
  : "${PREVIOUS:?provide previous package}" "${READBACK:?provide scratch folder}"
  (prior; run prior)
  run check
  python3 source/cross.py "$READBACK"
  python3 source/lineage.py "$PREVIOUS" ;;
 baseline)
  prior
  # 60:696:8:92:Kasaneiro-Lifting 61:741:8:92:Kasaneiro-Tired 41:752:8:92:Kasaneiro-Release 41:755:8:92:Kasaneiro-Falling
  for name in Lifting Tired Release Falling; do
   file=Kasaneiro-$name.png
   entry=$(grep -F "  $file" "$PREVIOUS/SHA256SUMS")
   (cd "$PREVIOUS";echo "$entry"|sha256sum -c -)
   cp "$PREVIOUS/$file" .
   echo "$entry"|sha256sum -c -
  done ;;
 detail)
  for block in seasons pinnae airborne; do bash source/proofs.sh "$block"; done ;;
 seasons)
  run still 34:4:8:79:Aoba-Cutting 43:93:6:74:Aoba-Slender 36:151:8:79:Aoba-First-Winter 37:186:8:79:Aoba-First-Return 43:527:6:74:Aoba-Older 55:570:6:69:Aoba-Gold 55:624:6:69:Aoba-Bare 64:686:8:87:Aoba-Opening 60:696:8:92:Aoba-Lifting 61:741:8:92:Aoba-Tired ;;
 pinnae)
  run still 41:752:8:92:Aoba-Release 41:755:8:92:Aoba-Falling 66:755:8:88:Aoba-Pinna 69:755:8:88:Aoba-Taper ;;
 airborne)
  run still 67:754:8:80:Aoba-Freed 67:765:8:80:Aoba-Carried 67:780:8:80:Aoba-Descent 68:785:8:88:Aoba-Rest 64:1064:8:88:Aoba-Second-Spring ;;
 adult)
  COMPACT=1 run still 20:726:8:94:Aoba-Adult ;;
 profile)
  : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
  echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" | sha256sum -c -
  COMPACT=1 run still 21:726:8:100:Aoba-Profile ;;
 close)
  folder=${FRAMES:?provide an empty frames folder}
  mapfile -t shots < source/close.txt
  # Release the first mature flowering session before loading the second spring.
  run close "$folder" "${shots[@]:0:10}"
  bash source/proofs.sh spring ;;
 spring)
  folder=${FRAMES:?provide the same frames folder}
  mapfile -t shots < source/close.txt
  [[ ${#shots[@]} == 11 && ${shots[10]} == 64:1046:1064:3:4 ]]
  run close "$folder" "${shots[10]}"
  python3 source/encode.py "$folder" close ;;
 *) echo "Choose audit, baseline, detail, adult, profile or close." >&2;exit 1 ;;
esac
