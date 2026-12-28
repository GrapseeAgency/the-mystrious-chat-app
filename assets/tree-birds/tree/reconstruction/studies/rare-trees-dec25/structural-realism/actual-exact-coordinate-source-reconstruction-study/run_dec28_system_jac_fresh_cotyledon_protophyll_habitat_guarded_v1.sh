#!/usr/bin/env bash
# Root coordinated only. Distinct installed system runtime, no render.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(author|stock)$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ ]]
mode="$1";ms="$2";rs="$3";permit="$4";[[ "$permit" == "ROOT_COORDINATED_DEC28_JAC_FRESH_COTYLEDON_PROTOPHYLL_HABITAT_V1_${mode^^}_ONLY" ]]
D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_jac_fresh_cotyledon_protophyll_habitat_exec_v1.py";P="$D/native_dec28_jac_fresh_cotyledon_protophyll_habitat_author_stock_v1.py";O="$D/dec28-jac-fresh-cotyledon-protophyll-habitat-native-v1";I="$D/dec28-jac-fresh-cotyledon-native-source-input-v1";state="$O-$mode-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == c5b44c3e6ba301753fbcf4114767997e4f71cc61981b183df26bbe6871281cbb ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == b068a2bfddf9bc74c07653d834fa8fa1ec676d82e356bcb3310ed83f8c7b4c7d ]]
[[ "$(sha256sum "$I/fresh-jac-cotyledon-native-source-input-receipt.json"|cut -d' ' -f1)" == 289e1a45df69b8e07e65a57d38c9a4339ba35b6b79558465f64b9c94cd08a462 ]]
[[ "$(sha256sum "$I/fresh-jac-cotyledon-native-source-input.npz"|cut -d' ' -f1)" == 30b4f3a58446601c9157ec7563a132562b15b6b1699be3b2ebd540d945b46aad ]]
[[ ! -e "$state" ]]
master="$O/Jacaranda-Fresh-Cotyledon-Protophyll-Habitat-v1.blend";ar="$O/fresh-native-author-receipt.json";sr="$O/fresh-native-stock-receipt.json"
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
