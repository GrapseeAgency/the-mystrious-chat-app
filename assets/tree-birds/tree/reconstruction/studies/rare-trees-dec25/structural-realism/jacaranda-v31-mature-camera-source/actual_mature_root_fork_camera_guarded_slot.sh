#!/bin/bash
# Future single separately root-authorized actual Jac V3.1 mature camera-only plan.
# No render, source save, native camera replacement or hidden scenery.
set -euo pipefail
umask 077
test "$#" -eq 5
shot="$1";kh="$2";yh="$3";eh="$4";sh="$5"
case "$shot" in root-overview|root-bark|major-union-matched) ;; *) exit 64;;esac
for h in "$kh" "$yh" "$eh" "$sh";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
test "$kh" = 558b30fe96707106ce4e7ed448a3c42edd592dfbe5973a4ca0ff2bebdf0cef04
test "$yh" = 9356ff6c2fc4864a70c858db860ede7e6172399b42662119bc62cdc12ff75932
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v31-supported-emergence-clean-native-source"
master="$clean/cerrado-jacaranda-native-v31-supported-emergence.blend";author="${master%.blend}.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
keys="$clean/independent-stock-v31-keys-attempt1/native-v31-keys-reopen.json";young="$clean/independent-stock-v31-young-attempt1/native-v31-young-reopen.json"
emergence="$clean/independent-stock-v31-emergence-attempt1/native-v31-emergence-reopen.json";season="$clean/independent-stock-v31-season-attempt1/native-v31-season-reopen.json"
source="$work/actual_mature_root_fork_camera.py";guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$clean/camera-plan-$shot-attempt1";lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$keys" "$young" "$emergence" "$season" "$source" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb' "$master" \
 'f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e' "$author" \
 '3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb' "$identity" \
 "$kh" "$keys" "$yh" "$young" "$eh" "$emergence" "$sh" "$season" \
 'dc1c7d90e3612947388f2caaaa70e66492cf0f0d4afb9b43f0c61bd59ae84d92' "$source" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no Jac V3.1 mature camera plan launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -ge 805306368
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Jac V3.1 mature camera-only plan lane released %FT%TZ"' EXIT
 date -u '+Jac V3.1 mature camera-only plan lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$source" -- "$shot" "$out/actual-camera-plan.json" "$kh" "$yh" "$eh" "$sh"
 } >"$out/camera-plan.log" 2>&1
 test -s "$out/actual-camera-plan.json";verify
 /usr/bin/python3 -B - "$out/actual-camera-plan.json" "$shot" "$kh" "$yh" "$eh" "$sh" <<'PY'
from pathlib import Path
import json,sys
q=json.loads(Path(sys.argv[1]).read_text());shot=sys.argv[2]
assert q['shot_id']==shot and q['source_master_sha256']=='1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb'
assert q['required_independent_reopen_receipts']==dict(zip(('keys','young','emergence','season'),sys.argv[3:]))
assert q['camera']['resolution']==[768,768] and q['camera']['dof']is False
if shot=='major-union-matched':
 assert q['source_frames']==[510,774] and q['parent_axis_id']==0 and q['child_axis_id']==7
 assert len(q['actual_native_ring_witnesses'])==len(q['actual_common_scene_ray_tests'])==2
 assert len(q['actual_candidate_side_ray_counts'])==4
else:assert q['source_frames']==[510]
PY
 sha256sum "$out/actual-camera-plan.json"
) 9<>"$lock"
