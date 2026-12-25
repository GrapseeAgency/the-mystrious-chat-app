#!/bin/bash
# Exact actual provisional Jac V3.2 independent stock phase only.
# Two separate bounded phases: leaf-wood and crop. No render/save/retry.
set -euo pipefail
umask 077
test "$#" -eq 1
phase="$1";case "$phase" in leaf-wood|crop) ;; *) exit 64;;esac
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v32-first-life-capsule-clean-native-source"
stem=cerrado-jacaranda-native-v32-first-life-capsules
master="$clean/$stem.blend";author="$clean/$stem.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
old="$base/cerrado-jacaranda-study/v31-supported-emergence-clean-native-source"
keys="$old/independent-stock-v31-keys-attempt1/native-v31-keys-reopen.json"
young="$old/independent-stock-v31-young-attempt1/native-v31-young-reopen.json"
emergence="$old/independent-stock-v31-emergence-attempt1/native-v31-emergence-reopen.json"
season="$old/independent-stock-v31-season-attempt1/native-v31-season-reopen.json"
source="$work/verify_jac_v32_independent_stock.py";witness="$work/actual-v31-v32-native-source-crop-leaf-equality.json"
array="$base/structural-realism/persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
forecast="$base/structural-realism/jacaranda-v33-gradual-leaf-decline/actual-supported-v33-leaf-forecast-witness.json"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender";guard="$base/no_network_official_blender_432_exec.py"
out="$clean/independent-stock-v32-$phase-attempt1";receipt="$out/native-v32-$phase-reopen.json"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$keys" "$young" "$emergence" "$season" "$source" "$witness" "$array" "$forecast" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d' "$master" \
 '5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b' "$author" \
 '3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658' "$identity" \
 '558b30fe96707106ce4e7ed448a3c42edd592dfbe5973a4ca0ff2bebdf0cef04' "$keys" \
 '9356ff6c2fc4864a70c858db860ede7e6172399b42662119bc62cdc12ff75932' "$young" \
 'a9cfa7f7f712b44c8127719d2ee353b9a4eeb562556b42db7081d03335990bde' "$emergence" \
 '6c55cf7603c9bc79021be485f017a2647e2eff02a0e5e0e212233e35d4d1926d' "$season" \
 'ef5d0910cfeca8982cf84284ac745290a3d12361d64c8163d80138d2d5105453' "$source" \
 '3a28609bf75d76db4e612e9d659b2786311834cc45dcb1d2288f3b84bf368d0e' "$witness" \
 '1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849' "$array" \
 'f9b73e3c1ec4d48ad12d08fa598b48419ccaea02c6f5a6fd8017cf095a21584d' "$forecast" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no new Jac V3.2 stock phase';exit 75;}
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Jac V3.2 independent stock lane released %FT%TZ"' EXIT
 date -u '+Jac V3.2 independent stock lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$source" -- "$phase" "$receipt" "$witness" "$array" "$forecast"
 } >"$out/reopen.log" 2>&1
 test -s "$receipt";verify
 /usr/bin/python3 -B - "$receipt" "$phase" <<'PY'
import json,sys
from pathlib import Path
r=json.loads(Path(sys.argv[1]).read_text());assert r['phase']==sys.argv[2]and r['native_master_sha256']=='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
assert r['native_author_sha256']=='5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b'and r['neutral_identity_sha256']=='3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658'
assert r['actual_native_scene_objects']==9914 and r['native_stock']=='4.3.2'
if r['phase']=='leaf-wood':
 assert r['actual_native_original_wood_absolute_key_payloads_byte_equal_count']==31427 and r['actual_native_leaf_actor_count']==6128 and r['actual_existing_parent_aware_v33_forecast_input_exact']
else:
 assert r['actual_native_capsule_pairs']==160 and r['actual_native_flower_actors']==2644 and r['actual_prior_unshown_dry_crop_actor_count_hidden_and_zero']==118
 assert set(r['actual_native_crop_pose_checks'])=={'451','510','594','774','822'}and r['all_new_current_crop_actions_match_actual_pure_source_audit']
PY
 sha256sum "$receipt" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
