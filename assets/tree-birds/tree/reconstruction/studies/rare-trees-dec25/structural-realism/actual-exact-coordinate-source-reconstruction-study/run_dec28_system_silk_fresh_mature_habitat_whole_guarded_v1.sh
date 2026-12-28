#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC28_SILK_FRESH_MATURE_HABITAT_WHOLE_V1_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_silk_fresh_mature_habitat_whole_exec_v1.py";P="$D/native_dec28_silk_fresh_mature_habitat_whole_author_stock_v1.py";O="$D/dec28-silk-fresh-mature-habitat-whole-native-v1";I="$D/dec28-silk-fresh-mature-graded-habitat-v4";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 4a4fb427c0d6fa10ba3371ee3ca6e26f76edb55693af9ac490f7315c0289f365 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 80fd2762cafc0d9dbb71ed9d94e117e57796761717357937b6481de63182f1f6 ]]
[[ "$(sha256sum "$I/fresh-silk-mature-graded-habitat-receipt.json"|cut -d' ' -f1)" == 976614db647d2b040871c18be106b06876fc06736985edcbe0eccf28fac29f82 ]]
[[ "$(sha256sum "$I/fresh-silk-mature-graded-habitat.npz"|cut -d' ' -f1)" == c8b7609a42df5374c657c1c4232f976966d6233e5b0f5a9f01e9e6979ca02c3a ]]
[[ ! -e "$state" ]]
master="$O/Persian-Silk-Fresh-Mature-Habitat-Whole-v1.blend";ar="$O/fresh-native-author-receipt.json";sr="$O/fresh-native-stock-receipt.json"
if [[ "$mode" == author ]];then
 [[ ! -e "$O" && "$ms" == "$(printf '%064d' 0)" && "$rs" == "$ms" ]]
else
 [[ -d "$O" && ! -L "$O" && ! -e "$sr" && "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$rs" && "$(cat "$O-author-state/exit-code.txt")" == 0 ]]
fi
base="$D/dec28-silk-fresh-mature-leafy-whole-diagnostic-native-v1"
[[ "$(sha256sum "$base/Persian-Silk-Fresh-Mature-Leafy-Whole-Diagnostic-v1.blend"|cut -d' ' -f1)" == 7897b1c0008fb378da84233b3815766255df66486fd7f4f40b89e1ee374895a4 && "$(sha256sum "$base/fresh-native-author-receipt.json"|cut -d' ' -f1)" == c568f62de16d8b1ba7e121346f0a897b4c7a1bb9dbd81a9d9f8182592ac0284c && "$(sha256sum "$base/fresh-native-stock-receipt.json"|cut -d' ' -f1)" == ec1aa24c823151dc85154fb62e0a75c23ad401d2a3e876f841b79e5ffa294add && "$(cat "$base-author-state/exit-code.txt")" == 0 && "$(cat "$base-stock-state/exit-code.txt")" == 0 ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
avail=$(awk '$1=="MemAvailable:"{print $2}' /proc/meminfo)
[[ "$avail" =~ ^[0-9]+$ && "$avail" -ge 6815744 ]] || { echo "HELD: shared host memory below 6.5GiB after lock";exit 6; }
if [[ "$mode" == author ]];then mkdir -m700 "$O";fi
mkdir -m700 "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 175s python3 -B "$G" "$mode" "$ms" "$rs" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt"
sha256sum "$state/native.log"
[[ "$rc" == 0 ]]
if [[ "$mode" == author ]];then
 [[ -f "$master" && -f "$ar" && ! -e "$sr" && "$(find "$O" -type f|wc -l)" == 2 ]]
else
 [[ -f "$sr" && "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$rs" && "$(find "$O" -type f|wc -l)" == 3 ]]
fi
sha256sum "$O"/*
