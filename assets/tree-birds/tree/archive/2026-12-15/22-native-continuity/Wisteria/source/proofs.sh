#!/usr/bin/env bash
# Work in a fresh copy. The published package is the result, not a build path.
set -eu
cd "$(dirname "$0")/.."
target=${TARGET:-$PWD/Wisteria-Grain.blend}
export TARGET=$target OMP_NUM_THREADS=${THREADS:-7} OPENBLAS_NUM_THREADS=1 OIDN_NUM_THREADS=${THREADS:-7}
run(){
  if [[ "$1" = still && "${GRAIN_RESUME:-0}" = 1 ]]; then
    local all_present=1
    for spec in "${@:2}";do
      if ! test -s "${spec##*:}.png";then all_present=0;fi
    done
    if [[ "$all_present" = 1 ]];then return;fi
  fi
  local prefix=()
  if [[ -n "${NATIVE_LOCK:-}" ]]; then prefix=(flock -x "$NATIVE_LOCK"); fi
  "${prefix[@]}" blender -t "${THREADS:-7}" -b --factory-startup --disable-autoexec "$target" --python-exit-code 1 -P "source/$1.py" -- "${@:2}"
}
prior(){
  : "${PREVIOUS:?set PREVIOUS to the Sprig archive}"
  target="$PREVIOUS/Wisteria-Sprig.blend"
  echo "1fc7e786c227a331513cebf288b21084a0d68cf1d11430199b587a8e61d025c7  $target" |sha256sum -c -
  (cd "$PREVIOUS"; sha256sum --quiet -c SHA256SUMS)
}
batch(){
 local folder=${FRAMES:?set FRAMES to a new frames directory}
 mapfile -t shots < source/close.txt
 run close "$folder" "${shots[@]:$1:$2}"
}
# Keep closely related short views together when using a shared workstation.
# The native renders are still separate Blender sessions.
if [[ "${1:-}" == profile && "${GRAIN_RESUME:-0}" = 1 ]]; then
  if [[ -s Grain-Profile.png && -s Grain-Autumn-Profile.png && -s Grain-Winter-Profile.png ]];then exit 0;fi
fi
if [[ -n "${NATIVE_LOCK:-}" ]]; then
  case "${1:-}" in
    fall|stem|profile)
      exec flock -x "$NATIVE_LOCK" env -u NATIVE_LOCK bash source/proofs.sh "$1" ;;
  esac
fi
case "${1:-}" in
 inspect)
   (prior)
   cp "$PREVIOUS/sprig-identity.json" "$PREVIOUS/sprig-seats.json" .
   if [[ -n "${NATIVE_LOCK:-}" ]]; then
     flock -x "$NATIVE_LOCK" env -u NATIVE_LOCK bash source/proofs.sh read-fruit
     run check
     flock -x "$NATIVE_LOCK" env -u NATIVE_LOCK bash source/proofs.sh read-wood
   else
     bash source/proofs.sh read-fruit
     run check
     bash source/proofs.sh read-wood
   fi
   python3 source/lineage.py "$PREVIOUS" ;;
 read-fruit) for part in flex fruitcheck surfacecheck; do run "$part"; done ;;
 read-wood) for part in bristles seatcheck inside; do run "$part"; done ;;
 youth)
   run still 34:4:7:73:Grain-Cutting 43:93:6:74:Grain-Slender 43:527:6:74:Grain-Older
   run still 70:119:7:74:Grain-Socket 70:151:7:74:Grain-Dormant 70:179:7:74:Grain-Waking
   run still 74:188:12:99:Grain-Down ;;
 stem)
   run still 55:570:6:69:Grain-Gold 72:620:10:94:Grain-Wood 72:672:7:72:Grain-Scales
   run still 75:691:7:76:Grain-New ;;
 spring)
   run still 64:706:8:84:Grain-Flowers 76:793:6:70:Grain-Young ;;
 framework)
   run still 20:4:6:66:Grain-Whole-Cutting 20:93:6:66:Grain-Whole-Cane 20:392:6:66:Grain-Whole-Trained 20:527:6:66:Grain-Whole-Canopy ;;
 seasons)
   run still 20:832:6:66:Grain-Whole-Summer 20:886:6:66:Grain-Whole-Autumn 20:978:6:66:Grain-Whole-Winter ;;
 next)
   run still 20:1084:6:66:Grain-Whole-Return ;;
 adult)
   COMPACT=1 run still 20:726:7:85:Grain-Adult ;;
 profile)
   : "${GROUND:?provide Anuxeve-Verge-Front.blend}"
   echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND"|sha256sum -c -
   COMPACT=1 run still 21:726:8:100:Grain-Profile
   run still 21:886:5:100:Grain-Autumn-Profile 21:978:5:100:Grain-Winter-Profile ;;
 fruit)
   run still 76:838:9:88:Grain-Velour 80:911:11:87:Grain-Dry 76:942:10:90:Grain-Before 77:947:11:93:Grain-Seam 76:951:10:90:Grain-Curl ;;
 fall)
   run still 78:954:7:76:Grain-Flight 79:978:9:85:Grain-Rest 72:978:7:74:Grain-Next-Winter
   run still 75:1050:7:76:Grain-Return ;;
 compare) prior; run comparison 76:838:9:88:Sprig-Velour 76:942:10:90:Sprig-Before 76:951:10:90:Sprig-Curl ;;
 reference)
   (prior)
   for tag in Slender Older Down Gold Old-Cane Flowers; do cp "$PREVIOUS/Sprig-$tag.png" .;done ;;
 batch)
   case "$2 $3" in
     "0 7") batch 0 4; batch 4 3 ;;
     *) batch "$2" "$3" ;;
   esac ;;
 all) for part in inspect youth stem spring adult profile framework seasons next fruit fall compare reference; do bash source/proofs.sh "$part"; done ;;
 *) echo "Choose inspect, youth, stem, spring, adult, profile, framework, seasons, next, fruit, fall, compare, reference, batch or all." >&2; exit 1 ;;
esac
