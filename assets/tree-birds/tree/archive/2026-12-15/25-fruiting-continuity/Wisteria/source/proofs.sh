#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=5 OIDN_NUM_THREADS=5
native(){
 local guard=()
 if [[ -n "${NATIVE_LOCK:-}" ]];then guard=(flock -x "$NATIVE_LOCK");fi
 "${guard[@]}" blender -b -t "${THREADS:-5}" --factory-startup --disable-autoexec "$TARGET" --python-exit-code 1 -P "$SRC/$1.py" -- "${@:2}"
}
case "$1" in
 calendar) native seal-calendar ;;
 early) native still 34:4:6:68:Nodo-Cutting 43:93:6:70:Nodo-Slender 72:620:7:74:Nodo-Hardening ;;
 soft) native still 64:706:6:72:Nodo-Flowers 81:902:7:80:Nodo-Margin ;;
 seed) native still 77:947:7:68:Nodo-On-Valve 78:956:7:68:Nodo-Flight 79:978:7:68:Nodo-Rest ;;
 seat) native still 82:966:7:79:Nodo-Intact 83:971:8:85:Nodo-Scar 83:991:8:85:Nodo-Winter-Seat 83:1068:8:85:Nodo-New-Spring ;;
 profile)
  : "${GROUND:?published grass scene}"
  echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND"|sha256sum -c -
  COMPACT=1 native still 21:726:7:88:Nodo-Profile
  native still 21:886:6:88:Nodo-Autumn-Profile 21:978:6:88:Nodo-Winter-Profile ;;
 compare)
  (cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)
  REFERENCE="$TARGET" TARGET="$PREVIOUS/Wisteria-Hibiki.blend" native controls 77:947:7:68:Hibiki-On-Valve-Control 83:991:8:85:Hibiki-Winter-Seat-Control 83:1068:8:85:Hibiki-New-Spring-Control ;;
 batch)
  mapfile -t dates<"$SRC/close.txt"
  native close "${FRAMES:?}" "${dates[@]:$2:$3}" ;;
 *) exit 2;;
esac
