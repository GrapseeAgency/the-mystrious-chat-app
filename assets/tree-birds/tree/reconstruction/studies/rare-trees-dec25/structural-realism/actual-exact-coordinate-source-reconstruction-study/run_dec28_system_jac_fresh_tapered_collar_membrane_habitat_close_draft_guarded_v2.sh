#!/usr/bin/env bash
# Root coordinated one-frame preview only, no native save.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^[a-f0-9]{64}$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" == ROOT_COORDINATED_DEC28_JAC_FRESH_TAPERED_COLLAR_MEMBRANE_HABITAT_CLOSE_UNDENOISED_DRAFT_V2_ONLY ]]
ms="$1";as="$2";ss="$3";permit="$4";D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_jac_fresh_tapered_collar_membrane_habitat_close_draft_exec_v2.py";P="$D/render_dec28_system_jac_fresh_tapered_collar_membrane_habitat_close_undenoised_draft_v2.py";M="$D/dec28-jac-fresh-tapered-collar-membrane-habitat-native-v2";O="$D/dec28-jac-fresh-tapered-collar-membrane-habitat-close-undenoised-draft-v2";state="$O-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 7a2c3634736eb42c052fb496ce4a4a3f743f4cc007330accefea49ec104a6355 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 2a86934cc47f06aef18081c767cf312d1d9e4447a0a774e5beee2e1c520feb59 ]]
master="$M/Jacaranda-Fresh-Tapered-Collar-Membrane-Habitat-v2.blend";ar="$M/fresh-native-author-receipt.json";sr="$M/fresh-native-stock-receipt.json"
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
[[ "$rc" == 0 && -f "$O/Jacaranda-Fresh-Tapered-Collar-Membrane-Habitat-Close-Undenoised-Draft.png" && -f "$O/fresh-jac-tapered-collar-membrane-habitat-close-draft-receipt.json" && "$(find "$O" -type f|wc -l)" == 2 ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$as" && "$(sha256sum "$sr"|cut -d' ' -f1)" == "$ss" ]]
sha256sum "$O"/*
