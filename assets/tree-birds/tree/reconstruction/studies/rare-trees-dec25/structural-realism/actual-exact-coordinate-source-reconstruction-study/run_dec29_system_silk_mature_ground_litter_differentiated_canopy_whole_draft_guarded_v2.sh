#!/usr/bin/env bash
# Root coordinated one-frame preview only, no native save.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^[a-f0-9]{64}$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" == ROOT_COORDINATED_DEC29_SILK_MATURE_GROUND_LITTER_DIFFERENTIATED_CANOPY_WHOLE_UNDENOISED_DRAFT_V2_ONLY ]]
ms="$1";as="$2";ss="$3";permit="$4";D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec29_system_silk_mature_ground_litter_differentiated_canopy_whole_draft_exec_v2.py";P="$D/render_dec29_system_silk_mature_ground_litter_differentiated_canopy_whole_undenoised_draft_v2.py";M="$D/dec29-silk-mature-ground-litter-differentiated-canopy-native-v1";O="$D/dec29-silk-mature-ground-litter-differentiated-canopy-whole-undenoised-draft-v2";state="$O-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == c4826362e2c1ce5d0fcf94e4b6dc8cc0499f397eb588d913d0a2c0f02c3756f6 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 5652349a17b01a53b0eff33ae11649c984cc296f7548a40a22cd8fe652106d85 ]]
master="$M/Persian-Silk-Mature-Ground-Litter-Differentiated-Canopy-v1.blend";ar="$M/fresh-native-author-receipt.json";sr="$M/fresh-native-stock-receipt.json"
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$as" && "$(sha256sum "$sr"|cut -d' ' -f1)" == "$ss" ]]
[[ "$(cat "$M-author-state/exit-code.txt")" == 0 && "$(cat "$M-stock-state/exit-code.txt")" == 0 && ! -e "$O" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
avail=$(awk '$1=="MemAvailable:"{print $2}' /proc/meminfo)
[[ "$avail" =~ ^[0-9]+$ && "$avail" -ge 6815744 ]] || { echo "HELD: shared host memory below 6.5GiB after lock";exit 6; }
mkdir -m700 "$O" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 175s python3 -B "$G" "$ms" "$as" "$ss" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$O/Persian-Silk-Mature-Ground-Litter-Differentiated-Canopy-Whole-Draft.png" && -f "$O/fresh-silk-mature-ground-litter-differentiated-canopy-whole-draft-receipt.json" && "$(find "$O" -type f|wc -l)" == 2 ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$as" && "$(sha256sum "$sr"|cut -d' ' -f1)" == "$ss" ]]
sha256sum "$O"/*
