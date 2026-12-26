#!/bin/bash
# Future one independent native stock readback of actual successful
# root/combined author. Exact future output SHA required, no save/render.
set -euo pipefail
umask 077
test "$#" -eq 5
slug="$1";scope="$2";M="$3";A="$4";Z="$5"
case "$scope" in root|combined) ;;*)exit 64;;esac
for p in "$M" "$A" "$Z";do [[ "$p" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
case "$slug" in
 jac)
  d="$base/cerrado-jacaranda-study/v33-opaque-bed-root-crest-$scope-author-attempt1";stem="cerrado-jacaranda-native-v33-opaque-bed-root-crest-$scope-study"
  stock="$base/cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2/independent-stock-opaque-bed-attempt1/native-opaque-bed-reopen.json";R=1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60;;
 silk)
  d="$base/persian-silk-tree/v42-root-crest-$scope-author-attempt1";stem="persian-silk-tree-native-v42-root-crest-$scope-study"
  stock="$base/structural-realism/persian-v42-supported-emergence/actual-four-phase-native-audit.json";R=a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4;;
 *)exit 64;;
esac
master="$d/$stem.blend";author="$d/$stem.author.json";proof="$work/verified-root-crest-source-input/$slug-$scope-full-integer-proof.json"
src="$work/verify_native_root_crest_and_optional_upper_stock.py";prior="$work/author_native_root_safe_trunk_foot_cap.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$d/independent-stock-root-crest-$scope-attempt1";receipt="$out/native-root-crest-stock-reopen.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify(){
 for p in "$master" "$author" "$proof" "$stock" "$src" "$prior" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' "$M" "$master" "$A" "$author" "$Z" "$proof" "$R" "$stock" \
 'aec360693faaa2c0f8be2ce2b6ad8204cc58726307ddb145a52f7e2361cd198b' "$src" \
 '9d68099d6bfb012811df832c29264f3824b3dbf9aca2c4324b538bbfd357cd73' "$prior" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no root crest stock reopen';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m700 "$out";mkdir -m700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Root crest independent stock lane released %FT%TZ"' EXIT
 date -u '+Root crest independent stock lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$src" -- "$slug" "$scope" "$M" "$A" "$proof" "$Z" "$stock" "$R" "$receipt"
 } >"$out/reopen.log" 2>&1
 test -s "$receipt";verify
 /usr/bin/python3 -B - "$receipt" "$slug" "$scope" "$M" "$A" "$Z" <<'PY'
import json,sys
from pathlib import Path
r=json.loads(Path(sys.argv[1]).read_text());slug=sys.argv[2]
assert [r[k]for k in ('actual_author_scope','native_master_sha256','native_author_sha256','exact_complete_pure_input_proof_sha256')]==sys.argv[3:]
assert r['actual_native_wood_key_payloads_checked']==(31427 if slug=='jac'else 22731)
assert r['actual_all_other_wood_key_payloads_and_native_base_meshes_exact'] and r['actual_all_native_topology_and_absolute_shape_key_date_clocks_exact'] and r['actual_native_original_relative_soil_and_pressure_action_exact'] and r['actual_no_render_and_no_source_save']
assert r['actual_native_organ_parent_actors']==(9092 if slug=='jac'else 4607)
PY
 sha256sum "$receipt" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
