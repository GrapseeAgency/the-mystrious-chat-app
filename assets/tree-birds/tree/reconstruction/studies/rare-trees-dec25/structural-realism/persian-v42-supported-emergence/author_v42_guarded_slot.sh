#!/bin/bash
# One separately authorized Persian V4.2 AUTHOR-only native slot.
# Exact V4.1 pure inputs retained; corrected native adult audit, old failure intact.
set -euo pipefail
umask 077
test "$#" -eq 0
recipe_sha=e6a4b0db2021fee9e9291816ffcadd5b3eeeb01eabaa6ef6eb9f77511e3648a2
curve_sha=8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
prior="$base/persian-silk-tree/v4-structural-clean-native-source"
master="$prior/persian-silk-tree-native-v4-living-junctions.blend"
author="${master%.blend}.author.json"
proof="$prior/neutral-factory-ui-identity-proof.json"
keys="$prior/independent-stock-v4-keys-attempt1/native-v4-keys-reopen.json"
source="$work/author_supported_emergence_audited.py";v41="$base/structural-realism/persian-v41-supported-emergence";pure="$v41/pure_supported_emergence.py"
failed_log="$base/persian-silk-tree/v41-supported-emergence-author-attempt1/native-author.log"
original_author="$v41/author_supported_emergence.py"
recipe="$v41/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-receipt.json"
curves="$v41/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz"
arrays="$base/structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$base/persian-silk-tree/v42-supported-emergence-author-attempt1"
target="$out/persian-silk-tree-native-v42-supported-emergence.blend"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$proof" "$keys" "$source" "$pure" "$failed_log" "$original_author" "$recipe" "$curves" "$arrays" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 'bc5db4765cee193f3cbcd136cdce977d9c70efa31a1890c18152826da1339a28' "$master" \
 '0a3e26294e3e515e4f386295730d66b7a4dd160e7cdacc31755472db6c856dbe' "$author" \
 '42974c94ad8272a34ee4781075536c3d73300e3d3f2dfed4ebb2ca7fd4565f2b' "$proof" \
 '8eee0f10a5286fba7bb975a2df1a293a7a2e52bd45478bfb07d63152cbe804d1' "$keys" \
 '12aaa7cef69075598a43ef11da070f17986ee6a3aa89510e0189de86be77e518' "$source" \
 '8bbb035f4c1185e6483649436643c65f6e41c13a88558d34d581ac685bcb0eb9' "$pure" \
 '6ef7208e9ca974478d2996c69f080b0ca9abf420d487b06cb223a13ecad431f3' "$failed_log" \
 '0eab5ecbf2004615235ae9d4c6ec62439dcd05ccc6734f0f35f89c4a3b7209bb' "$original_author" \
 "$recipe_sha" "$recipe" "$curve_sha" "$curves" \
 '2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a' "$arrays" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no V4.2 author launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$source" "$out/source/author_supported_emergence_audited.py"
 printf '%s  %s\n' '12aaa7cef69075598a43ef11da070f17986ee6a3aa89510e0189de86be77e518' "$out/source/author_supported_emergence_audited.py" | sha256sum --strict -c -
 test ! -e "$target";test ! -e "${target%.blend}.author.json"
 trap 'date -u "+Persian V4.2 AUTHOR lane released %FT%TZ"' EXIT
 date -u '+Persian V4.2 AUTHOR lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$out/source/author_supported_emergence_audited.py" -- "$target" "$recipe" "$recipe_sha" "$curve_sha" "$arrays"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json"
 verify
 /usr/bin/python3 -B - "$target" "$recipe_sha" "$curve_sha" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==d and a['nbytes']==p.stat().st_size
r=a['supported_juvenile_emergence_revision']
assert r['exact_prior_v4_master_sha256']=='bc5db4765cee193f3cbcd136cdce977d9c70efa31a1890c18152826da1339a28'
assert r['exact_pure_precompute_receipt_sha256']==sys.argv[2] and r['exact_transform_archive_sha256']==sys.argv[3]
assert r['all_existing_native_absolute_wood_key_payloads_byte_identical_count']==22731
assert r['native_actual_support_binding_corrections']==569 and r['native_actual_wood_action_knots']==51131
assert r['actual_organ_native_parent_bindings']==4607 and r['actual_premature_organ_visibility_gate_corrections']==518
assert r['maximum_actual_adult_world_matrix_difference']<3.e-6 and r['maximum_actual_adult_visible_depsgraph_matrix_difference']<3.e-6 and r['maximum_actual_adult_forced_hidden_depsgraph_matrix_difference']<3.e-6
assert set(r['actual_adult_native_action_and_depsgraph_witnesses'])=={'451','534','738'}
assert all(v['matched_all_native_action_world_rows']==5183 and v['matched_forced_hidden_native_rows']>0 for v in r['actual_adult_native_action_and_depsgraph_witnesses'].values())
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
