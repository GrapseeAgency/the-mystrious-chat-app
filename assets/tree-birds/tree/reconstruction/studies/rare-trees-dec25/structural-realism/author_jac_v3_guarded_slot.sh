#!/bin/bash
# One future root-assigned provisional Jacaranda V3 structural AUTHOR-only.
# Supply actual full offline receipt and NPZ SHA only after guarded materialization and verification.
set -euo pipefail
umask 077
test "$#" -eq 2
receipt_sha="$1";array_sha="$2"
for h in "$receipt_sha" "$array_sha";do [[ "$h" =~ ^[0-9a-f]{64}$ ]];done
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
prior="$base/cerrado-jacaranda-study/v2-clean-native-source"
parent="$prior/cerrado-jacaranda-native-v2-dry-living-crown.blend"
proof="$prior/neutral-factory-ui-identity-proof.json"
reopen="$prior/independent-stock-reopen-v1/native-reopen.json"
taper="$prior/independent-stock-reopen-v1/actual-live-taper-and-bed.json"
pre="$work/jacaranda-v3-offline-precompute-attempt1"
receipt="$pre/structural-precompute-receipt.json";arrays="$pre/corrected-native-ring-arrays.npz"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
out="$base/cerrado-jacaranda-study/v3-structural-native-author-attempt1"
target="$out/cerrado-jacaranda-native-v3-living-junctions.blend"
lock=/tmp/anuxeve-native.lock
test -f "$lock";test ! -L "$lock"
verify_pins() {
 for p in "$parent" "${parent%.blend}.author.json" "$proof" "$reopen" "$taper" "$work/living_structural_axes.py" "$work/precompute_structural_native_keys.py" \
 "$work/author_structural_continuity.py" "$work/actual-source-date-geometry-witness.json" "$work/source-manifest.json" "$base/neutral_factory_ui.py" "$receipt" "$arrays" "$guard" "$binary";do
  test -f "$p";test ! -L "$p"
 done
 printf '%s  %s\n' \
 '99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7' "$parent" \
 '539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3' "${parent%.blend}.author.json" \
 'd13609d639b20ea4113fc0583e5069ec0b6f434259168ef423a1c5393a18c924' "$proof" \
 '3cade01935f8f150a3db804b770d493437197fb2f9d884ffb60f9e5efb880e5a' "$reopen" \
 '37956da7d582173bdee2207e7255f244396746df26655d876a2d17d2caed36e4' "$taper" \
 '3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4' "$work/living_structural_axes.py" \
 '965546af651742578d04ab961487610c73cff12812420c67bb39b2947166da4a' "$work/precompute_structural_native_keys.py" \
 '7cf5d5c7e9eda25c99c6eb28f362ad9c9ff9a72fd5dc48f4d089aa0309b3a83b' "$work/author_structural_continuity.py" \
 'c6503cc385369d5ba97ce81e11aee5a133715e5f2cab61f1cb1ed3de61048075' "$work/actual-source-date-geometry-witness.json" \
 '674656d952762c4771a8c62a062d6b34b37866b6cec70b989d4280ceb8c85b4e' "$work/source-manifest.json" \
 '61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d' "$base/neutral_factory_ui.py" \
 "$receipt_sha" "$receipt" "$array_sha" "$arrays" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
 /usr/bin/python3 -B - "$receipt" "$arrays" "$array_sha" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);a=Path(sys.argv[2]);r=json.loads(p.read_text())
assert r['slug']=='cerrado-jacaranda-study' and r['source_master_sha256']=='99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7'
assert r['source_author_sha256']=='539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3'
assert r['source_kernel_sha256']=='3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4'
assert r['precompute_script_sha256']=='965546af651742578d04ab961487610c73cff12812420c67bb39b2947166da4a'
assert r['array_archive_filename']==a.name and r['array_archive_sha256']==sys.argv[3] and r['array_archive_bytes']==a.stat().st_size
assert r['original_axes']==802 and r['original_stored_key_blocks']==31427 and len(r['axes'])==802
q=r['key_space_geometry_checks']
assert q['root_middle_exposed']>=4 and q['root_distal_buried']>=5 and q['maximum_parent_surface_gap_m']<.035
PY
}
(
 flock -n 9 || { echo 'Shared lane busy before Jacaranda V3 native author';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify_pins
 mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$work/author_structural_continuity.py" "$work/living_structural_axes.py" "$out/source/"
 printf '%s  %s\n' '7cf5d5c7e9eda25c99c6eb28f362ad9c9ff9a72fd5dc48f4d089aa0309b3a83b' "$out/source/author_structural_continuity.py" \
 '3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4' "$out/source/living_structural_axes.py" | sha256sum --strict -c -
 test ! -e "$target";test ! -e "${target%.blend}.author.json"
 trap 'date -u "+Jacaranda V3 provisional native AUTHOR slot released %FT%TZ"' EXIT
 date -u '+Jacaranda V3 provisional native AUTHOR slot acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$parent" --threads 4 --python-exit-code 17 \
 --python "$out/source/author_structural_continuity.py" -- cerrado-jacaranda-study "$target" "$receipt" "$receipt_sha"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json"
 verify_pins
 /usr/bin/python3 -B - "$target" "$receipt_sha" "$array_sha" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:d=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==d and a['nbytes']==p.stat().st_size
assert a['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in a['status']
v=a['structural_living_junction_revision']
assert v['exact_prior_native_master_sha256']=='99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7'
assert v['exact_offline_full_stored_key_precompute_receipt_sha256']==sys.argv[2] and v['exact_offline_corrected_array_archive_sha256']==sys.argv[3]
assert v['existing_wood_axes_retained']==802 and v['existing_absolute_key_blocks_structurally_corrected']==31427
assert v['existing_leaf_flower_and_fruit_actors_reseated']==9092 and v['authored_node_seat_max_key_residual_m']<2.5e-6
assert v['root_toes_with_actual_visible_middle_top']>=4 and v['root_toes_with_buried_distal_tip']>=5
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
