#!/bin/bash
# One future root-assigned separate native pioneer-leaflet maturation study.
# Exact current audited species parent; no other native scene work.
set -euo pipefail
umask 077
test "$#" -eq 1
slug="$1"
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
case "$slug" in
 persian-silk-tree)
  ver=v42;source_ver=v42-supported-emergence;stem=persian-silk-tree-native-v42-supported-emergence
  mh=032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57
  ah=191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8
  ih=41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4
  kh=7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2
  yh=e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715
  eh=49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627
  sh=2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3
  outstem=persian-silk-tree-native-v42-pioneer-leaflet-study;;
 cerrado-jacaranda-study)
  ver=v31;source_ver=v31-supported-emergence;stem=cerrado-jacaranda-native-v31-supported-emergence
  mh=1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb
  ah=f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e
  ih=3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb
  kh=558b30fe96707106ce4e7ed448a3c42edd592dfbe5973a4ca0ff2bebdf0cef04
  yh=9356ff6c2fc4864a70c858db860ede7e6172399b42662119bc62cdc12ff75932
  eh=a9cfa7f7f712b44c8127719d2ee353b9a4eeb562556b42db7081d03335990bde
  sh=6c55cf7603c9bc79021be485f017a2647e2eff02a0e5e0e212233e35d4d1926d
  outstem=cerrado-jacaranda-native-v31-pioneer-leaflet-study;;
 *) exit 64;;
esac
clean="$base/$slug/$source_ver-clean-native-source";master="$clean/$stem.blend";author="$clean/$stem.author.json";proof="$clean/neutral-factory-ui-identity-proof.json"
keys="$clean/independent-stock-$ver-keys-attempt1/native-$ver-keys-reopen.json";young="$clean/independent-stock-$ver-young-attempt1/native-$ver-young-reopen.json"
emergence="$clean/independent-stock-$ver-emergence-attempt1/native-$ver-emergence-reopen.json";season="$clean/independent-stock-$ver-season-attempt1/native-$ver-season-reopen.json"
source="$work/author_pioneer_leaflet_maturation_study.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$base/$slug/$ver-pioneer-leaflet-study-author-attempt1";target="$out/$outstem.blend"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$proof" "$keys" "$young" "$emergence" "$season" "$source" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 "$mh" "$master" "$ah" "$author" "$ih" "$proof" "$kh" "$keys" "$yh" "$young" "$eh" "$emergence" "$sh" "$season" \
 '306cc3d0797c4cf66d150e73efd9df6b44b5c2d7e0f07b8abf968dace4c98647' "$source" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no pioneer leaf study author launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$source" "$out/source/author_pioneer_leaflet_maturation_study.py"
 printf '%s  %s\n' '306cc3d0797c4cf66d150e73efd9df6b44b5c2d7e0f07b8abf968dace4c98647' "$out/source/author_pioneer_leaflet_maturation_study.py" | sha256sum --strict -c -
 test ! -e "$target";test ! -e "${target%.blend}.author.json"
 trap 'date -u "+Pioneer leaflet study author lane released %FT%TZ"' EXIT
 date -u '+Pioneer leaflet study author lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/author_pioneer_leaflet_maturation_study.py" -- "$slug" "$target"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json"
 verify
 /usr/bin/python3 -B - "$target" "$mh" "$ah" "$ih" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==d and a['nbytes']==p.stat().st_size
r=a['pioneer_leaflet_maturation_study'];assert [r[k]for k in ('exact_parent_master_sha256','exact_parent_author_sha256','exact_parent_neutral_sha256')]==sys.argv[2:]
assert r['original_only_eight_axis0_pioneers_refined']==8 and len(r['excluded_actual_late_axis_early_metadata_row'])==1
assert r['original_native_wood_geometry_untouched'] and r['all_original_actor_names_and_native_transform_actions_retained'] and r['all_original_parent_bindings_retained']
assert r['every_nonpioneer_mesh_assignment_unchanged']and r['all_original_leaf_donor_data_and_shape_key_actions_preserved']and r['original_adult_leaflet_geometry_and_source_clock_camera_preserved']and r['original_flower_and_fruit_actors_unchanged']
assert len(r['actual_pioneer_donor_and_fold_witnesses'])==8 and all(w['fully_unfolded_source_frame']<=175 and w['actual_owner_axis']==0 for w in r['actual_pioneer_donor_and_fold_witnesses'])
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
