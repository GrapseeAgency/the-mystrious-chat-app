#!/usr/bin/env bash
# Root only, one species, a distinct local full V1 native reconstruction.
# The original exact master is absent and is not overwritten.
set -euo pipefail
umask 077
[[ $# == 2 && "$1" =~ ^(jac|silk)$ && "$2" == ROOT_COORDINATED_DISTINCT_ORIGINAL_SOURCE_REAUTHOR_ONLY ]]
sp="$1"
D="$(cd "$(dirname "$0")" && pwd -P)"
B="$(cd "$D/../.." && pwd -P)"
P="$B/author_native_tree.py"
G="$B/no_network_official_blender_432_exec.py"
BL="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
[[ "$(sha256sum "$P" | cut -d' ' -f1)" == 7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837 ]]
[[ "$(sha256sum "$G" | cut -d' ' -f1)" == 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd ]]
[[ "$(sha256sum "$BL" | cut -d' ' -f1)" == 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 ]]
if [[ "$sp" == jac ]]; then
  spec="$B/cerrado-jacaranda-study/specimen.json"; pin=03dfda00ed5fc1269b7255455e7bd1b78a3453370a2580f85f0e4a139c2620b3
  author="$B/cerrado-jacaranda-study/cerrado-jacaranda-study-native-v1.author.json"; apin=91ff4794d69441980a0984891df403bc5738c7ab352b96eb657d7e3a887c284d
  name="Cerrado-Jacaranda-Reconstructed-Original-Source-v1.blend"
else
  spec="$B/persian-silk-tree/specimen.json"; pin=33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67
  author="$B/persian-silk-tree/persian-silk-tree-native-v1.author.json"; apin=c065ece8dc5215cfae703eca9badd224e887415637f5acd136326ee9ac2a38cd
  name="Persian-Silk-Reconstructed-Original-Source-v1.blend"
fi
[[ "$(sha256sum "$spec" | cut -d' ' -f1)" == "$pin" && "$(sha256sum "$author" | cut -d' ' -f1)" == "$apin" ]]
[[ "$(sha256sum "$D/verify_reauthored_v1_author_metadata_source_v1.py" | cut -d' ' -f1)" == 06a0aa5b613608287165783891b4ed9ac1aa87c8739c80fe0e11f32d8749c867 ]]
prior="$D/actual-stock-mathutils-recipe-coordinate-full-$sp-v1"
python3 -B - "$prior/coordinate-reconstruction-receipt.json" "$sp" <<'PY2'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);o=json.loads(p.read_bytes())
assert o['species']==sys.argv[2] and o['mode']=='full' and o['full_original_input_coordinate_archive_reconstructed'] and o['all_requested_coordinate_axes_exact']
assert not o['exact_native_parent_binary_recovered']
assert int(o['exact_coordinate_axes_matched'])==(802 if sys.argv[2]=='jac' else 576)
PY2
out="$D/actual-original-source-reauthor-$sp-v1"
state="$out-state"
[[ ! -e "$out" && ! -e "$state" ]]
exec 9>/tmp/anuxeve-native.lock
flock -n -x 9
mkdir -m700 "$out" "$state" "$state/home" "$state/tmp" "$state/config" "$state/cache"
set +e
env HOME="$state/home" TMPDIR="$state/tmp" BLENDER_USER_CONFIG="$state/config" XDG_CACHE_HOME="$state/cache" SDL_AUDIODRIVER=dummy OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout --kill-after=8s 150s python3 -B "$G" "$BL" --background --factory-startup --disable-autoexec --threads 1 --python-exit-code 17 --python "$P" -- "$spec" "$out/$name" >"$state/native.log" 2>&1
rc=$?
set -e
echo "$rc" >"$state/exit-code.txt"
sha256sum "$state/native.log"
[[ "$rc" == 0 ]]
[[ -f "$out/$name" && -f "$out/${name%.blend}.author.json" ]]
PYTHONDONTWRITEBYTECODE=1 python3 -B "$D/verify_reauthored_v1_author_metadata_source_v1.py" "$sp" "$out/$name" >"$out/metadata-source-comparison.json"
sha256sum "$out/$name" "$out/${name%.blend}.author.json" "$out/metadata-source-comparison.json"
echo "New original-source native scene saved; exact metadata comparison passed; independent actual stock pending."
