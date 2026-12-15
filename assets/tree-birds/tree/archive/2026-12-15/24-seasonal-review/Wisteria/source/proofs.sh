#!/usr/bin/env bash
set -eu
export OPENBLAS_NUM_THREADS=1 OIDN_NUM_THREADS=5 OMP_NUM_THREADS=5
native(){
 local lane=()
 if [[ -n "${NATIVE_LOCK:-}" ]];then lane=(flock -x "$NATIVE_LOCK");fi
 "${lane[@]}" blender -b -t "${THREADS:-5}" --factory-startup --disable-autoexec "$TARGET" --python-exit-code 1 -P "$SRC/$1.py" -- "${@:2}"
}
case "$1" in
 read) native inspect ;;
 profile)
   : "${GROUND:?set the published grass master path}"
   echo "741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476  $GROUND" |sha256sum -c -
   COMPACT=1 native still 21:726:7:88:Hibiki-Profile
   native still 21:886:6:88:Hibiki-Autumn-Profile 21:978:6:88:Hibiki-Winter-Profile ;;
 early)
   native still 34:4:6:68:Hibiki-Cutting 43:93:6:70:Hibiki-Slender 72:620:7:74:Hibiki-Hardening ;;
 late)
   native still 81:820:7:80:Hibiki-Blade 81:902:7:80:Hibiki-Margin 76:951:7:68:Hibiki-Cast ;;
 petals) native still 64:706:6:72:Hibiki-Flowers 75:1050:7:82:Hibiki-Again ;;
 replay)
   : "${REVIEW_FRAMES:?set a new folder for the native review frames}"
   readarray -t slices <"$SRC/seasons.txt"; i=$2
   read -ra dates <<< "${slices[i]}"
   if [[ -n "${3:-}" ]]; then
      if [[ "${GRAIN_RESUME:-0}" == 1 && ( "$i" == 2 || "$i" == 3 ) && $3 == 0 ]]; then
        : # Short adult proof batches can share one native session.
      else
        dates=("${dates[@]:$3:$4}")
      fi
   fi
   absent=()
   for k in "${dates[@]}";do
      printf -v name "calendar-%04d.png" "$k"
      if [[ ! -s "$REVIEW_FRAMES/$name" ]];then absent+=("$k");fi
   done
   if [[ "${#absent[@]}" == 0 ]];then exit 0;fi
   dates=("${absent[@]}")
   flags=()
   for k in "${dates[@]}";do flags+=("calendar:$k");done
   native review "$REVIEW_FRAMES" 384x683 4 "${flags[@]}" ;;
 bridges)
   native review . 384x683 4 calendar:1090 calendar:1091 calendar:1451 calendar:1452 calendar:1248 source:886 ;;
 reference)
   : "${PREVIOUS:?set the verified Clasp release folder}"
   (cd "$PREVIOUS" && sha256sum --quiet -c SHA256SUMS)
   for p in Hardening Flowers Blade Margin Cast; do cp "$PREVIOUS/Clasp-$p.png" .;done ;;
 *) echo unknown phase >&2; exit 1 ;;
esac
