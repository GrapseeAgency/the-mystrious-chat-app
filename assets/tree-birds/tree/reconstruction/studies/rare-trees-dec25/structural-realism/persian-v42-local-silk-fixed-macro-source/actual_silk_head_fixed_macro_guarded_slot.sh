#!/bin/bash
# Exact one actual current V4.2 local silk macro camera-only ray check.
# No source edits, renders, hiding, or scope beyond one candidate.
set -euo pipefail
umask 077
test "$#" -eq 1
variant="$1";case "$variant" in 0|1|2|3|4|5) ;; *)exit 64;;esac
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/persian-silk-tree/v42-supported-emergence-clean-native-source"
stem=persian-silk-tree-native-v42-supported-emergence
master="$clean/$stem.blend";author="$clean/$stem.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
keys="$clean/independent-stock-v42-keys-attempt1/native-v42-keys-reopen.json"
young="$clean/independent-stock-v42-young-attempt1/native-v42-young-reopen.json"
emergence="$clean/independent-stock-v42-emergence-attempt1/native-v42-emergence-reopen.json"
season="$clean/independent-stock-v42-season-attempt1/native-v42-season-reopen.json"
census="$work/actual-floret-and-dry-wood-census-compact.json";pure="$work/actual-local-silk-extension-pure-witness.json";source="$work/actual_silk_head_fixed_macro_camera.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$clean/actual-silk-head-camera-v$variant-attempt1";plan="$out/actual-silk-macro-camera-plan.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$keys" "$young" "$emergence" "$season" "$census" "$pure" "$source" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57' "$master" \
 '191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8' "$author" \
 '41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4' "$identity" \
 '7abdc320cfe54e1a4f4d264fa09c15bed2d6bc5853a934d501c79d122d03a5a2' "$keys" \
 'e6f5b986256ef495ad3b582bda60890417b2e4293719cf83e8ceb0528801f715' "$young" \
 '49ec0be9fb68c655cc5a3e625d2f80ee81ad363f4f008a7208d14e62d8f9e627' "$emergence" \
 '2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3' "$season" \
 '39327b9bb2533348dc8bc77fcdd28a9fc78a7dfd0b22e21f47fd549085b39389' "$census" \
 'ffeaedcbf0d132ff7675161a0f17ae6c279b0fc7d2f22eb6c632b2364b2cf817' "$pure" \
 '830c819d71f2d0982201ec86b3fa526421d0aa6872feb19a5132a2cff3524e69' "$source" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no local silk camera planning launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Persian silk head fixed macro camera lane released %FT%TZ"' EXIT
 date -u '+Persian silk head fixed macro camera lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$source" -- "$variant" "$plan" "$census" "$pure"
 } >"$out/camera-plan.log" 2>&1
 test -s "$plan";verify
 /usr/bin/python3 -B - "$plan" "$variant" <<'PY'
from pathlib import Path
import json,sys
r=json.loads(Path(sys.argv[1]).read_text())
assert r['source_master_sha256']=='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57'
assert r['actual_variant']==int(sys.argv[2])and r['actual_source_frames']==[498,510,534]
assert r['camera']['resolution']==[768,768]and not r['camera']['dof']and r['no_source_actor_hidden_or_modified']
assert len(r['actual_fixed_direction_scene_ray_tests'])==3
if r['occlusion_review_required']:print('ACTUAL OCCLUSION REVIEW REQUIRED; no render authorized')
PY
 sha256sum "$plan"
) 9<>"$lock"
