#!/usr/bin/env bash
# Root-coordinated one species only; no native master, scene edit/save or render.
set -euo pipefail
umask 077
[[ $# == 2 && "$1" =~ ^(jac|silk)$ && "$2" == ROOT_COORDINATED_REAL_PUBLISHED_RECIPE_MATHUTILS_COORDINATE_PROBE_ONLY ]]
sp="$1"
D="$(cd "$(dirname "$0")" && pwd -P)"
B="$(cd "$D/../.." && pwd -P)"
P="$D/reconstruct_archived_prior_wood_key_coordinates_v1.py"
G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P" | cut -d' ' -f1)" == 0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635 ]]
[[ "$(sha256sum "$G" | cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL" | cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
/usr/bin/env PYTHONDONTWRITEBYTECODE=1 python3 -B "$P" --preflight "$B"
out="$D/actual-stock-mathutils-recipe-coordinate-probe-$sp-v1"
state="$out-state"
[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=6s 90s python3 -B "$G" "$BL" --background --factory-startup --disable-autoexec --threads 1 --python-exit-code 17 --python "$P" -- probe "$sp" "$out" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" > "$state/exit-code.txt"
sha256sum "$state/native.log"
[[ -f "$out/coordinate-reconstruction-receipt.json" ]] && sha256sum "$out/coordinate-reconstruction-receipt.json"
[[ "$rc" == 0 ]]
[[ -f "$out/coordinate-reconstruction-receipt.json" ]]
python3 -B - "$out/coordinate-reconstruction-receipt.json" <<'PY'
import json,sys
o=json.load(open(sys.argv[1]))
assert o['mode']=='probe'
assert o['requested_coordinate_axes']==18 and o['exact_coordinate_axes_matched']==18
assert o['all_requested_coordinate_axes_exact'] and not o['exact_native_parent_binary_recovered']
print('Exact 18 original actual coordinate axes probe PASS, not full original archive or scene recovery')
PY
