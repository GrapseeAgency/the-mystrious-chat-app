#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC28_SILK_EARLY_SPECIMEN_V2_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_silk_early_specimen_exec_v2.py";P="$D/native_dec28_silk_early_specimen_author_stock_v2.py";O="$D/dec28-silk-early-specimen-native-v2";I="$D/dec28-silk-early-specimen-source-input-v1";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 7e90f81e68db582e9f69dc380fe8c5b61f3c7779a0f051a3ffac5c2b30b1c252 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 66e59755afba1e6ac18c630f5758e1c99b612f3d77e2a6bbbc33028bbad88295 ]]
[[ "$(sha256sum "$I/early-specimen-source-composition-receipt.json"|cut -d' ' -f1)" == 15ac5c40482aeb2c34614cac9d7569d6f89cac73618141dda3946e70cc4200d0 ]]
[[ "$(sha256sum "$I/early-specimen-native-source-input.npz"|cut -d' ' -f1)" == 8ee623ef47b38602e76794d40366772aee10fb93acf4a77f8dbdfe8199ce64d4 ]]
[[ ! -e "$state" ]]
master="$O/Persian-Silk-Early-Source-Specimen-v2.blend";ar="$O/early-source-specimen-author-receipt.json";sr="$O/early-source-specimen-stock-receipt.json"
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
