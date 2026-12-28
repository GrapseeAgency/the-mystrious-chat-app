#!/usr/bin/env bash
# Root only. Original source generation after exact ring/owner installation.
# Each numerical stage has separate bounded execution and exact readback.
set -euo pipefail
umask 077
[[ $# == 2 && "$1" =~ ^[0-3]$ && "$2" == ROOT_COORDINATED_DEC28_EXACT_SILK_ROOT_HOST_STAGE_ONLY ]]
stage="$1";D="$(cd "$(dirname "$0")" && pwd -P)"
G="$D/no_network_dec28_exact_silk_root_host_stage_exec_v1.py";V="$D/verify_dec28_exact_silk_root_host_stage_v1.py"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 10e595598958c98a4291e44591e1fe847dfcacc310bff676561745fd7fa87209 ]]
[[ "$(sha256sum "$V"|cut -d' ' -f1)" == 634ca147cca319a124dee37fab8afc3d8eded14c71b29d2d6dad735996d85e84 ]]
[[ "$(sha256sum "$D/prepare_dec28_silk_exact_root_host_chain_v1.py"|cut -d' ' -f1)" == d40bc5662eef7d53f1f61d9ac021a4d65c768c903b619bbf6173e86e80582ce4 ]]
out="$D/dec28-exact-silk-root-host-stage-$stage-v1";state="$out-state";[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
avail=$(awk '$1=="MemAvailable:"{print $2}' /proc/meminfo)
[[ "$avail" =~ ^[0-9]+$ && "$avail" -ge 6815744 ]] || { echo "HELD: shared host memory below 6.5GiB after lock";exit 6; }
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B "$V" gate "$stage" "$out"
mkdir -m700 "$state" "$state/home" "$state/tmp" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" XDG_CACHE_HOME="$state/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=6s 150s python3 -B "$G" "$stage" >"$state/numeric.log" 2>&1
rc=$?
set -e
echo "$rc">"$state/exit-code.txt"
sha256sum "$state/numeric.log"
[[ "$rc" == 0 ]]
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B "$V" post "$stage" "$out"
