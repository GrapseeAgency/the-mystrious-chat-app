#!/bin/bash
# One future exact clean provisional Jac V3.1 independent stock readback phase, no render/save.
# Actual V3.1 source hashes only after native audited author and clean readback.
set -euo pipefail
umask 077
test "$#" -eq 4
phase="$1";mh="$2";ah="$3";ih="$4"
rh=35bb3618ff67414ee7f360b8ef86c33091c00d2e18e4c8d7bcc401a98e860d7b
nh=92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b
case "$phase" in keys|young|emergence|season) ;; *) exit 64;;esac
for h in "$mh" "$ah" "$ih" "$rh" "$nh";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v31-supported-emergence-clean-native-source"
v31="$work"
master="$clean/cerrado-jacaranda-native-v31-supported-emergence.blend";author="${master%.blend}.author.json";proof="$clean/neutral-factory-ui-identity-proof.json"
recipe="$v31/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-receipt.json"
curves="$v31/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz"
arrays="$base/structural-realism/persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
prior="$base/cerrado-jacaranda-study/v3-structural-clean-native-source/cerrado-jacaranda-native-v3-living-junctions.author.json"
audit="$work/verify_jac_v31_independent_stock.py"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$clean/independent-stock-v31-$phase-attempt1"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$proof" "$recipe" "$curves" "$arrays" "$prior" "$audit" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' "$mh" "$master" "$ah" "$author" "$ih" "$proof" "$rh" "$recipe" "$nh" "$curves" \
 '1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849' "$arrays" \
 '965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220' "$prior" \
 '8ce820fa8cc053e973bddb6b4ae26be7adab35e0e3f3b20c8be0f0a1158c30eb' "$audit" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no Jac V3.1 readback launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -ge 805306368
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Jacaranda V3.1 independent reopen lane released %FT%TZ"' EXIT
 date -u '+Jacaranda V3.1 independent reopen lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$audit" -- "$phase" "$out/native-v31-$phase-reopen.json" "$mh" "$ah" "$ih" "$recipe" "$rh" "$nh" "$arrays" "$prior"
 } >"$out/reopen.log" 2>&1
 test -s "$out/native-v31-$phase-reopen.json"
 verify
 /usr/bin/python3 -B - "$out/native-v31-$phase-reopen.json" "$phase" "$mh" "$ah" "$ih" <<'PY'
from pathlib import Path
import json,sys
r=json.loads(Path(sys.argv[1]).read_text());phase=sys.argv[2]
assert r['phase']==phase and r['native_stock']=='4.3.2'
assert [r[x]for x in ('native_master_sha256','native_author_sha256','neutral_identity_sha256')]==sys.argv[3:]
assert r['native_wood_axes']==802 and r['original_absolute_wood_key_count']==31427 and r['actual_new_transform_axes']==795 and r['actual_native_organ_parents']==9092 and r['source_object_count']==9914
assert r['camera_native_action_sha256']=='b453ee755c3f10fee1b7e2466aeb6d9c606587a8d092da0f00fe2faf05ce4f6b'
if phase=='keys':
 assert r['actual_all_31427_reopened_stored_wood_key_payloads_byte_equal']and r['actual_transform_action_knots']==84161 and r['actual_premature_visibility_gate_count']==1355
else:
 dates={'young':['1','30','175','350','352.5'],'emergence':['380','401','421','450','474'],'season':['510','594','702','774','822']}[phase]
 q=r['actual_reopened_native_pose_checks'];assert set(q)==set(dates)
 for f,v in q.items():
  assert v['actual_supported_wood_max_gap_m']<(.0015 if '.'in f else .001)
  assert v['actual_organ_world_station_max_residual_m']<5.e-5
  assert v['actual_hidden_wood_zero_size_source_fcurve_count']+v['visible_wood_axes']==802
  assert v['actual_hidden_organ_zero_size_source_fcurve_count']+v['actual_visible_zero_size_organ_count']+v['actual_nonzero_organ_world_support_count']==9092
 if phase=='season':assert len(q['510']['actual_native_root_soil']['actual_root_toes'])==6
PY
 sha256sum "$master" "$author" "$out/native-v31-$phase-reopen.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
