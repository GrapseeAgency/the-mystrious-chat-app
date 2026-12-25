#!/bin/bash
# Future one root-approved Persian V4.2 camera/opaque ground author only.
# Existing managed lock and exact unchanged limits. Never launch by worker.
set -euo pipefail
umask 077
test "$#" -eq 0
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/persian-silk-tree/v42-supported-emergence-clean-native-source"
master="$clean/persian-silk-tree-native-v42-supported-emergence.blend"
author="${master%.blend}.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
keys="$clean/independent-stock-v42-keys-attempt1/native-v42-keys-reopen.json"
young="$clean/independent-stock-v42-young-attempt1/native-v42-young-reopen.json"
emergence="$clean/independent-stock-v42-emergence-attempt1/native-v42-emergence-reopen.json"
season="$clean/independent-stock-v42-season-attempt1/native-v42-season-reopen.json"
common="$base/structural-realism/jacaranda-v33-opaque-continued-bed-study"
groundkernel="$common/opaque_continued_bed_kernel.py";oldproof="$common/persian-v42-actual-bed-and-camera-limit-proof.json"
camkernel="$work/persian_physical_camera_axis_kernel.py";proof="$work/actual-persian-v42-camera-axis-and-opaque-bed-proof.json"
script="$work/author_persian_v42_physical_camera_and_opaque_bed_study_rna_v2.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
prior_script="$work/author_persian_v42_physical_camera_and_opaque_bed_study.py"
out="$base/persian-silk-tree/v42-physical-camera-axis-opaque-bed-rna-v2-author-attempt1"
target="$out/persian-silk-tree-native-v42-physical-camera-axis-opaque-bed-study.blend"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$keys" "$young" "$emergence" "$season" "$groundkernel" "$oldproof" "$camkernel" "$proof" "$script" "$prior_script" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57' "$master" \
 '191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8' "$author" \
 '41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4' "$identity" \
 '7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2' "$keys" \
 'e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715' "$young" \
 '49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627' "$emergence" \
 '2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3' "$season" \
 '1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798' "$groundkernel" \
 'a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad' "$oldproof" \
 '4045622c0810f9d0032a6856ade0f1ec1118c5cee4dada9784d27b15d32917a2' "$camkernel" \
 '386bc1514815872c1a22a3731a1de755844f30e50cb0f29c9f4ef1162de1fc26' "$proof" \
 '5865893c79edb4d0993622803cda690ab5719837e79ca9e2ce3210c889b6f045' "$script" \
 '61e350453fbcb818ea81bb93b2c8c7fca6034f5027ab5a783d973126d3c635cc' "$prior_script" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
 /usr/bin/python3 -B - "$proof" <<'PY'
from pathlib import Path
import json,sys
r=json.loads(Path(sys.argv[1]).read_text())
assert r['source_master_sha256']=='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
c=r['actual_corrected_camera_framing_and_ground_ray_proof'];g=r['actual_corrected_opaque_exterior_annulus_geometry_proof']
assert c['actual_proposed_optical_axis_backward_distance_m']==9.75 and c['actual_all_corrected_ray_samples_forward_within_clip'] and c['actual_all_840_camera_projection_shift_pixels_max']<.02
assert c['actual_all_plant_vertices_conservatively_inside_corrected_camera_clip']and c['actual_corrected_min_near_plane_clearance_above_highest_soil_m']>=.24999
assert g['source_ray_samples']==7560 and g['existing_bed_mesh_and_shape_key_action_never_replaced'] and g['actual_original_two_pressure_key_outer_ring_byte_equal']
assert g['actual_separate_annulus_vertex_sha256']=='a914f739a82d6fb8aa3707184ab98faf315bf8da26ce6c268c4379c0e9b038bc'
PY
}
(
 flock -n 9 || { echo 'Shared native lane busy; no Persian physical camera author launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$groundkernel" "$oldproof" "$camkernel" "$proof" "$script" "$out/source/"
 printf '%s  %s\n' \
 '1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798' "$out/source/opaque_continued_bed_kernel.py" \
 'a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad' "$out/source/persian-v42-actual-bed-and-camera-limit-proof.json" \
 '4045622c0810f9d0032a6856ade0f1ec1118c5cee4dada9784d27b15d32917a2' "$out/source/persian_physical_camera_axis_kernel.py" \
 '386bc1514815872c1a22a3731a1de755844f30e50cb0f29c9f4ef1162de1fc26' "$out/source/actual-persian-v42-camera-axis-and-opaque-bed-proof.json" \
 '5865893c79edb4d0993622803cda690ab5719837e79ca9e2ce3210c889b6f045' "$out/source/author_persian_v42_physical_camera_and_opaque_bed_study_rna_v2.py" | sha256sum --strict -c -
 test ! -e "$target";test ! -e "${target%.blend}.author.json"
 trap 'date -u "+Persian V4.2 physical camera axis author lane released %FT%TZ"' EXIT
 date -u '+Persian V4.2 physical camera axis author lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/author_persian_v42_physical_camera_and_opaque_bed_study_rna_v2.py" -- "$target" "$out/source/opaque_continued_bed_kernel.py" "$out/source/persian_physical_camera_axis_kernel.py" "$out/source/persian-v42-actual-bed-and-camera-limit-proof.json" "$out/source/actual-persian-v42-camera-axis-and-opaque-bed-proof.json"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json";verify
 /usr/bin/python3 -B - "$target" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==d and a['nbytes']==p.stat().st_size
r=a['physical_camera_axis_and_opaque_ground_study']
assert r['source_master_sha256']=='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
assert r['actual_original_scene_actors']==5203 and r['actual_scene_objects_after']==5205 and r['actual_original_all_existing_actors_unchanged_except_original_ground_material_override']
assert r['actual_original_bed_mesh_and_both_pressure_keys_unchanged'] and r['actual_current_evaluated_native_bed_positions_exact']
assert r['actual_original_source_world_and_camera_data_and_actions_exact'] and r['actual_zero_source_actor_omissions'] and r['actual_authoring_no_render']
assert r['actual_native_all_840_corrected_FCurve_projection_shift_pixels_max']<.02 and r['actual_native_all_840_corrected_near_clearance_above_existing_soil_m']>=.2499
assert 'Transparent BSDF'not in r['actual_active_opaque_surface_nodes']and r['actual_corrected_ground_geometry']['actual_separate_annulus_vertex_sha256']=='a914f739a82d6fb8aa3707184ab98faf315bf8da26ce6c268c4379c0e9b038bc'
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
