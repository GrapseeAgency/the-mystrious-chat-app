#!/bin/bash
# Persian V4: one separately authorized official Blender native AUTHOR-only slot.
# The full key precompute already completed; never rerun it here.
set -euo pipefail
umask 077
test "$#" -eq 0
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)"
shared="$(dirname -- "$base")"
prior="$base/persian-silk-tree/v3-1-clean-native-source"
parent="$prior/persian-silk-tree-native-v3-1-living-crown.blend"
proof="$prior/neutral-factory-ui-identity-proof.json"
reopen="$prior/independent-stock-reopen-v1/native-reopen.json"
taper="$prior/independent-stock-reopen-v1/actual-live-taper-and-bed.json"
pre="$work/persian-v4-offline-precompute-attempt1"
receipt="$pre/structural-precompute-receipt.json"
arrays="$pre/corrected-native-ring-arrays.npz"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
receipt_sha='820a36b788efb42574314b1ffb2bdcd46238b3643cdbbfa0e1be98dd165842b4'
out="$base/persian-silk-tree/v4-structural-native-author-attempt1"
target="$out/persian-silk-tree-native-v4-living-junctions.blend"
verify_pins() {
 for p in "$parent" "${parent%.blend}.author.json" "$proof" "$reopen" "$taper" \
  "$work/living_structural_axes.py" "$work/precompute_structural_native_keys.py" \
  "$work/author_structural_continuity.py" "$work/actual-source-date-geometry-witness.json" \
  "$work/source-manifest.json" "$base/neutral_factory_ui.py" "$receipt" "$arrays" "$guard" "$binary"; do
  test -f "$p"; test ! -L "$p"
 done
 test "$(stat -c %s -- "$arrays")" -eq 19016638
 printf '%s  %s\n' \
 '846b6d42d5de0778e64668da617f6cc09e4498b41cd52569b291b74d638e3dd3' "$parent" \
 'cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583' "${parent%.blend}.author.json" \
 'b171f75cbf4094c015bda3b2b47139631f88f1f3e299ab8493bb2132366188a1' "$proof" \
 'dd10cc5eca36ecdd421842f5115d4e28e8098b2a20d929e907eaf9db3976c55b' "$reopen" \
 'd895deaa7026584710fe01fb6870b691f2cfdd5e5afdfbdf508e0b792faec877' "$taper" \
 '3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4' "$work/living_structural_axes.py" \
 '965546af651742578d04ab961487610c73cff12812420c67bb39b2947166da4a' "$work/precompute_structural_native_keys.py" \
 '7cf5d5c7e9eda25c99c6eb28f362ad9c9ff9a72fd5dc48f4d089aa0309b3a83b' "$work/author_structural_continuity.py" \
 'c6503cc385369d5ba97ce81e11aee5a133715e5f2cab61f1cb1ed3de61048075' "$work/actual-source-date-geometry-witness.json" \
 '674656d952762c4771a8c62a062d6b34b37866b6cec70b989d4280ceb8c85b4e' "$work/source-manifest.json" \
 '61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d' "$base/neutral_factory_ui.py" \
 "$receipt_sha" "$receipt" \
 '2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a' "$arrays" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
}
(
 flock -n 9 || { echo 'Persian V4: shared native lane busy before any output'; exit 75; }
 test ! -e "$out"; test ! -L "$out"
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 verify_pins
 mkdir -m 700 "$out"
 mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
 cp -- "$work/author_structural_continuity.py" "$work/living_structural_axes.py" "$out/source/"
 printf '%s  %s\n' \
 '7cf5d5c7e9eda25c99c6eb28f362ad9c9ff9a72fd5dc48f4d089aa0309b3a83b' "$out/source/author_structural_continuity.py" \
 '3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4' "$out/source/living_structural_axes.py" | sha256sum --strict -c -
 test ! -e "$target"; test ! -e "${target%.blend}.author.json"
 trap 'date -u "+Persian V4 author slot released %FT%TZ"' EXIT
 date -u '+Persian V4 native AUTHOR-only slot acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n 8 /usr/bin/env -i \
 PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" \
 BLENDER_USER_CONFIG="$out/config" OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$parent" --threads 4 \
 --python-exit-code 17 --python "$out/source/author_structural_continuity.py" -- persian-silk-tree "$target" "$receipt" "$receipt_sha"
 } >"$out/native-author.log" 2>&1
 test -s "$target"; test -s "${target%.blend}.author.json"
 verify_pins
 /usr/bin/python3 -B - "$target" "$receipt_sha" <<'PY'
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1])
with p.open('rb') as f: dig=hashlib.file_digest(f,'sha256').hexdigest()
r=json.loads(p.with_suffix('.author.json').read_text())
assert r['master']==p.name and r['sha256']==dig and r['nbytes']==p.stat().st_size
assert r['species']=='Albizia julibrissin Durazz.'
v=r['structural_living_junction_revision']
assert v['exact_prior_native_master_sha256']=='846b6d42d5de0778e64668da617f6cc09e4498b41cd52569b291b74d638e3dd3'
assert v['exact_prior_native_author_sha256']=='cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583'
assert v['exact_offline_full_stored_key_precompute_receipt_sha256']==sys.argv[2]
assert v['exact_offline_corrected_array_archive_sha256']=='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a'
assert v['existing_wood_axes_retained']==576 and v['existing_absolute_key_blocks_structurally_corrected']==22731
assert v['existing_leaf_flower_and_fruit_actors_reseated']==4607
assert v['original_actor_identities_unchanged'] and v['all_existing_mesh_topology_counts_and_source_cameras_retained']
assert v['root_toes_with_actual_visible_middle_top']>=4 and v['root_toes_with_buried_distal_tip']>=5
assert v['authored_node_seat_max_key_residual_m']<2.5e-6 and v['maximum_supported_parent_seat_gap_m']<.035
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
 cat "$out/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
