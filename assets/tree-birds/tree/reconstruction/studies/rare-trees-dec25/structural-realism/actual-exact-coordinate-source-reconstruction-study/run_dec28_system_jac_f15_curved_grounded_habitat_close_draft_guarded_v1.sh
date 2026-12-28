#!/usr/bin/env bash
# Root coordinated one-frame preview only, no native save.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^[a-f0-9]{64}$ && "$2" =~ ^[a-f0-9]{64}$ && "$3" =~ ^[a-f0-9]{64}$ && "$4" == ROOT_COORDINATED_DEC28_JAC_F15_CURVED_GROUNDED_HABITAT_CLOSE_UNDENOISED_DRAFT_V1_ONLY ]]
ms="$1";as="$2";ss="$3";permit="$4";D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_jac_f15_curved_grounded_habitat_close_draft_exec_v1.py";P="$D/render_dec28_system_jac_f15_curved_grounded_habitat_close_undenoised_draft_v1.py";M="$D/dec28-jac-f15-curved-grounded-habitat-native-v1";O="$D/dec28-jac-f15-curved-grounded-habitat-close-undenoised-draft-v1";state="$O-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 3317ae6c6e17bce460f6632ce0e0e1f90c26cabce1efaa5198969a404e86c86e ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == ecbf5cbac6af074491ca8e2bc9b56caf23b8423c640c59d31aa4a486bacb15fb ]]
master="$M/Jacaranda-Fresh-Curved-Grounded-Habitat-f15-v1.blend";ar="$M/fresh-native-author-receipt.json";sr="$M/fresh-native-stock-receipt.json"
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
[[ "$rc" == 0 && -f "$O/Jacaranda-Fresh-Curved-Grounded-Habitat-f15-Close-Undenoised-Draft.png" && -f "$O/fresh-jac-f15-curved-grounded-habitat-close-draft-receipt.json" && "$(find "$O" -type f|wc -l)" == 2 ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == "$ms" && "$(sha256sum "$ar"|cut -d' ' -f1)" == "$as" && "$(sha256sum "$sr"|cut -d' ' -f1)" == "$ss" ]]
sha256sum "$O"/*
