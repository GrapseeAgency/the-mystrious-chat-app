#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC28_JAC_F15_FRESH_ROOTED_JUVENILE_APEX_V1_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_jac_f15_fresh_rooted_juvenile_apex_exec_v1.py";P="$D/native_dec28_jac_f15_fresh_rooted_juvenile_apex_author_stock_v1.py";O="$D/dec28-jac-f15-fresh-rooted-juvenile-apex-native-v1";I="$D/dec28-jac-f15-fresh-native-source-input-v2";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 83c70200fa40f9533663a6bb4a96eaa47ff0ac5e20986629369484f9a537c7e4 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 6e0fdcd0d4a4ecc07a1ae18250d087e83da5f4d3a4fa259c0754c64f587476b4 ]]
[[ "$(sha256sum "$I/fresh-jac-f15-native-source-input-receipt.json"|cut -d' ' -f1)" == e80a9d458927bd1ed503276e27e82c277dcaf9f136ea0fe03299590e20d8b811 ]]
[[ "$(sha256sum "$I/fresh-jac-f15-native-source-input.npz"|cut -d' ' -f1)" == 205e09dc2d55dec930970a100f29c70323db77bcc99d90f796d282d617f5b8da ]]
[[ ! -e "$state" ]]
master="$O/Jacaranda-Fresh-Rooted-Juvenile-Apex-f15-v1.blend";ar="$O/fresh-native-author-receipt.json";sr="$O/fresh-native-stock-receipt.json"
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
