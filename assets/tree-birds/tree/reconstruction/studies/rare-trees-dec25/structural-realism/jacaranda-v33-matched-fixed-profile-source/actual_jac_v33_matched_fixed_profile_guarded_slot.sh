#!/bin/bash
# One exact stock-verified Jac V3.3 candidate shared fixed camera-only check.
set -euo pipefail
umask 077
test "$#" -eq 2
shot="$1";old_sha="$2";case "$shot" in first-decline|second-decline|first-crop) ;; *)exit 64;;esac
[[ "$old_sha" =~ ^[0-9a-f]{64}$ ]]
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source";stem=cerrado-jacaranda-native-v33-supported-gradual-decline-efficient
master="$clean/$stem.blend";author="$clean/$stem.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
stock="$clean/independent-stock-v33-leaf-wood-attempt1/native-v33-leaf-wood-reopen.json"
old="$base/cerrado-jacaranda-study/v32-first-life-capsule-clean-native-source/actual-fixed-profile-$shot-attempt1/actual-fixed-profile-plan.json"
source="$work/actual_jac_v33_matched_fixed_profile_camera.py"
helper="$base/structural-realism/jacaranda-v33-gradual-leaf-decline/fixed_leaf_decline_camera.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$clean/actual-matched-fixed-profile-$shot-attempt1";plan="$out/actual-matched-fixed-profile-plan.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$stock" "$old" "$source" "$helper" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369' "$master" \
 'cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f' "$author" \
 'e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85' "$identity" \
 'e11b78772eca8fa5cf9123976f39f13835081a813890284ad5b38026d1beb03e' "$stock" \
 "$old_sha" "$old" \
 '8e0c9f31851291adf4894c5e3bf2f9a2600cc3b353e1d5e80d670a1ca546d76e' "$source" \
 '5d38d54242ce37b6f233713a71ae6b9cdbc541ae52aafffc3536218e7e91e420' "$helper" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no V33 matched camera plan';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Jac V3.3 matched camera lane released %FT%TZ"' EXIT
 date -u '+Jac V3.3 matched camera lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$source" -- "$shot" "$plan" "$old" "$old_sha" "$helper"
 } >"$out/camera-plan.log" 2>&1
 test -s "$plan";verify
 /usr/bin/python3 -B - "$plan" "$old" "$shot" "$old_sha" <<'PY'
from pathlib import Path
import json,sys
r=json.loads(Path(sys.argv[1]).read_text());old=json.loads(Path(sys.argv[2]).read_text())
assert r['shot']==sys.argv[3]and r['actual_baseline_fixed_camera_plan_sha256']==sys.argv[4] and r['fixed_camera']==old['fixed_camera']
assert r['native_source_sha256']=='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369'
assert r['actual_native_stock_leaf_wood_sha256']=='e11b78772eca8fa5cf9123976f39f13835081a813890284ad5b38026d1beb03e'
assert len(r['source_dates'])==3 and r['original_source_camera_preserved']
if r['common_wider_camera_review_required']:print('COMMON V32/V33 WIDER FRAME REVIEW REQUIRED; matched rendering held')
PY
 sha256sum "$plan"
) 9<>"$lock"
