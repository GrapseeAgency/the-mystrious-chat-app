#!/bin/bash
# Distinct RNA-v2 future root-approved Jacaranda opaque-ground author, no blind retry.
# Original current master, exact source proof and fixed camera, original failed source/log preserved.
# No render, source overwrite, resource cap change, or automatic launch.
set -euo pipefail
umask 077
test "$#" -eq 0
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source"
master="$clean/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend"
author="${master%.blend}.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
stock="$clean/independent-stock-v33-leaf-wood-attempt1/native-v33-leaf-wood-reopen.json"
fixed="$clean/actual-matched-fixed-profile-first-decline-attempt1/actual-matched-fixed-profile-plan.json"
kernel="$work/opaque_continued_bed_kernel.py";proof="$work/jacaranda-v33-actual-opaque-bed-candidate-proof.json"
script="$work/author_jac_v33_opaque_continued_bed_study_rna_v2.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
prior_script="$work/author_jac_v33_opaque_continued_bed_study.py"
failed="$base/cerrado-jacaranda-study/v33-opaque-continued-bed-author-attempt1/native-author.log"
out="$base/cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2"
target="$out/cerrado-jacaranda-native-v33-opaque-continued-bed-study.blend"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$stock" "$fixed" "$kernel" "$proof" "$script" "$prior_script" "$failed" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369' "$master" \
 'cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f' "$author" \
 'e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85' "$identity" \
 'e11b78772eca8fa5cf9123976f39f13835081a813890284ad5b38026d1beb03e' "$stock" \
 'f98517f3c2ec68f1035cae77b42eec41c2dce755cbc6ffd939d61a89e567b981' "$fixed" \
 '1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798' "$kernel" \
 'b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4' "$proof" \
 '05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b' "$script" \
 '1536f29a1e1a24c23db9a508cbe84faea3dbd1a4f4397b4f3e49f878793b6c1c' "$prior_script" \
 '551b534d5665f22424f77ad828147e4590a638cadbcae4819ea702236f008bf9' "$failed" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
 /usr/bin/python3 -B - "$proof" <<'PY'
from pathlib import Path
import json,sys
r=json.loads(Path(sys.argv[1]).read_text());g=r['actual_opaque_bed_candidate_geometry_proof']
assert r['source_master_sha256']=='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369'
assert r['actual_source_camera_plane_hit_failed_frame_count']==0 and r['actual_fixed_474_camera_ray_witness']['all_sample_rays_hit_plane_in_clip']
assert g['existing_bed_mesh_and_shape_key_action_never_replaced'] and g['source_ray_samples']==7569 and g['minimum_actual_candidate_boundary_margin_m']>=8.
assert g['actual_original_two_pressure_key_outer_ring_byte_equal'] and g['actual_separate_annulus_vertex_sha256']=='0a7f719aa298ceeb8b1cc728a729c0788bebefdb2e2a2c8ea8f986123b09a42e'
PY
}
(
 flock -n 9 || { echo 'Shared native lane busy; no opaque continued-bed author launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$kernel" "$proof" "$script" "$out/source/"
 printf '%s  %s\n' \
 '1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798' "$out/source/opaque_continued_bed_kernel.py" \
 'b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4' "$out/source/jacaranda-v33-actual-opaque-bed-candidate-proof.json" \
 '05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b' "$out/source/author_jac_v33_opaque_continued_bed_study_rna_v2.py" | sha256sum --strict -c -
 test ! -e "$target";test ! -e "${target%.blend}.author.json"
 trap 'date -u "+Jac V33 opaque continued-bed native lane released %FT%TZ"' EXIT
 date -u '+Jac V33 opaque continued-bed native lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/author_jac_v33_opaque_continued_bed_study_rna_v2.py" -- "$target" "$out/source/opaque_continued_bed_kernel.py" "$out/source/jacaranda-v33-actual-opaque-bed-candidate-proof.json"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json";verify
 /usr/bin/python3 -B - "$target" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==d and a['nbytes']==p.stat().st_size
r=a['local_opaque_continued_ground_study']
assert r['source_master_sha256']=='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369'
assert r['actual_original_scene_actors']==9914 and r['actual_scene_objects_after']==9915 and r['actual_existing_actors_unchanged_except_one_material_override']
assert r['actual_original_ground_mesh_and_two_relative_keys_ptrs_and_payloads_exact'] and r['actual_source_5_key_native_pressure_action_exact'] and r['actual_current_evaluated_native_ground_positions_exact']
assert r['actual_original_source_world_camera_and_action_curves_exact'] and r['actual_original_source_other_actor_data_parent_action_refs_exact'] and r['actual_original_ground_material_node_graph_byte_value_links_exact']
assert 'Transparent BSDF'not in r['actual_new_active_surface_nodes']and r['actual_new_source_geometry']['actual_separate_annulus_vertex_sha256']=='0a7f719aa298ceeb8b1cc728a729c0788bebefdb2e2a2c8ea8f986123b09a42e'
assert r['actual_authoring_no_render']and r['actual_zero_source_actor_omissions']
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
