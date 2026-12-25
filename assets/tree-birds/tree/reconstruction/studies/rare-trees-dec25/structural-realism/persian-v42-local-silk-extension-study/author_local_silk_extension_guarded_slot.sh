#!/bin/bash
# Optional one future exact current Persian V4.2 local six-head study only.
# No render, source revision replacement, network, or autoexec.
set -euo pipefail
umask 077
test "$#" -eq 0
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/persian-silk-tree/v42-supported-emergence-clean-native-source"
stem=persian-silk-tree-native-v42-supported-emergence
master="$clean/$stem.blend";author="$clean/$stem.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
keys="$clean/independent-stock-v42-keys-attempt1/native-v42-keys-reopen.json"
young="$clean/independent-stock-v42-young-attempt1/native-v42-young-reopen.json"
emergence="$clean/independent-stock-v42-emergence-attempt1/native-v42-emergence-reopen.json"
season="$clean/independent-stock-v42-season-attempt1/native-v42-season-reopen.json"
source="$work/author_local_silk_filament_extension_study.py"
kernel="$work/local_silk_filament_extension_kernel.py"
census="$work/actual-floret-and-dry-wood-census-compact.json"
pure="$work/actual-local-silk-extension-pure-witness.json"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$base/persian-silk-tree/v42-local-silk-extension-study-author-attempt1"
target="$out/persian-silk-tree-native-v42-local-silk-extension-study.blend"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$keys" "$young" "$emergence" "$season" "$source" "$kernel" "$census" "$pure" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57' "$master" \
 '191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8' "$author" \
 '41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4' "$identity" \
 '7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2' "$keys" \
 'e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715' "$young" \
 '49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627' "$emergence" \
 '2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3' "$season" \
 '756f74a39af428e31fa85b0ed3ea2b811d533e0ce252c8d37aabd1b927779c1a' "$source" \
 'bb8387404ad74bd488ea8f307021ee209803df10c3e7e57210e91ca6b65c2027' "$kernel" \
 '39327b9bb2533348dc8bc77fcdd28a9fc78a7dfd0b22e21f47fd549085b39389' "$census" \
 'ffeaedcbf0d132ff7675161a0f17ae6c279b0fc7d2f22eb6c632b2364b2cf817' "$pure" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no silk head study author launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$source" "$kernel" "$census" "$pure" "$out/source/"
 printf '%s  %s\n' \
 '756f74a39af428e31fa85b0ed3ea2b811d533e0ce252c8d37aabd1b927779c1a' "$out/source/author_local_silk_filament_extension_study.py" \
 'bb8387404ad74bd488ea8f307021ee209803df10c3e7e57210e91ca6b65c2027' "$out/source/local_silk_filament_extension_kernel.py" \
 '39327b9bb2533348dc8bc77fcdd28a9fc78a7dfd0b22e21f47fd549085b39389' "$out/source/actual-floret-and-dry-wood-census-compact.json" \
 'ffeaedcbf0d132ff7675161a0f17ae6c279b0fc7d2f22eb6c632b2364b2cf817' "$out/source/actual-local-silk-extension-pure-witness.json" | sha256sum --strict -c -
 test ! -e "$target";test ! -e "${target%.blend}.author.json"
 trap 'date -u "+Persian local silk study author lane released %FT%TZ"' EXIT
 date -u '+Persian local silk study author lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/author_local_silk_filament_extension_study.py" -- "$target" "$out/source/local_silk_filament_extension_kernel.py" "$out/source/actual-floret-and-dry-wood-census-compact.json" "$out/source/actual-local-silk-extension-pure-witness.json"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json"
 verify
 /usr/bin/python3 -B - "$target" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==d and a['nbytes']==p.stat().st_size
r=a['local_silk_floret_extension_study']
assert r['source_master_sha256']=='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
assert r['actual_actors_retained']==5203 and r['actual_only_six_existing_heads_local_study']==6 and r['unmodified_other_actors']==5197
assert r['original_mesh_donors_all_retained']and r['source_wood_leaf_fruit_and_other_bloom_data_untouched']and r['all_original_actor_transform_visibility_actions_and_parent_bindings_exact']and r['original_camera_actions_and_source_frames_exact']
assert len(r['actual_study_rows'])==6 and all(x['actual_native_extension_key_targets']['all_first_stamen_rings_exact']and x['actual_native_extension_key_targets']['original_peduncle_and_calyx_vertices_exact']and x['source_f534_and_f840_shape_all_mature_zero']for x in r['actual_study_rows'])
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
