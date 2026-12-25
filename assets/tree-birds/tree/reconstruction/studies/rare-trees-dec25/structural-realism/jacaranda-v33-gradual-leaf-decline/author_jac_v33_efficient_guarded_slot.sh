#!/bin/bash
# Separate future V3.3 efficient exact author only, previous timeout preserved.
# Same exact kernel/current source/forecast and actual receipt pins; compressed native output, original time/memory/file guard unchanged.
set -euo pipefail
umask 077
test "$#" -eq 2
leaf_sha="$1";crop_sha="$2"
[[ "$leaf_sha" == cd0df2c940ade0633dda5f7792d4edbf5a86349a95d0d5da6f776f63ec388cc6 && "$crop_sha" == 4a86fb0b1866e85d19eea55b2ccbb54216043e4c3a64a253a2ce03327387144e ]]
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v32-first-life-capsule-clean-native-source"
stem=cerrado-jacaranda-native-v32-first-life-capsules
master="$clean/$stem.blend";author="$clean/$stem.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
leaf="$clean/independent-stock-v32-leaf-wood-attempt1/native-v32-leaf-wood-reopen.json"
crop="$clean/independent-stock-v32-crop-attempt1/native-v32-crop-reopen.json"
pure="$base/structural-realism/jacaranda-v32-first-real-crop/actual-v31-v32-native-source-crop-leaf-equality.json"
forecast="$work/actual-supported-v33-leaf-forecast-witness.json"
source="$work/author_gradual_leaf_decline_efficient.py";kernel="$work/jac_staggered_abscission_kernel.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
failed="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-author-attempt1"
failed_log="$failed/native-author.log";failed_temp="$failed/cerrado-jacaranda-native-v33-supported-gradual-decline.blend@"
out="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-author-attempt2";target="$out/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$leaf" "$crop" "$pure" "$forecast" "$source" "$kernel" "$failed_log" "$failed_temp" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d' "$master" \
 '5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b' "$author" \
 '3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658' "$identity" \
 "$leaf_sha" "$leaf" "$crop_sha" "$crop" \
 '3a28609bf75d76db4e612e9d659b2786311834cc45dcb1d2288f3b84bf368d0e' "$pure" \
 'f9b73e3c1ec4d48ad12d08fa598b48419ccaea02c6f5a6fd8017cf095a21584d' "$forecast" \
 'd4b6e3c645748636cf9d99e26a1d84069dfd41d77a88d744617daa4dbf758336' "$source" \
 '2a981be16d3152f10e66856811af42697660e37772faec622b1137923c5fbe4b' "$kernel" \
 'ef0873c297f1da43b6d34529faabef0c3d7e2fbe04c7afeb64b958086ea3a8ef' "$failed_log" \
 '95691138287de38ace4fc8107266e831b7b959234733226f8a5c000df952a522' "$failed_temp" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
 test "$(stat -c %s "$failed_log")" -eq 116
 test "$(stat -c %s "$failed_temp")" -eq 51531199
 test ! -e "$failed/cerrado-jacaranda-native-v33-supported-gradual-decline.blend"
 test ! -e "$failed/cerrado-jacaranda-native-v33-supported-gradual-decline.author.json"
 /usr/bin/python3 -B - "$leaf" "$crop" <<'PY'
from pathlib import Path
import json,sys
for phase,p in zip(('leaf-wood','crop'),sys.argv[1:]):
 r=json.loads(Path(p).read_text())
 assert r['phase']==phase and r['native_master_sha256']=='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
 assert r['native_author_sha256']=='5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b' and r['neutral_identity_sha256']=='3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658'
 assert r['native_stock']=='4.3.2' and r['actual_native_scene_objects']==9914 and r['exact_pure_v31_v32_semantic_comparison_sha256']=='3a28609bf75d76db4e612e9d659b2786311834cc45dcb1d2288f3b84bf368d0e'
 if phase=='leaf-wood':assert r['actual_existing_parent_aware_v33_forecast_input_exact']and r['actual_native_leaf_actor_count']==6128
 else:assert r['actual_native_capsule_pairs']==160 and r['actual_prior_unshown_dry_crop_actor_count_hidden_and_zero']==118 and r['all_new_current_crop_actions_match_actual_pure_source_audit']
PY
}
(
 flock -n 9 || { echo 'Shared native lane busy; no V3.3 native author launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$source" "$kernel" "$out/source/"
 printf '%s  %s\n' \
 'd4b6e3c645748636cf9d99e26a1d84069dfd41d77a88d744617daa4dbf758336' "$out/source/author_gradual_leaf_decline_efficient.py" \
 '2a981be16d3152f10e66856811af42697660e37772faec622b1137923c5fbe4b' "$out/source/jac_staggered_abscission_kernel.py" |sha256sum --strict -c -
 trap 'date -u "+Jac V3.3 efficient native author lane released %FT%TZ"' EXIT
 date -u '+Jac V3.3 efficient native author lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/author_gradual_leaf_decline_efficient.py" -- "$target" "$leaf_sha" "$crop_sha" "$pure" "$forecast"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json";verify
 /usr/bin/python3 -B - "$target" "$leaf_sha" "$crop_sha" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==d and a['nbytes']==p.stat().st_size
r=a['gradual_dry_leaf_decline_revision']
assert r['exact_supported_first_life_predecessor_master_sha256']=='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
assert r['exact_actual_v32_leaf_wood_stock_sha256']==sys.argv[2]and r['exact_actual_v32_crop_stock_sha256']==sys.argv[3]
assert r['actual_owner_aware_forecast_counts_and_dates_reproduced_from_native_written_knots'] and r['all_source_wood_and_leaf_owner_gates_and_outside_window_aggregate_dates_exact']
assert r['existing_actual_leaf_actor_count']==6128 and r['actual_native_local_scale_and_rotation_source_knots_preserved_outside_dry_windows']==281888 and r['new_sparse_individual_leaf_dates']==179297 and r['actual_modified_leaf_visibility_gate_count']==5033
assert r['all_existing_native_wood_action_signatures_unchanged_count']==802 and r['all_existing_native_flower_and_current_crop_action_mesh_parent_signatures_unchanged_count']==2964
q=r['native_curve_write_efficiency_proof']
assert q['fcurves_retained_and_updated_in_place']==6128*6+5033*2 and q['all_updated_original_native_fcurve_identity_and_settings_preserved']
assert q['full_actual_native_written_point_value_checks']==q['actual_native_written_interpolation_checks'] and q['separate_fresh_native_compressed_save_under_original_512MiB_file_cap']
with p.open('rb')as f:assert f.read(4)==bytes.fromhex('28b52ffd')
assert p.stat().st_size<=512*1024**2
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
