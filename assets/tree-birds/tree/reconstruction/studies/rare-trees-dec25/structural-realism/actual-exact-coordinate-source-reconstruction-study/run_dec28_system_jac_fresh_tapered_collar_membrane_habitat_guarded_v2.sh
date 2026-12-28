#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC28_JAC_FRESH_TAPERED_COLLAR_MEMBRANE_HABITAT_V2_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_jac_fresh_tapered_collar_membrane_habitat_exec_v2.py";P="$D/native_dec28_jac_fresh_tapered_collar_membrane_habitat_author_stock_v2.py";O="$D/dec28-jac-fresh-tapered-collar-membrane-habitat-native-v2";I="$D/dec28-jac-fresh-tapered-collar-membrane-native-source-input-v1";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == f8b1d921f1f7cfaf54ba80780374d126a1b382b8de6dad07cc8ccb09f0590f39 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 63f5607006d491770f1a505838578fc31ede87fbc78cd1975973b550ae71d6f7 ]]
[[ "$(sha256sum "$I/fresh-jac-tapered-collar-membrane-native-source-input-receipt.json"|cut -d' ' -f1)" == 975181ece8190aacbdc2f067faa3afdd8778e312f6b9ab55465f49d689fa28b9 ]]
[[ "$(sha256sum "$I/fresh-jac-tapered-collar-membrane-native-source-input.npz"|cut -d' ' -f1)" == df8b4cb9511d5fd0ac5c7601dc119234b0ad26c59e75ae0c5061050d30aebe8b ]]
[[ ! -e "$state" ]]
master="$O/Jacaranda-Fresh-Tapered-Collar-Membrane-Habitat-v2.blend";ar="$O/fresh-native-author-receipt.json";sr="$O/fresh-native-stock-receipt.json"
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
