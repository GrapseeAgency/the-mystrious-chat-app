#!/usr/bin/env bash
# Root coordinated one-frame preview only, no native save.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^[a-f0-9]{64}$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" == ROOT_COORDINATED_DEC28_SILK_JOINT_STATIC_F22_CLOSE_UNDENOISED_DRAFT_ONLY ]]
ms="$1";as="$2";ss="$3";permit="$4";D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_silk_joint_static_f22_close_draft_exec_v1.py";P="$D/render_dec28_system_silk_joint_static_f22_close_undenoised_draft_v1.py";M="$D/dec28-silk-joint-static-f22-native-v1";O="$D/dec28-silk-joint-static-f22-close-undenoised-draft-v1";state="$O-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 1d47b4faf9db7af862f1db63a7b82e452bb98d950b122ab71a500d0d4e479f75 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == aec1eac61fd27a06f14e9cab0a3a351c2c429f77110122fb13c10d43b926aae6 ]]
master="$M/Persian-Silk-Joint-Static-f22-v1.blend";ar="$M/early-source-specimen-author-receipt.json";sr="$M/early-source-specimen-stock-receipt.json"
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
[[ "$rc" == 0 && -f "$O/Persian-Silk-Early-f22-Close-Undenoised-Draft.png" && -f "$O/early-f22-close-undenoised-draft-receipt.json" && "$(find "$O" -type f|wc -l)" == 2 ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$as" && "$(sha256sum "$sr"|cut -d' ' -f1)" == "$ss" ]]
sha256sum "$O"/*
