#!/usr/bin/env bash
# New current-runtime full ORIGINAL RAW coordinates, conditional on the actual
# distinct exact 18-axis compatibility receipt. Original guard never modified.
set -euo pipefail
umask 077
[[ $# == 3 && "$1" =~ ^(jac|silk)$ && "$2" == ROOT_COORDINATED_DEC28_DISTINCT_SYSTEM_MATHUTILS_FULL_AFTER_PROBE_ONLY && "$3" =~ ^[a-f0-9]{64}$ ]]
sp="$1";compat="$3";D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
P="$D/reconstruct_archived_prior_wood_key_coordinates_v1.py"
G="$D/no_network_dec28_system_mathutils_full_exec_v1.py";R="$D/dec28_cold_mathutils_full_driver_v1.py"
Q="$D/preflight_dec28_system_mathutils_full_after_probe_v1.py";M="$D/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json"
V="$D/verify_dec28_system_mathutils_full_compatibility_v1.py";L="$D/dec28_cold_mathutils_probe_driver_v1.py"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 0c55859eb9ef42620f277b202b9d33ebb7025661380abae277b0bcc98f948fd1 ]]
[[ "$(sha256sum "$R"|cut -d' ' -f1)" == 1d9aebf10ef852acc5b786b0e2c3baa13419c16012a082225a3fd700ed6ff4a4 ]]
[[ "$(sha256sum "$Q"|cut -d' ' -f1)" == cd1fbf741a4886ce1a432d1831fb00a8a2452fed06716f39ab73486f45ad7ca2 ]]
[[ "$(sha256sum "$M"|cut -d' ' -f1)" == 5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1 ]]
[[ "$(sha256sum "$V"|cut -d' ' -f1)" == 743068051e9dca80d81d3ffc227d2f3e7f5fe87d7e8b2cfb519df190b422922c ]]
[[ "$(sha256sum "$L"|cut -d' ' -f1)" == 378cdd1d013bbd45d7989dc6acf62e3c9d9eefe0587060c4488fbc648ecf5ece ]]
[[ "$(sha256sum /usr/bin/blender|cut -d' ' -f1)" == 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 ]]
out="$D/dec28-system-mathutils-coordinate-full-$sp-v1";state="$out-state"
[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
avail=$(awk '$1=="MemAvailable:"{print $2}' /proc/meminfo)
[[ "$avail" =~ ^[0-9]+$ && "$avail" -ge 6815744 ]] || { echo "HELD: shared host memory below 6.5GiB after lock";exit 6; }
# No current 18-axis receipt, no actual full job.
python3 -B "$Q" "$sp" "$compat"
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P" --preflight "$B"
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=6s 150s python3 -B "$G" "$sp" "$out" "$state" "$compat" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" > "$state/exit-code.txt"
sha256sum "$state/native.log"
[[ -f "$out/coordinate-reconstruction-receipt.json" ]] && sha256sum "$out/coordinate-reconstruction-receipt.json"
[[ -f "$state/current-runtime-observation.json" ]] && sha256sum "$state/current-runtime-observation.json"
[[ "$rc" == 0 ]]
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -B "$V" "$sp" "$compat"
