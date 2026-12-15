#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 OIDN_NUM_THREADS=4
native(){
  local guard=()
  if [[ -n "${NATIVE_LOCK:-}" ]];then guard=(flock -x "$NATIVE_LOCK");fi
  "${guard[@]}" blender -b -t "${THREADS:-4}" --factory-startup --disable-autoexec "$TARGET" --python-exit-code 1 -P "$SRC/$1.py" -- "${@:2}"
}
case "$1" in
  tissues) native read-tissues ;;
  calendar) native seal-calendar ;;
  macro) native still 82:966:7:75:Fushi-Pod-Seat 83:991:8:85:Fushi-Cork-Heel 83:1068:8:85:Fushi-Return-Seat ;;
  early) native still 34:4:6:68:Fushi-First-Cutting 43:93:6:70:Fushi-First-Cane 72:620:7:74:Fushi-Living-Wood ;;
  season) native still 64:706:6:72:Fushi-Flowering 81:902:7:80:Fushi-Leaf-Turning 77:947:7:68:Fushi-On-Valve ;;
  compare)
    (cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)
    TARGET="$PREVIOUS/Wisteria-Nodo.blend" native control 82:966:7:75:Nodo-Pod-Seat-Control 83:991:8:85:Nodo-Cork-Heel-Control 83:1068:8:85:Nodo-Return-Seat-Control ;;
  profile)
    : "${GROUND:?published grass scene}"
    echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND"|sha256sum -c -
    COMPACT=1 native still 21:726:7:84:Fushi-Profile
    native still 21:886:6:84:Fushi-Autumn-Profile 21:978:6:84:Fushi-Winter-Profile ;;
  trial) GRAIN_QUICK=1 native still 83:991:4:50:Fushi-Heel-Trial 83:1068:4:50:Fushi-Return-Trial ;;
  batch)
    mapfile -t dates<"$SRC/close.txt"
    native close "${FRAMES:?}" "${dates[@]:$2:$3}" ;;
  *) exit 2;;
esac
