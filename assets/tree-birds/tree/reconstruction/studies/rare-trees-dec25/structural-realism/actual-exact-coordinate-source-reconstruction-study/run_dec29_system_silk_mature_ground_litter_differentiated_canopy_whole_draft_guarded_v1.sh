#!/usr/bin/env bash
# Root coordinated one-frame preview only, no native save.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^[a-f0-9]{64}$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" == ROOT_COORDINATED_DEC29_SILK_MATURE_GROUND_LITTER_DIFFERENTIATED_CANOPY_WHOLE_UNDENOISED_DRAFT_V1_ONLY ]]
ms="$1";as="$2";ss="$3";permit="$4";D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec29_system_silk_mature_ground_litter_differentiated_canopy_whole_draft_exec_v1.py";P="$D/render_dec29_system_silk_mature_ground_litter_differentiated_canopy_whole_undenoised_draft_v1.py";M="$D/dec29-silk-mature-ground-litter-differentiated-canopy-native-v1";O="$D/dec29-silk-mature-ground-litter-differentiated-canopy-whole-undenoised-draft-v1";state="$O-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == a4bfcbd632c0b73c5420669e7eac889c8243cd8cc5129ba9f1556e51befc7ac4 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == fa60906c34ec18b3f1c376590446ca6601c0f5c0380f788e2c3b0a5b9db7e169 ]]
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
