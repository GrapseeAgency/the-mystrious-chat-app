#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 OIDN_NUM_THREADS=4 MALLOC_ARENA_MAX=2
native(){
 local lock=()
 if [[ -n "${NATIVE_LOCK:-}" ]];then lock=(flock -x "$NATIVE_LOCK");fi
 "${lock[@]}" blender -b -t "${THREADS:-4}" --factory-startup --disable-autoexec "$TARGET" --python-exit-code 1 -P "$SRC/$1.py" -- "${@:2}"
}
case "$1" in
 anatomy) native readback ;;
 calendar) native calendar ;;
 gauge) native gauge ;;
 inspect) FUSA_AUDIT_PART="$2:$3" REPORT="whole-profile-$2-$3.json" native audit ;;
 early) native still 34:4:6:68:Uke-Cutting 43:93:6:70:Uke-Young-Cane 72:620:7:74:Uke-Old-Wood ;;
 small) native still 84:668:6:78:Uke-Early-Cup ;;
 open) UKE_PADDED_STILL=1 native still 84:696:7:78:Uke-Open-Cup ;;
 return) UKE_PADDED_STILL=1 native still 83:1068:8:85:Uke-Return-Cup ;;
 autumn) native still 81:902:7:80:Uke-Turning-Leaf 77:947:7:68:Uke-Opening-Valve ;;
 close-before) TARGET="${PREVIOUS:?Fusa release directory}/Wisteria-Fusa.blend" native lens-proof 85:668:8:82:Fusa-One-Seated-Flower-Control ;;
 close-after) native lens-proof 85:668:8:82:Uke-One-Seated-Flower ;;
 profile)
  : "${GROUND:?published native grass scene}"
  echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND"|sha256sum -c -
  COMPACT=1 UKE_PROFILE_LOD=1 native still 21:726:7:84:Uke-Spring-Profile
  native still 21:886:6:84:Uke-Autumn-Profile 21:978:6:84:Uke-Winter-Profile ;;
 batch)
    mapfile -t dates<"$SRC/close.txt"
    native close "${FRAMES:?}" "${dates[@]:$2:$3}" ;;
 *) exit 2;;
esac
