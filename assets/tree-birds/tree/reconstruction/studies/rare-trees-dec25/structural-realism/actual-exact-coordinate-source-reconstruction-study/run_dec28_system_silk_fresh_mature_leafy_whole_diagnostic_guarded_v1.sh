#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC28_SILK_FRESH_MATURE_LEAFY_WHOLE_DIAGNOSTIC_V1_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_silk_fresh_mature_leafy_whole_diagnostic_exec_v1.py";P="$D/native_dec28_silk_fresh_mature_leafy_whole_diagnostic_author_stock_v1.py";O="$D/dec28-silk-fresh-mature-leafy-whole-diagnostic-native-v1";I="$D/dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 84b2a6ce6af1664cac7cb6487c68a98b5675d6469b1e68c9ce5595549c906f47 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 00b419be6b98eb0df12a4290c18452aaa6f8638444db9d12b790837a8dcdc25d ]]
[[ "$(sha256sum "$I/fresh-silk-complete-adult-seasonal-source-assembly-receipt.json"|cut -d' ' -f1)" == 22c016ec120306390117e76bb739c3ce5348d08abe303ca8d5d92561cb238992 ]]
[[ "$(sha256sum "$I/fresh-silk-complete-adult-seasonal-source-assembly.npz"|cut -d' ' -f1)" == 2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32 ]]
[[ ! -e "$state" ]]
master="$O/Persian-Silk-Fresh-Mature-Leafy-Whole-Diagnostic-v1.blend";ar="$O/fresh-native-author-receipt.json";sr="$O/fresh-native-stock-receipt.json"
if [[ "$mode" == author ]];then
 [[ ! -e "$O" && "$ms" == "$(printf '%064d' 0)" && "$rs" == "$ms" ]]
else
 [[ -d "$O" && ! -L "$O" && ! -e "$sr" && "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$rs" && "$(cat "$O-author-state/exit-code.txt")" == 0 ]]
fi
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
