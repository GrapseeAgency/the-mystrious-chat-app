#!/bin/bash
# Future one optional independently validated material-only bark study author slot.
# Exact current native parent + actual four-phase receipts + actual census.
# Separate study branch, not a request to run or change the current life scene.
set -euo pipefail
umask 077
test "$#" -eq 5
slug="$1";kh="$2";yh="$3";eh="$4";sh="$5"
for h in "$kh" "$yh" "$eh" "$sh";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
case "$slug" in
 persian-silk-tree)
  ver=v42;source_ver=v42-supported-emergence;stem=persian-silk-tree-native-v42-supported-emergence
  mh=032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57
  ah=191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8
  ih=41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4
  census="$work/persian-v42-actual-native-bark-leaf-source-census.json"
  ch=82e2017f78ad89bb1a5d98553a0ee2c7014d1061822c9f8acd73154cb51c571a
  target_stem=persian-silk-tree-native-v42-intrinsic-bark-study;wood=576;keys_count=22731;;
 cerrado-jacaranda-study)
  ver=v31;source_ver=v31-supported-emergence;stem=cerrado-jacaranda-native-v31-supported-emergence
  mh=1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb
  ah=f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e
  ih=3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb
  census="$work/jacaranda-v31-actual-native-bark-leaf-source-census.json"
  ch=6b11513342a05bccf085459abc4cba9d578544fdb71ad64482bf08cc0b890d88
  target_stem=cerrado-jacaranda-native-v31-intrinsic-bark-study;wood=802;keys_count=31427;;
 *) exit 64;;
esac
clean="$base/$slug/$source_ver-clean-native-source";master="$clean/$stem.blend";author="$clean/$stem.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
keys="$clean/independent-stock-$ver-keys-attempt1/native-$ver-keys-reopen.json"
young="$clean/independent-stock-$ver-young-attempt1/native-$ver-young-reopen.json"
emergence="$clean/independent-stock-$ver-emergence-attempt1/native-$ver-emergence-reopen.json"
season="$clean/independent-stock-$ver-season-attempt1/native-$ver-season-reopen.json"
source="$work/author_intrinsic_bark_material_study.py"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$base/$slug/$ver-intrinsic-bark-study-author-attempt1";target="$out/$target_stem.blend"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$keys" "$young" "$emergence" "$season" "$source" "$census" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 "$mh" "$master" "$ah" "$author" "$ih" "$identity" \
 "$kh" "$keys" "$yh" "$young" "$eh" "$emergence" "$sh" "$season" "$ch" "$census" \
 '80345def09bbdb286a4634a43d3400c806b70d9f9456b43b83a01bce0762a8e5' "$source" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no intrinsic bark study author launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$source" "$out/source/author_intrinsic_bark_material_study.py"
 printf '%s  %s\n' '80345def09bbdb286a4634a43d3400c806b70d9f9456b43b83a01bce0762a8e5' "$out/source/author_intrinsic_bark_material_study.py" | sha256sum --strict -c -
 test ! -e "$target";test ! -e "${target%.blend}.author.json"
 trap 'date -u "+Intrinsic bark study AUTHOR lane released %FT%TZ"' EXIT
 date -u '+Intrinsic bark study AUTHOR lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/author_intrinsic_bark_material_study.py" -- "$slug" "$target" "$census" "$kh" "$yh" "$eh" "$sh"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json"
 verify
 /usr/bin/python3 -B - "$target" "$mh" "$ah" "$ih" "$ch" "$wood" "$keys_count" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==d and a['nbytes']==p.stat().st_size
r=a['intrinsic_bark_material_study_revision']
assert [r[k]for k in ('exact_parent_master_sha256','exact_parent_author_sha256','exact_parent_neutral_sha256','exact_actual_bark_census_sha256')]==sys.argv[2:6]
assert r['actual_curved_material_coordinate_meshes']==int(sys.argv[6]) and r['exact_unchanged_native_wood_key_payloads']==int(sys.argv[7])
assert r['exact_unchanged_wood_actions_and_scene_actor_ids'] and r['all_existing_nonwood_actors_and_material_assignments_preserved']
assert r['all_original_material_graphs_unchanged'] and r['all_existing_older_camera_actions_and_source_clock_unchanged']
assert r['original_native_age_RGB_curve_unchanged'] and r['original_color_alpha_fcurves_unchanged']
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
