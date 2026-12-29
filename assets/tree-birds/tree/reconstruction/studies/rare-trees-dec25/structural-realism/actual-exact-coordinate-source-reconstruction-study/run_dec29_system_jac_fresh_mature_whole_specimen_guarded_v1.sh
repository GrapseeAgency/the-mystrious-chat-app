#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC29_JAC_FRESH_MATURE_WHOLE_SPECIMEN_V1_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec29_system_jac_fresh_mature_whole_specimen_exec_v1.py";P="$D/native_dec29_jac_fresh_mature_whole_specimen_author_stock_v1.py";O="$D/dec29-jac-fresh-mature-whole-specimen-native-v1";I="$D/dec29-jac-fresh-mature-whole-specimen-source-v1";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == b0d10f39966e6c4eb556845344c6a28ef88e54a0c665ae214689770885cda932 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 21c8d1e59fe1ed3c9d3e505d550c731b40059c624cf6789546bd0986c09a78c3 ]]
[[ "$(sha256sum "$I/fresh-jac-mature-whole-specimen-source-receipt.json"|cut -d' ' -f1)" == 81814bce7866db251bb1cc20b0aaea7be93045339fca4a20190a5e7b1fc2805b ]]
[[ "$(sha256sum "$I/fresh-jac-mature-whole-specimen-source.npz"|cut -d' ' -f1)" == 3da08d91419e8973bf87980a9b08714864cf90145d748c8f07fa2ceec39b33f9 ]]
[[ ! -e "$state" ]]
master="$O/Provisional-Jac-Mature-Whole-Specimen-v1.blend";ar="$O/fresh-native-author-receipt.json";sr="$O/fresh-native-stock-receipt.json"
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
