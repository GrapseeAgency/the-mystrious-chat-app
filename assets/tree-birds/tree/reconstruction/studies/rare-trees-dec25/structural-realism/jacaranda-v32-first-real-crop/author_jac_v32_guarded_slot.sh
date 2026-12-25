#!/bin/bash
# Future provisional Jacaranda V3.2 first displayed reproductive crop author-only.
# Exact actual V3.1 native author and expected local clean identity are pinned.
# Supply all four independently stock-reopened actual phase receipt hashes after PASS.
set -euo pipefail
umask 077
test "$#" -eq 4
kh="$1";yh="$2";eh="$3";sh="$4"
for h in "$@";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v31-supported-emergence-clean-native-source"
master="$clean/cerrado-jacaranda-native-v31-supported-emergence.blend";author="${master%.blend}.author.json";proof="$clean/neutral-factory-ui-identity-proof.json"
keys="$clean/independent-stock-v31-keys-attempt1/native-v31-keys-reopen.json"
young="$clean/independent-stock-v31-young-attempt1/native-v31-young-reopen.json"
emergence="$clean/independent-stock-v31-emergence-attempt1/native-v31-emergence-reopen.json"
season="$clean/independent-stock-v31-season-attempt1/native-v31-season-reopen.json"
source="$base/structural-realism/jacaranda-v32-author-first-life-capsules-bounded.py"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$base/cerrado-jacaranda-study/v32-first-life-capsule-author-attempt1";target="$out/cerrado-jacaranda-native-v32-first-life-capsules.blend"
mh=1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb
ah=f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e
ih=3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$proof" "$keys" "$young" "$emergence" "$season" "$source" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 "$mh" "$master" "$ah" "$author" "$ih" "$proof" \
 "$kh" "$keys" "$yh" "$young" "$eh" "$emergence" "$sh" "$season" \
 '1f54430198baf45c952db39cc1c35489342b4a799a98a72939c10d0ec2e23b8b' "$source" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
 /usr/bin/python3 -B - "$mh" "$ah" "$ih" "$keys" "$young" "$emergence" "$season" <<'PY'
from pathlib import Path
import json,sys
mh,ah,ih=sys.argv[1:4]
for phase,p in zip(('keys','young','emergence','season'),sys.argv[4:]):
 r=json.loads(Path(p).read_text())
 assert r['phase']==phase and r['native_master_sha256']==mh and r['native_author_sha256']==ah and r['neutral_identity_sha256']==ih
 assert r['exact_pure_recipe_sha256']=='35bb3618ff67414ee7f360b8ef86c33091c00d2e18e4c8d7bcc401a98e860d7b'
 assert r['exact_transform_archive_sha256']=='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b'
 assert r['native_wood_axes']==802 and r['original_absolute_wood_key_count']==31427 and r['actual_native_organ_parents']==9092
 if phase=='keys':
  assert r['actual_all_31427_reopened_stored_wood_key_payloads_byte_equal'] and r['actual_transform_action_knots']==84161 and r['actual_premature_visibility_gate_count']==1355
 else:
  q=r['actual_reopened_native_pose_checks'];assert len(q)==5
  for f,v in q.items():
   assert v['actual_supported_wood_max_gap_m']<(.0015 if '.'in f else .001) and v['actual_organ_world_station_max_residual_m']<5.e-5
 if phase=='season':assert len(q['510']['actual_native_root_soil']['actual_root_toes'])==6
PY
}
(
 flock -n 9 || { echo 'Shared native lane busy; no provisional Jac V3.2 author launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$source" "$out/source/author_first_life_capsules_bounded.py"
 printf '%s  %s\n' '1f54430198baf45c952db39cc1c35489342b4a799a98a72939c10d0ec2e23b8b' "$out/source/author_first_life_capsules_bounded.py" | sha256sum --strict -c -
 test ! -e "$target";test ! -e "${target%.blend}.author.json"
 trap 'date -u "+Jacaranda V3.2 AUTHOR lane released %FT%TZ"' EXIT
 date -u '+Jacaranda V3.2 AUTHOR lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/author_first_life_capsules_bounded.py" -- "$target" "$mh" "$ah" "$ih"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json"
 verify
 /usr/bin/python3 -B - "$target" "$mh" "$ah" "$ih" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==d and a['nbytes']==p.stat().st_size and a['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in a['status']
r=a['first_displayed_reproductive_crop_revision']
assert [r[k]for k in ('exact_supported_predecessor_master_sha256','exact_supported_predecessor_author_sha256','exact_supported_predecessor_neutral_proof_sha256')]==sys.argv[2:]
assert r['actual_native_capsule_pairs']==160 and r['original_prior_unshown_dry_crop_actors_zeroed']==118
assert r['all_existing_green_actor_actions_and_meshes_unchanged']and r['all_existing_later_dry_runs_exact']and r['all_native_flower_actor_actions_meshes_and_parents_unchanged']
assert r['all_existing_scene_actor_names_and_parent_bindings_preserved']and r['old_source_camera_and_clock_unchanged']
assert r['direct_bearing_axis_has_real_prior_flower_count']==157 and r['actual_later_native_world_matrix_max_difference']<3.e-6
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
