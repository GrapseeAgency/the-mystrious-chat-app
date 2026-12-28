#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC28_SILK_F22_APEX_FIVE_JUVENILE_V1_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_silk_f22_apex_five_juvenile_exec_v1.py";P="$D/native_dec28_silk_f22_apex_five_juvenile_author_stock_v1.py";O="$D/dec28-silk-f22-apex-five-juvenile-native-v1";I="$D/dec28-silk-f22-apex-five-juvenile-native-source-v2";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 365422bb2c8f23d268ec4fcca3342efb8984d82622f84d5964b6921c582cabb3 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == e9eeecc56bc6b4efc2f45cf35815ed4353cabe85ee0ad8eec6f3e6160096070a ]]
[[ "$(sha256sum "$I/silk-f22-apex-five-juvenile-native-source-receipt.json"|cut -d' ' -f1)" == 1ef3219d3e72602682e858f6be53f498bf12cd61d27e3a36f0c9f479ad356fdc ]]
[[ "$(sha256sum "$I/silk-f22-apex-five-juvenile-native-source.npz"|cut -d' ' -f1)" == e03460dfc73cb02cad58c1626b194eb8070cc14e8c40f2b0612c809fec88934e ]]
[[ ! -e "$state" ]]
master="$O/Persian-Silk-f22-Apex-Five-Juvenile-v1.blend";ar="$O/fresh-native-author-receipt.json";sr="$O/fresh-native-stock-receipt.json"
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
