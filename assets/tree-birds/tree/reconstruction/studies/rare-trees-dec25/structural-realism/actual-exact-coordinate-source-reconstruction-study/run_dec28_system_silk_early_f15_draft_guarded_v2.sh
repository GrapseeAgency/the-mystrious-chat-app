#!/usr/bin/env bash
# Root coordinated one-frame preview only, no native save.
set -euo pipefail
umask 077
[[ $# == 1 && "$1" == ROOT_COORDINATED_DEC28_SILK_EARLY_SPECIMEN_F15_UNDENOISED_DRAFT_V2_ONLY ]]
permit="$1";D="$(cd "$(dirname "$0")" && pwd -P)";G="$D/no_network_dec28_system_silk_early_f15_draft_exec_v2.py";P="$D/render_dec28_system_silk_early_specimen_f15_undenoised_draft_v2.py";M="$D/dec28-silk-early-specimen-native-v2";O="$D/dec28-silk-early-specimen-f15-undenoised-draft-v2";state="$O-state"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == d16216f27a5eb087dad608bff84582e8f90676da97a6fda5b6073421da1d8bd6 ]]
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 311c1574ef37d0f9d339e459083454539edffb8191fd2fe8e0bc90553408f149 ]]
master="$M/Persian-Silk-Early-Source-Specimen-v2.blend";ar="$M/early-source-specimen-author-receipt.json";sr="$M/early-source-specimen-stock-receipt.json"
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == 8cff7efb53c78408172491a8c7bc93e42962f9b417344a3b167095b78069cf90 && "$(sha256sum "$ar"|cut -d' ' -f1)" == 7f9760ae3450b1ceaf8da916070b5af1b2c661a338517c509c429b976ffc75c8 && "$(sha256sum "$sr"|cut -d' ' -f1)" == 4e308c7020a38346006be1d657ec5234ca0cff39eaee816c141dffe07879af6a ]]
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
[[ "$rc" == 0 && -f "$O/Persian-Silk-Early-f15-Undenoised-Draft.png" && -f "$O/early-f15-undenoised-draft-receipt.json" && "$(find "$O" -type f|wc -l)" == 2 ]]
[[ "$(sha256sum "$master"|cut -d' ' -f1)" == 8cff7efb53c78408172491a8c7bc93e42962f9b417344a3b167095b78069cf90 && "$(sha256sum "$ar"|cut -d' ' -f1)" == 7f9760ae3450b1ceaf8da916070b5af1b2c661a338517c509c429b976ffc75c8 && "$(sha256sum "$sr"|cut -d' ' -f1)" == 4e308c7020a38346006be1d657ec5234ca0cff39eaee816c141dffe07879af6a ]]
sha256sum "$O"/*
