#!/usr/bin/env bash
# Root-only, distinct current installed runtime pure-source 18-axis probe.
# No native scene master, native editing, cameras/rendering, or full archives.
# The original historical portable guard remains unchanged.
set -euo pipefail
umask 077
[[ $# == 2 && "$1" =~ ^(jac|silk)$ && "$2" == ROOT_COORDINATED_DEC28_DISTINCT_SYSTEM_MATHUTILS_PROBE_ONLY ]]
sp="$1";D="$(cd "$(dirname "$0")" && pwd -P)";B="$(cd "$D/../.." && pwd -P)"
P="$D/reconstruct_archived_prior_wood_key_coordinates_v1.py"
G="$D/no_network_dec28_system_mathutils_probe_exec_v1.py"
R="$D/dec28_cold_mathutils_probe_driver_v1.py"
M="$D/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json"
V="$D/verify_dec28_system_mathutils_probe_compatibility_v1.py"
[[ "$(sha256sum "$P"|cut -d' ' -f1)" == 0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635 ]]
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == 47f8114d9314f1d91ff8df983b89d4637abde2425433ee87e1749d5a117cd6c9 ]]
[[ "$(sha256sum "$R"|cut -d' ' -f1)" == 378cdd1d013bbd45d7989dc6acf62e3c9d9eefe0587060c4488fbc648ecf5ece ]]
[[ "$(sha256sum "$M"|cut -d' ' -f1)" == 5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1 ]]
[[ "$(sha256sum "$V"|cut -d' ' -f1)" == fa77856385c7527e9052941a63eb951643ed629d800ff3eb1c24cd75417b8381 ]]
[[ "$(sha256sum /usr/bin/blender|cut -d' ' -f1)" == 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 ]]
old="$D/actual-stock-mathutils-recipe-coordinate-probe-$sp-v1/coordinate-reconstruction-receipt.json"
if [[ "$sp" == jac ]];then pin=0428e1bd4969bd59afad9e22ec217e3a58929e6fc00f057977f37956ce0de596
else pin=03c67622ab14537adcd95572d856e12e8f007acbe0984b0c73ae37947e97e77b;fi
[[ "$(sha256sum "$old"|cut -d' ' -f1)" == "$pin" ]]
out="$D/dec28-system-mathutils-coordinate-probe-$sp-v1";state="$out-state"
[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
# Additional stricter host floor; never relax limits on reset or resource hold.
avail=$(awk '$1=="MemAvailable:"{print $2}' /proc/meminfo)
[[ "$avail" =~ ^[0-9]+$ && "$avail" -ge 6815744 ]] || { echo "HELD: shared host memory below 6.5GiB after lock"; exit 6; }
# Existing exact pure historical source preflight; no native operation here.
/usr/bin/env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 -B "$P" --preflight "$B"
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=6s 90s python3 -B "$G" "$sp" "$out" "$state" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" > "$state/exit-code.txt"
sha256sum "$state/native.log"
[[ -f "$out/coordinate-reconstruction-receipt.json" ]] && sha256sum "$out/coordinate-reconstruction-receipt.json"
[[ -f "$state/current-runtime-observation.json" ]] && sha256sum "$state/current-runtime-observation.json"
[[ "$rc" == 0 ]]
# Strict independent comparison with original stored probes and exact source.
python3 -B "$V" "$sp"
