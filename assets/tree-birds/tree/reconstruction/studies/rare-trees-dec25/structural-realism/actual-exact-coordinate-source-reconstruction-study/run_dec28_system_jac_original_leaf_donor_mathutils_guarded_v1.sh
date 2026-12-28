#!/usr/bin/env bash
# Root-only exact pure-source donor-coordinate mathutils run, no native scene.
set -euo pipefail
umask 077
[[ $# == 1 && "$1" == ROOT_COORDINATED_DEC28_JAC_DONOR_MATHUTILS_ONLY ]]
D="$(cd "$(dirname "$0")" && pwd -P)"
G="$D/no_network_dec28_system_jac_original_leaf_donor_mathutils_exec_v1.py"
R="$D/dec28_cold_jac_original_leaf_donor_mathutils_driver_v1.py"
M="$D/DEC28-SYSTEM-BLENDER-COLD-MATHUTILS-PROBE-RUNTIME-IDENTITY-v1.json"
[[ "$(sha256sum "$G"|cut -d' ' -f1)" == fd931681d3c81d8b5e8fdd95a8411038ddc060bcba54b3627e1df8692cb52c04 ]]
[[ "$(sha256sum "$R"|cut -d' ' -f1)" == c4c78a505780809b0de8623f832079705148b9b30f03583c26c9ae6b114b500d ]]
[[ "$(sha256sum "$M"|cut -d' ' -f1)" == 5cc5835903ea288f2565828fad8811528decc6626c23ae7f537bbe8d6d297da1 ]]
[[ "$(sha256sum /usr/bin/blender|cut -d' ' -f1)" == 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 ]]
out="$D/dec28-system-jac-original-leaf-donor-mathutils-v1";state="$out-state"
[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock; flock -n -x 9
avail=$(awk '$1=="MemAvailable:"{print $2}' /proc/meminfo)
[[ "$avail" =~ ^[0-9]+$ && "$avail" -ge 6815744 ]] || exit 6
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=6s 90s python3 -B "$G" "$out" "$state" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" > "$state/exit-code.txt"
sha256sum "$state/native.log"
[[ -f "$out/actual-jac-original-leaf-donor-mathutils-receipt.json" ]] && sha256sum "$out/actual-jac-original-leaf-donor-mathutils-receipt.json"
[[ "$rc" == 0 ]]
