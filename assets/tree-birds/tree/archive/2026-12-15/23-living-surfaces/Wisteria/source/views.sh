#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OIDN_NUM_THREADS=6 OMP_NUM_THREADS=6
native(){
  if [[ "$1" == still && "${GRAIN_RESUME:-0}" == 1 ]];then
    local have=1
    for tag in "${@:2}";do [[ -s "${tag##*:}.png" ]] || have=0;done
    if [[ "$have" == 1 ]];then return;fi
  fi
  local guard=()
  if [[ -n "${NATIVE_LOCK:-}" ]];then guard=(flock -x "$NATIVE_LOCK");fi
  "${guard[@]}" blender -b -t 6 --factory-startup --disable-autoexec "$TARGET" --python-exit-code 1 -P "$SRC/$1.py" -- "${@:2}"
}
case "$1" in
 first) native still 34:4:6:68:Clasp-Cutting 43:93:6:70:Clasp-Slender 72:620:7:74:Clasp-Hardening ;;
 spring)
  if [[ "${GRAIN_RESUME:-0}" == 1 && -n "${NATIVE_LOCK:-}" ]]; then
    exec flock -x "$NATIVE_LOCK" env -u NATIVE_LOCK bash "$0" spring-with-pod
  fi
  native still 64:706:6:72:Clasp-Flowers 75:1050:7:82:Clasp-Again ;;
 pod) native still 77:946:7:68:Clasp-First-Seam 77:947:7:68:Clasp-On-Valve 76:951:7:68:Clasp-Cast 78:956:7:68:Clasp-Flight 79:978:7:68:Clasp-Rest ;;
 portrait)
  : "${GROUND:?published grass master}"
  COMPACT=1 native still 21:726:7:88:Clasp-Profile
  native still 21:886:6:88:Clasp-Autumn-Profile 21:978:6:88:Clasp-Winter-Profile ;;
 dates)
  if [[ "${GRAIN_RESUME:-0}" == 1 && -n "${NATIVE_LOCK:-}" ]]; then
    exec flock -x "$NATIVE_LOCK" env -u NATIVE_LOCK bash "$0" dates-with-lamina
  fi
  native still 20:4:5:65:Clasp-Whole-Cutting 20:93:5:65:Clasp-Whole-Cane 20:392:5:65:Clasp-Whole-Trained 20:832:5:65:Clasp-Whole-Summer 20:886:5:65:Clasp-Whole-Autumn 20:978:5:65:Clasp-Whole-Winter ;;
 branch) native still "81:820:7:80:Clasp-Blade" "81:902:7:80:Clasp-Margin" ;;
 dates-with-lamina)
  bash "$0" dates
  bash "$0" branch ;;
 spring-with-pod)
  bash "$0" spring
  bash "$0" pod ;;
 control)
  : "${PREVIOUS:?complete Grain archive}"
  (cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)
  REFERENCE="$TARGET" TARGET="$PREVIOUS/Wisteria-Grain.blend" native control 77:947:7:68:Grain-On-Valve-Control 81:902:7:80:Grain-Margin-Control ;;
 short) native close "$FRAMES" "${@:2}" ;;
 *) printf 'Unknown phase\n' >&2; exit 2 ;;
esac
