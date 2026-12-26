#!/usr/bin/env bash
# Root only; exact actual prior 18-axis probe receipt required. One species.
# No original/native scene opening, mutation, rendering, or .blend output.
set -euo pipefail
umask 077
[[ $# == 4 && "$1" =~ ^(jac|silk)$ && "$2" == ROOT_COORDINATED_REAL_PUBLISHED_RECIPE_FULL_ORIGINAL_WOOD_COORDINATES_ONLY && "$3" =~ ^[a-f0-9]{64}$ && "$4" =~ ^[a-f0-9]{64}$ ]]
sp="$1"; probe_sha="$3"; log_sha="$4"
D="$(cd "$(dirname "$0")" && pwd -P)"
B="$(cd "$D/../.." && pwd -P)"
P="$D/reconstruct_archived_prior_wood_key_coordinates_v1.py"
G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P" | cut -d' ' -f1)" == 0bc1d5b3a13d8c5d160ed79b48a1edb6f841e25937f9e39c21791dc163c82635 ]]
[[ "$(sha256sum "$G" | cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL" | cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
probe="$D/actual-stock-mathutils-recipe-coordinate-probe-$sp-v1"
if [[ "$sp" == jac ]]; then
  [[ "$probe_sha" == 0428e1bd4969bd59afad9e22ec217e3a58929e6fc00f057977f37956ce0de596 && "$log_sha" == 8d7ffa7f960fee13fd9a896e1e4d49b248bc020114d0f6fc8d74036b6613ddf1 ]]
else
  [[ "$probe_sha" == 03c67622ab14537adcd95572d856e12e8f007acbe0984b0c73ae37947e97e77b && "$log_sha" == 5c246b364cd365b0a08cd99677c7817e11ba439e684cb7adcb5dc24408ed1341 ]]
fi
[[ "$(sha256sum "$probe/coordinate-reconstruction-receipt.json" | cut -d' ' -f1)" == "$probe_sha" ]]
[[ "$(sha256sum "$probe-state/native.log" | cut -d' ' -f1)" == "$log_sha" ]]
[[ "$(cat "$probe-state/exit-code.txt")" == 0 ]]
python3 -B - "$probe/coordinate-reconstruction-receipt.json" "$sp" <<'PY'
import json,sys
o=json.load(open(sys.argv[1]))
assert o["species"]==sys.argv[2] and o['mode']=='probe'
assert o['actual_source_owner_history_all_identity_checks']==o['expected_total_axes']==(802 if sys.argv[2]=='jac' else 576)
assert o['requested_coordinate_axes']==o['exact_coordinate_axes_matched']==18 and o['all_requested_coordinate_axes_exact']
assert all(x['exact_coordinate_hash_match'] for x in o['raw_original_coordinate_axis_results'])
assert not o['exact_native_parent_binary_recovered']
PY
/usr/bin/env PYTHONDONTWRITEBYTECODE=1 python3 -B "$P" --preflight "$B"
out="$D/actual-stock-mathutils-recipe-coordinate-full-$sp-v1"
state="$out-state"
[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=6s 150s python3 -B "$G" "$BL" --background --factory-startup --disable-autoexec --threads 1 --python-exit-code 17 --python "$P" -- full "$sp" "$out" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" > "$state/exit-code.txt"
sha256sum "$state/native.log"
[[ -f "$out/coordinate-reconstruction-receipt.json" ]] && sha256sum "$out/coordinate-reconstruction-receipt.json"
[[ "$rc" == 0 ]]
[[ -f "$out/coordinate-reconstruction-receipt.json" && -f "$out/reconstructed-original-coordinate-arrays.npz" ]]
python3 -B - "$out/coordinate-reconstruction-receipt.json" "$out/reconstructed-original-coordinate-arrays.npz" "$sp" <<'PY'
import json,sys,hashlib,pathlib
p=pathlib.Path(sys.argv[2]);o=json.load(open(sys.argv[1]));n=802 if sys.argv[3]=='jac' else 576
assert o['mode']=='full' and o['species']==sys.argv[3]
assert o['requested_coordinate_axes']==o['exact_coordinate_axes_matched']==n and o['full_original_input_coordinate_archive_reconstructed']
assert o['all_requested_coordinate_axes_exact'] and not o['exact_native_parent_binary_recovered']
assert p.stat().st_size==o['raw_reconstruction_archive_local_bytes']
with p.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==o['raw_reconstruction_archive_local_sha256']
print('All original archived source raw coordinate axes exact, not prior corrected ring archive or native scene.')
PY
