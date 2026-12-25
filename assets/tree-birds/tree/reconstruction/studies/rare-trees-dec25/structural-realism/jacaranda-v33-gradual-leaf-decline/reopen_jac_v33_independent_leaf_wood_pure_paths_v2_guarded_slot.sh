#!/bin/bash
# Future direct stock native V3.3 exact leaf-wood readback, corrected independent pure proof path only.
# Dynamic actual output/identity/pure proof hashes after real verified author.
set -euo pipefail
umask 077
test "$#" -eq 4
M="$1";A="$2";I="$3";P="$4"
for h in "$M" "$A" "$I" "$P";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
clean="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source"
stem=cerrado-jacaranda-native-v33-supported-gradual-decline-efficient
master="$clean/$stem.blend";author="$clean/$stem.author.json";identity="$clean/neutral-factory-ui-identity-proof.json"
pure="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-author-attempt2/independent-pure-native-trajectory-attempt2/actual-native-v33-trajectory-proof.json"
source="$work/verify_jac_v33_independent_native_leaf_wood.py"
helper="$base/structural-realism/jacaranda-v32-first-real-crop/verify_jac_v32_independent_stock.py"
forecast="$work/actual-supported-v33-leaf-forecast-witness.json"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$clean/independent-stock-v33-leaf-wood-attempt1";receipt="$out/native-v33-leaf-wood-reopen.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$master" "$author" "$identity" "$pure" "$source" "$helper" "$forecast" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' "$M" "$master" "$A" "$author" "$I" "$identity" "$P" "$pure" \
 '089d02b0401cc3d3dc2bdbbf63b5bda3c6bdee4d8514036fffdc5f5469437c35' "$source" \
 'ef5d0910cfeca8982cf84284ac745290a3d12361d64c8163d80138d2d5105453' "$helper" \
 'f9b73e3c1ec4d48ad12d08fa598b48419ccaea02c6f5a6fd8017cf095a21584d' "$forecast" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no V3.3 stock readback launched';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Jac V3.3 actual leaf-wood stock lane released %FT%TZ"' EXIT
 date -u '+Jac V3.3 actual leaf-wood stock lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$source" -- "$receipt" "$M" "$A" "$I" "$pure" "$P" "$helper" "$forecast"
 } >"$out/reopen.log" 2>&1
 test -s "$receipt";verify
 /usr/bin/python3 -B - "$receipt" "$M" "$A" "$I" "$P" <<'PY'
import json,sys
from pathlib import Path
r=json.loads(Path(sys.argv[1]).read_text())
assert [r[k]for k in ('native_master_sha256','native_author_sha256','neutral_identity_sha256','actual_v33_pure_trajectory_sha256')]==sys.argv[2:]
assert r['native_stock']=='4.3.2'and r['actual_native_scene_objects']==9914
assert r['actual_native_original_wood_absolute_key_payloads_byte_equal_count']==31427 and r['actual_native_leaf_actors']==6128 and r['actual_native_shared_leaf_donors']==7
assert r['actual_native_owner_aware_all_forecast_selected_dates_passed'] and r['actual_native_candidate_source_inputs_and_written_trajectories_verified']
assert len(r['actual_native_owner_aware_decline_windows'])==2
PY
 sha256sum "$receipt" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
