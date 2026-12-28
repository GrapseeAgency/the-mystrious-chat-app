#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC28_SILK_JOINT_STATIC_F22_V1_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_silk_joint_static_f22_exec_v1.py";P="$D/native_dec28_silk_joint_static_f22_author_stock_v1.py";O="$D/dec28-silk-joint-static-f22-native-v1";I="$D/dec28-silk-joint-static-f22-native-input-v1";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 023ca040f45e6e4b78e981b96e29d3e97bf5e9616abce7ce49e72e0f366b5216 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == e18c0085ae4f1b699167d3aa4a3d61e2754d8c0f88ab0be13751d5d19b885a88 ]]
[[ "$(sha256sum "$I/joint-static-f22-native-source-receipt.json"|cut -d' ' -f1)" == c8d67829a797c86174ce01bd9222e8e9678776fcb7e8d024d6a0b8dcb68e23b0 ]]
[[ "$(sha256sum "$I/joint-static-f22-native-source-input.npz"|cut -d' ' -f1)" == 5d41fffca08acdc118761f4ae747320341ce267917cb9bef465219e48452242f ]]
[[ ! -e "$state" ]]
master="$O/Persian-Silk-Joint-Static-f22-v1.blend";ar="$O/early-source-specimen-author-receipt.json";sr="$O/early-source-specimen-stock-receipt.json"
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
