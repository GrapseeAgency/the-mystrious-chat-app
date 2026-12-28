#!/usr/bin/env bash
# Root coordinated one-frame preview only, no native save.
set -euo pipefail
umask 077
[[ $# == 1 && "$1" == ROOT_COORDINATED_DEC28_SILK_GREEN_ONE_PAIR_F22_CLOSE_UNDENOISED_DRAFT_ONLY ]]
permit="$1";D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_silk_green_one_pair_f22_close_draft_exec_v1.py";P="$D/render_dec28_system_silk_green_one_pair_f22_close_undenoised_draft_v1.py";M="$D/dec28-silk-early-green-one-pair-native-v1";O="$D/dec28-silk-green-one-pair-f22-close-undenoised-draft-v1";state="$O-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 8d62c08be208311f1f8a95064af43460ae538812367686e4aab4f87d9ad6ef4d ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == a0a227146c084d7f42b13be2dd2605cf41c9f1a6223c457ca69efeeb951fde7a ]]
master="$M/Persian-Silk-Early-Green-One-Pair-v1.blend";ar="$M/early-source-specimen-author-receipt.json";sr="$M/early-source-specimen-stock-receipt.json"
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == c8f119040a8399f93a3ec203f52ab83f1bb018cead594060e25e87915b1aae2f && "$(sha256sum "$ar"|cut -d' ' -f1)" == 652702e895ef565eddd01fab50291374cf377ec552d6362241785a638d3f29d2 && "$(sha256sum "$sr"|cut -d' ' -f1)" == 30c0cd3d04f7910b82a8a49c76605c3a64a7c9aa697edfe9798d4c8ea18e178d ]]
[[ "$(cat "$M-author-state/exit-code.txt")" == 0 && "$(cat "$M-stock-state/exit-code.txt")" == 0 && ! -e "$O" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
avail=$(awk '$1=="MemAvailable:"{print $2}' /proc/meminfo)
[[ "$avail" =~ ^[0-9]+$ && "$avail" -ge 6815744 ]] || { echo "HELD: shared host memory below 6.5GiB after lock";exit 6; }
mkdir -m700 "$O" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 175s python3 -B "$G" "$permit" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt";sha256sum "$state/native.log"
[[ "$rc" == 0 && -f "$O/Persian-Silk-Early-f22-Close-Undenoised-Draft.png" && -f "$O/early-f22-close-undenoised-draft-receipt.json" && "$(find "$O" -type f|wc -l)" == 2 ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == c8f119040a8399f93a3ec203f52ab83f1bb018cead594060e25e87915b1aae2f && "$(sha256sum "$ar"|cut -d' ' -f1)" == 652702e895ef565eddd01fab50291374cf377ec552d6362241785a638d3f29d2 && "$(sha256sum "$sr"|cut -d' ' -f1)" == 30c0cd3d04f7910b82a8a49c76605c3a64a7c9aa697edfe9798d4c8ea18e178d ]]
sha256sum "$O"/*
