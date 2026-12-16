#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 OIDN_NUM_THREADS=4
native(){
 local lock=()
 if [[ -n "${NATIVE_LOCK:-}" ]];then lock=(flock -x "$NATIVE_LOCK");fi
 "${lock[@]}" blender -b -t "${THREADS:-4}" --factory-startup --disable-autoexec "$TARGET" --python-exit-code 1 -P "$SRC/$1.py" -- "${@:2}"
}
case "$1" in
 anatomy) native readback ;;
 calendar) native seal-calendar ;;
 gauge) native gauge ;;
 inspect) FUSA_AUDIT_PART="$2:$3" REPORT="whole-profile-$2-$3.json" native audit ;;
 early) native still 34:4:6:68:Fusa-Cutting 43:93:6:70:Fusa-Young-Cane 72:620:7:74:Fusa-Old-Wood ;;
 small) native still 84:668:6:78:Fusa-Early-Flower ;;
 open) native still 84:696:7:78:Fusa-Open-Pedicel ;;
 return) native still 83:1068:8:85:Fusa-Return-Seat ;;
 autumn) native still 81:902:7:80:Fusa-Turning-Leaf 77:947:7:68:Fusa-Opening-Valve ;;
 profile)
  : "${GROUND:?published native grass scene}"
  echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND"|sha256sum -c -
  COMPACT=1 native still 21:726:7:84:Fusa-Profile
  native still 21:886:6:84:Fusa-Autumn-Profile 21:978:6:84:Fusa-Winter-Profile ;;
 trial) GRAIN_QUICK=1 native still 84:668:4:50:Fusa-Bend-Trial ;;
 batch)
    mapfile -t dates<"$SRC/close.txt"
    native close "${FRAMES:?}" "${dates[@]:$2:$3}" ;;
 *) exit 2;;
esac
