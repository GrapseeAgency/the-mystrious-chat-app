#!/bin/bash
# One actual same-camera f474 after exact independent native readback.
set -euo pipefail
umask 077
test "$#" -eq 1;R="$1";[[ "$R" =~ ^[0-9a-f]{64}$ ]]
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
old="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source"
prior="$old/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend";old_author="${prior%.blend}.author.json"
fixed="$old/actual-matched-fixed-profile-first-decline-attempt1/actual-matched-fixed-profile-plan.json"
b="$old/native-shared-match-v33-first-decline-f0474-attempt1";stem0=v33-first-decline-f0474
bg="$b/frames/$stem0-source-geometry.json";br="$b/frames/$stem0.json";braw="$b/frames/$stem0.png"
bs="$b/strict-critical-only-matched-profile/$stem0-strict.png";bp="$b/strict-critical-only-matched-profile/$stem0-strict-proof.json"
bed="$base/structural-realism/jacaranda-v33-opaque-continued-bed-study";proof="$bed/jacaranda-v33-actual-opaque-bed-candidate-proof.json";kernel="$bed/opaque_continued_bed_kernel.py";ah="$bed/author_jac_v33_opaque_continued_bed_study_rna_v2.py"
keys="$base/structural-realism/persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
local="$base/cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2"
master="$local/cerrado-jacaranda-native-v33-opaque-continued-bed-study.blend";author="${master%.blend}.author.json"
reopen="$local/independent-stock-opaque-bed-attempt1/native-opaque-bed-reopen.json"
rh="$work/verify_actual_jac_opaque_bed_stock.py";src="$work/render_actual_jac_opaque_bed_matched_f474.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$local/native-matched-opaque-bed-f0474-attempt1";stem=v33-opaque-bed-f0474
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$prior" "$old_author" "$fixed" "$bg" "$br" "$braw" "$bs" "$bp" "$master" "$author" "$reopen" "$proof" "$kernel" "$keys" "$ah" "$rh" "$src" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369' "$prior" \
 'cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f' "$old_author" \
 'f98517f3c2ec68f1035cae77b42eec41c2dce755cbc6ffd939d61a89e567b981' "$fixed" \
 '13a41cf554db126f2afe303d4c9cd22bf99995946dfc112f5a9df5d21f9080c3' "$bg" \
 'b8e4fd7b904fa97fe2b8a9a44b9b149fd4c2c2b1024c37339b2151c14937e11c' "$br" \
 '1f2f5674fc4efbb157194f5a93b8d8fa90c211cabf57ba8c26b2388bebe1d43a' "$braw" \
 'e2f264b07d759879b7d35b8471214d429811fcb5efcc3c87b3fc3e0ef440190b' "$bs" \
 '113917586775456a9d4c19e31a46ea7b5735d62e557d7a6471e092eeece7bb7b' "$bp" \
 '8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f' "$master" \
 '132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf' "$author" \
 "$R" "$reopen" \
 'b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4' "$proof" \
 '1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798' "$kernel" \
 '1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849' "$keys" \
 '05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b' "$ah" \
 '8f561849a9b86e2237310c6999b867d43959de07ede51d9c31f93b7cdeb4a86f' "$rh" \
 'a5ce65dff64bc99926d9d575dd20dbf968447eb2eed4adc087a9af1b33624199' "$src" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
 /usr/bin/python3 -B - "$reopen" <<'PY'
from pathlib import Path
import json,sys
r=json.loads(Path(sys.argv[1]).read_text())
assert r['native_master_sha256']=='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f'and r['native_author_sha256']=='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf'
assert r['actual_native_scene_objects']==9915 and r['actual_native_wood_absolute_payload_count']==31427 and r['actual_no_source_save_and_no_render']
assert r['actual_native_actor_counts']=={'wood':802,'leaf':6128,'flower':2644,'fruit':320}
assert len(r['actual_native_ground_geometry_and_material_proof']['actual_f474_nine_forward_evaluated_triangle_bvh_hits'])==9
PY
}
(
 flock -n 9 || { echo 'Shared native lane busy; no matched Jacaranda opaque bed render';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config" "$out/frames"
 trap 'date -u "+Jac opaque bed native matched f474 lane released %FT%TZ"' EXIT
 date -u '+Jac opaque bed native matched f474 lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$src" -- "$prior" "$old_author" "$fixed" "$bg" "$br" "$bs" "$bp" "$keys" "$reopen" "$R" "$proof" "$kernel" "$out/frames"
 } >"$out/render.log" 2>&1
 test -s "$out/frames/$stem.png";test -s "$out/frames/$stem.json";test -s "$out/frames/$stem-source-geometry.json"
 verify
 /usr/bin/python3 -B - "$out/frames" "$stem" "$R" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);s=sys.argv[2];r=json.loads((p/(s+'.json')).read_text());g=p/(s+'-source-geometry.json');q=json.loads(g.read_text());raw=p/(s+'.png')
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert r['actual_current_native_stock_reopen_sha256']==sys.argv[3] and r['native_source_sha256']=='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f'
assert r['native_source_frame']==474 and r['raw_native_png_sha256']==h(raw) and r['actual_geometry_receipt_sha256']==h(g)
assert r['source_objects_retained']==9915 and r['previous_source_objects']==9914 and r['one_new_opaque_annulus'] and r['source_actor_omissions']==0 and not r['source_scene_saved'] and not r['source_mesh_or_actor_assignments_changed_during_render']
assert r['actual_prior_geometry_sha256']=='13a41cf554db126f2afe303d4c9cd22bf99995946dfc112f5a9df5d21f9080c3'
assert r['dimensions']==[360,612] and r['samples']==16 and r['native_seed']==579 and r['native_denoising']=='OPENIMAGEDENOISE'
assert not r['adaptive_sampling']and not r['motion_blur']and not r['film_transparent']and r['same_fixed_camera_and_render_config_for_both_source_versions']
v=q['actual_all_original_f474_tree_values_exact'];assert v['actual_tracked_source_actors']==9894 and v['actual_visible_nonzero_source_counts']=={'wood':802,'leaf':6083,'bloom':2483,'fruit':0}
assert len(q['actual_ground_proof']['actual_f474_nine_forward_evaluated_triangle_bvh_hits'])==9
PY
 sha256sum "$out/frames/$stem.png" "$out/frames/$stem.json" "$out/frames/$stem-source-geometry.json" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
