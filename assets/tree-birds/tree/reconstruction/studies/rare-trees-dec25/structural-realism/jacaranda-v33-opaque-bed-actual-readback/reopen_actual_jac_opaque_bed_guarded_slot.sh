#!/bin/bash
# Future sole root-reviewed read-only native Jacaranda opaque-bed stock slot.
# Exact actual raw local master and receipts, no source writes/render.
set -euo pipefail
umask 077
test "$#" -eq 0
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
old="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source"
prior="$old/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend";old_author="${prior%.blend}.author.json";identity="$old/neutral-factory-ui-identity-proof.json"
stock="$old/independent-stock-v33-leaf-wood-attempt1/native-v33-leaf-wood-reopen.json"
fixed="$old/actual-matched-fixed-profile-first-decline-attempt1/actual-matched-fixed-profile-plan.json"
pure="$base/cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-author-attempt2/independent-pure-native-trajectory-attempt2/actual-native-v33-trajectory-proof.json"
bed="$base/structural-realism/jacaranda-v33-opaque-continued-bed-study"
proof="$bed/jacaranda-v33-actual-opaque-bed-candidate-proof.json";kernel="$bed/opaque_continued_bed_kernel.py"
ah="$bed/author_jac_v33_opaque_continued_bed_study_rna_v2.py";sh="$base/structural-realism/jacaranda-v32-first-real-crop/verify_jac_v32_independent_stock.py"
local="$base/cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2"
master="$local/cerrado-jacaranda-native-v33-opaque-continued-bed-study.blend";author="${master%.blend}.author.json"
src="$work/verify_actual_jac_opaque_bed_stock.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$local/independent-stock-opaque-bed-attempt1";receipt="$out/native-opaque-bed-reopen.json"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify() {
 for p in "$prior" "$old_author" "$identity" "$stock" "$fixed" "$pure" "$proof" "$kernel" "$ah" "$sh" "$master" "$author" "$src" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' \
 '78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369' "$prior" \
 'cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f' "$old_author" \
 'e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85' "$identity" \
 'e11b78772eca8fa5cf9123976f39f13835081a813890284ad5b38026d1beb03e' "$stock" \
 'f98517f3c2ec68f1035cae77b42eec41c2dce755cbc6ffd939d61a89e567b981' "$fixed" \
 '4cb3eccdebafd449a58d97488a0f78b4c1d695f491ed0c3f10711bb5c8ca0f35' "$pure" \
 'b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4' "$proof" \
 '1356b46e9c5c16e626597416cba23632ad068fe4fe7eb33a91ea9a92af449798' "$kernel" \
 '05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b' "$ah" \
 'ef5d0910cfeca8982cf84284ac745290a3d12361d64c8163d80138d2d5105453' "$sh" \
 '8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f' "$master" \
 '132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf' "$author" \
 '8f561849a9b86e2237310c6999b867d43959de07ede51d9c31f93b7cdeb4a86f' "$src" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Shared native lane busy; no Jacaranda opaque bed native reopen';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Jac opaque bed native readback lane released %FT%TZ"' EXIT
 date -u '+Jac opaque bed native readback lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$src" -- "$receipt" "$prior" "$old_author" "$identity" "$stock" "$pure" "$proof" "$kernel" "$ah" "$sh"
 } >"$out/reopen.log" 2>&1
 test -s "$receipt";verify
 /usr/bin/python3 -B - "$receipt" <<'PY'
import json,sys
from pathlib import Path
r=json.loads(Path(sys.argv[1]).read_text())
assert r['native_master_sha256']=='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f'
assert r['native_author_sha256']=='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf'
assert r['native_stock']=='4.3.2' and r['actual_native_scene_objects']==9915 and r['actual_native_wood_absolute_payload_count']==31427
assert r['actual_native_actor_counts']=={'wood':802,'leaf':6128,'flower':2644,'fruit':320}
q=r['actual_native_ground_geometry_and_material_proof'];assert q['actual_annulus_mesh_and_both_native_seams_exact']and q['actual_original_5_key_pressure_all_840_values_exact']
assert len(q['actual_f474_nine_forward_evaluated_triangle_bvh_hits'])==9 and r['actual_no_source_save_and_no_render']
PY
 sha256sum "$receipt" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
