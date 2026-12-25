#!/bin/bash
# Future one separately root-authorized actual Jacaranda V3.1 native AUTHOR-only slot.
# Bind actual verified pure support receipt and transform NPZ hashes, no retries or overwrite.
set -euo pipefail
umask 077
test "$#" -eq 2
recipe_sha="$1";curve_sha="$2"
for h in "$recipe_sha" "$curve_sha";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
prior="$base/cerrado-jacaranda-study/v3-structural-clean-native-source"
master="$prior/cerrado-jacaranda-native-v3-living-junctions.blend"
author="${master%.blend}.author.json"
proof="$prior/neutral-factory-ui-identity-proof.json"
keys="$prior/independent-stock-v3-keys-attempt1/native-v3-keys-reopen.json"
source="$work/author_supported_emergence_audited.py"
pure="$work/jacaranda_v31_growth_ownership_receipt_path_correction.py"
pure_guard="$work/no_network_pure_jac_v31_exec.py";pure_wrapper="$work/run_pure_jac_v31_guarded.sh"
recipe="$work/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-receipt.json"
curves="$work/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz"
arrays="$base/structural-realism/persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$base/cerrado-jacaranda-study/v31-supported-emergence-author-attempt1"
target="$out/cerrado-jacaranda-native-v31-supported-emergence.blend"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$proof" "$keys" "$source" "$pure" "$pure_guard" "$pure_wrapper" "$recipe" "$curves" "$arrays" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'ffccd2e16132754516d596684e26619b93ca3931b4434980eb7c567f0c10255f' "$master" \
 '965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220' "$author" \
 '822877b23f4b56f35e5c51e393ab6e5a0b1621804045b443920964a34a8f806b' "$proof" \
 'a74fe73854e3dbe470a8a0e1bdf0d6930a952d50b08dcb09a3fbd72d935d93e6' "$keys" \
 '5fee1a337b2e3e02e96c88cb7dd05cd43555a138730167e0a053c6a84cb1e891' "$source" \
 '44f51eb5928616b30caafd4b8ea46c127c931833ba62917a39463a3edae55638' "$pure" \
 '323e543297b3ef634b988b9b08e158aa0cd2b8793bb67de35bd93b3f40c970f0' "$pure_guard" \
 'd2b2b230467e98ad7a9bbded2ddb7f7d01c66632550e6c7be9c7ac028f10aab3' "$pure_wrapper" \
 "$recipe_sha" "$recipe" "$curve_sha" "$curves" \
 '1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849' "$arrays" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no provisional Jac V3.1 author launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$source" "$out/source/author_supported_emergence_audited.py"
 printf '%s  %s\n' '5fee1a337b2e3e02e96c88cb7dd05cd43555a138730167e0a053c6a84cb1e891' "$out/source/author_supported_emergence_audited.py" | sha256sum --strict -c -
 test ! -e "$target";test ! -e "${target%.blend}.author.json"
 trap 'date -u "+Jacaranda V3.1 AUTHOR lane released %FT%TZ"' EXIT
 date -u '+Jacaranda V3.1 AUTHOR lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/author_supported_emergence_audited.py" -- "$target" "$recipe" "$recipe_sha" "$curve_sha" "$arrays"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json"
 verify
 /usr/bin/python3 -B - "$target" "$recipe" "$recipe_sha" "$curve_sha" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text());q=json.loads(Path(sys.argv[2]).read_text())
with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==d and a['nbytes']==p.stat().st_size and a['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in a['status']
r=a['supported_juvenile_emergence_revision']
assert r['exact_prior_v3_master_sha256']=='ffccd2e16132754516d596684e26619b93ca3931b4434980eb7c567f0c10255f'
assert r['exact_prior_v3_keys_reopen_sha256']=='a74fe73854e3dbe470a8a0e1bdf0d6930a952d50b08dcb09a3fbd72d935d93e6'
assert r['exact_pure_precompute_receipt_sha256']==sys.argv[3] and r['exact_transform_archive_sha256']==sys.argv[4]
assert r['all_existing_native_absolute_wood_key_payloads_byte_identical_count']==31427
assert r['native_actual_support_binding_corrections']==795 and r['native_actual_wood_action_knots']==q['actual_float32_transform_knots']
assert r['actual_organ_native_parent_bindings']==9092 and r['actual_premature_organ_visibility_gate_corrections']==q['organs_needing_premature_visibility_gate_change']
assert r['original_camera_native_action_sha256']=='b453ee755c3f10fee1b7e2466aeb6d9c606587a8d092da0f00fe2faf05ce4f6b'
assert r['actual_adult_matrix_rows_matched']==r['actual_adult_float32_exact_matrix_rows']==29682
assert r['maximum_actual_adult_world_matrix_difference']==0. and r['maximum_actual_adult_visible_depsgraph_matrix_difference']<3.e-6 and r['maximum_actual_adult_forced_hidden_depsgraph_matrix_difference']<3.e-6
assert set(r['actual_adult_native_action_and_depsgraph_witnesses'])=={'474','510','774'}
assert all(v['matched_all_native_action_world_rows']==9894 and v['matched_forced_hidden_native_rows']>0 for v in r['actual_adult_native_action_and_depsgraph_witnesses'].values())
assert set(r['actual_juvenile_native_witnesses'])=={'30','350','421'}
assert all(v['actual_world_parent_gap_m']<.001 and v['actual_world_organ_seat_residual_m']<5.e-5 for v in r['actual_juvenile_native_witnesses'].values())
assert r['original_all_organ_local_meshes_and_nonvisibility_actions_preserved'] and r['all_existing_scene_object_names_preserved']
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
