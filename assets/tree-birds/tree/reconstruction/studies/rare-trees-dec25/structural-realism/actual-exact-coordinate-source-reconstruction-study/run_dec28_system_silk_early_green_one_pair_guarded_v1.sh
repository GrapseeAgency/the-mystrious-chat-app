#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC28_SILK_EARLY_GREEN_ONE_PAIR_V1_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_silk_early_green_one_pair_exec_v1.py";P="$D/native_dec28_silk_early_green_one_pair_author_stock_v1.py";O="$D/dec28-silk-early-green-one-pair-native-v1";I="$D/dec28-silk-early-green-one-pair-source-input-v1";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 5bd55b85a6335ee5a5c21004810d919f08c1821d30bd8e19c86ba5daec7f13fb ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 0da33a6ecfa4cc041487a50e3e9deff55788bfae4767cca121a9c62265e9d934 ]]
[[ "$(sha256sum "$I/early-specimen-green-one-pair-source-receipt.json"|cut -d' ' -f1)" == 2c447e68adb3578e376321e159211ba9798160d8a235972202f8261ce413672d ]]
[[ "$(sha256sum "$I/early-specimen-green-one-pair-source-input.npz"|cut -d' ' -f1)" == 94d32be475493a7f8841ba9da00185bd8b504ce5ba7a1992f7dbcea505585d8a ]]
[[ ! -e "$state" ]]
master="$O/Persian-Silk-Early-Green-One-Pair-v1.blend";ar="$O/early-source-specimen-author-receipt.json";sr="$O/early-source-specimen-stock-receipt.json"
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
