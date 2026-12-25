#!/bin/bash
# Future exact actual V3.2 bounded native whole-tree fixed camera plan only.
set -euo pipefail
umask 077
test "$#" -eq 3
shot="$1";leaf_sha="$2";crop_sha="$3"
case "$shot" in first-decline|second-decline|first-crop) ;; *)exit 64;;esac
[[ "$leaf_sha" =~ ^[0-9a-f]{64}$ && "$crop_sha" =~ ^[0-9a-f]{64}$ ]]
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v32-first-life-capsule-clean-native-source";stem=cerrado-jacaranda-native-v32-first-life-capsules
master="$clean/$stem.blend";author="$clean/$stem.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
leaf="$clean/independent-stock-v32-leaf-wood-attempt1/native-v32-leaf-wood-reopen.json"
crop="$clean/independent-stock-v32-crop-attempt1/native-v32-crop-reopen.json"
source="$work/actual_jac_v32_bounded_fixed_profile_camera.py"
helper="$base/structural-realism/jacaranda-v33-gradual-leaf-decline/fixed_leaf_decline_camera.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$clean/actual-fixed-profile-$shot-attempt1";plan="$out/actual-fixed-profile-plan.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$leaf" "$crop" "$source" "$helper" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d' "$master" \
 '5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b' "$author" \
 '3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658' "$identity" \
 "$leaf_sha" "$leaf" "$crop_sha" "$crop" \
 '3bfe5fe62507179ef88045269b47bca78ea43f6718b9e1ca3a014c929c8711a5' "$source" \
 '5d38d54242ce37b6f233713a71ae6b9cdbc541ae52aafffc3536218e7e91e420' "$helper" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no Jac V3.2 fixed profile plan';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Jac V3.2 fixed camera plan lane released %FT%TZ"' EXIT
 date -u '+Jac V3.2 fixed camera plan lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$source" -- "$shot" "$plan" "$leaf_sha" "$crop_sha" "$helper"
 } >"$out/camera-plan.log" 2>&1
 test -s "$plan";verify
 /usr/bin/python3 -B - "$plan" "$shot" "$leaf_sha" "$crop_sha" <<'PY'
from pathlib import Path
import json,sys
r=json.loads(Path(sys.argv[1]).read_text())
assert r['shot']==sys.argv[2] and r['actual_stock_leaf_wood_sha256']==sys.argv[3] and r['actual_stock_crop_sha256']==sys.argv[4]
assert r['native_source_sha256']=='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
assert len(r['source_dates'])==3 and r['actual_common_whole_plant_bbox_with_margin']and r['no_original_native_scene_camera_modified_or_saved']
assert r['fixed_camera']['portrait_dimensions']==[360,612]
PY
 sha256sum "$plan"
) 9<>"$lock"
