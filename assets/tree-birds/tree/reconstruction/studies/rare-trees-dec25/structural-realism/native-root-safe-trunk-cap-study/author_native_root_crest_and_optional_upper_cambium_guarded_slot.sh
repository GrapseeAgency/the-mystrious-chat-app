#!/bin/bash
# Future exact root crest or combined upper native author; one root-approved slot.
# Existing local source and pure all-840 proof are immutable. Jac requires
# previously completed actual opaque-bed native readback; no fallback.
set -euo pipefail
umask 077
test "$#" -eq 4
slug="$1";R="$2";scope="$3";Z="$4";[[ "$R" =~ ^[0-9a-f]{64}$ && "$Z" =~ ^[0-9a-f]{64}$ ]]
case "$scope" in root|combined) ;;*)exit 64;;esac
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)";base="$(cd -- "$work/../.." && pwd -P)";shared="$(dirname -- "$base")"
common="$base/structural-realism/persian-jacaranda-reviewed-v4-v3"
bedfolder="$base/structural-realism/jacaranda-v33-opaque-continued-bed-study"
case "$slug" in
 silk)
  species="$base/persian-silk-tree";old="$species/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.blend";M=032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57;A=191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8;I=41fef16d6dcd3391376747aeb4378321ad3041c190cce79998bd649315c0a0f4
  master="$old";NM="$M";NA="$A";bed="$bedfolder/persian-v42-actual-bed-and-camera-limit-proof.json";B=a335d2461e0a060a8f72e5bd348f851541b4e73762997a301e60624a353ad1ad
  p="$base/structural-realism/persian-v42-trunk-foot-cap-source-study";initial="$p/persian-v42-trunk-foot-cap-bulk-feasibility-not-passed.json";final="$p/persian-v42-trunk-foot-cap-actual-root-safe-corrected-interval-proof.json"
  P0=5d52654b5488345defd0e1409e6b07135292ecb72b54db3c354b33cefe45ed23;P1=bfc0e48ff8bb2e0c1c4201c78eec4d6b72c49653e64868736906643f728a2973
  patch="$work/persian-v42-root-safe-trunk-cap-readable-patch.json";J=36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666
  array="$common/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz";Q=2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a
  stock="$base/structural-realism/persian-v42-supported-emergence/actual-four-phase-native-audit.json";test "$R" = a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4
  out="$species/v42-root-crest-$scope-author-attempt1";stem="persian-silk-tree-native-v42-root-crest-$scope-study";;
 jac)
  species="$base/cerrado-jacaranda-study";old="$species/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend";M=78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369;A=cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f;I=e6b1ae41a5511a1fafea5f6e7497a782f92fd452719c91d265d4080e91d99a85
  g="$species/v33-opaque-continued-bed-rna-v2-author-attempt2";master="$g/cerrado-jacaranda-native-v33-opaque-continued-bed-study.blend";NM=8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f;NA=132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf
  bed="$bedfolder/jacaranda-v33-actual-opaque-bed-candidate-proof.json";B=b8388435440b8b2c5b025e81e127f0351c15d475e3619fd66ced60408387eac4
  p="$base/structural-realism/jacaranda-v33-trunk-foot-cap-source-study";initial="$p/jacaranda-v33-trunk-foot-cap-actual-root-safe-proof.json";final="$initial"
  P0=6d06c859beeb40767707b8232be375e6bc92ac951a2ae60c7d4074386ae5015f;P1="$P0"
  patch="$work/jacaranda-v33-root-safe-trunk-cap-readable-patch.json";J=4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c
  array="$common/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz";Q=1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849
  stock="$g/independent-stock-opaque-bed-attempt1/native-opaque-bed-reopen.json"
  out="$species/v33-opaque-bed-root-crest-$scope-author-attempt1";stem="cerrado-jacaranda-native-v33-opaque-bed-root-crest-$scope-study";;
 *)exit 64;;
esac
old_author="${old%.blend}.author.json";identity="$(dirname -- "$old")/neutral-factory-ui-identity-proof.json";author="${master%.blend}.author.json"
prior="$work/author_native_root_safe_trunk_foot_cap.py";src="$work/author_native_root_crest_and_optional_upper_cambium.py";target="$out/$stem.blend"
seal="$work/seal_actual_root_upper_integer_proof.py";proof="$work/verified-root-crest-source-input/$slug-$scope-full-integer-proof.json"
ah="$bedfolder/author_jac_v33_opaque_continued_bed_study_rna_v2.py";sh="$base/structural-realism/jacaranda-v32-first-real-crop/verify_jac_v32_independent_stock.py"
guard="$base/no_network_official_blender_432_exec.py";binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
lock=/tmp/anuxeve-native.lock;test -f "$lock";test ! -L "$lock"
verify(){
 for p in "$old" "$old_author" "$identity" "$master" "$author" "$patch" "$initial" "$final" "$array" "$bed" "$stock" "$src" "$prior" "$seal" "$proof" "$ah" "$sh" "$guard" "$binary";do test -f "$p";test ! -L "$p";done
 printf '%s  %s\n' "$M" "$old" "$A" "$old_author" "$I" "$identity" "$NM" "$master" "$NA" "$author" "$J" "$patch" "$P0" "$initial" "$P1" "$final" "$Q" "$array" "$B" "$bed" "$R" "$stock" \
 '9d68099d6bfb012811df832c29264f3824b3dbf9aca2c4324b538bbfd357cd73' "$prior" \
 'd7ed2145e8e5e9a8787191021c929d61a7e68bc488b4368852be1e21dfe54bdc' "$src" \
 '685c935670a9bbcdc26f02af3664eacc39f1b3aab1712d9f7dff7592eb0c6156' "$seal" \
 "$Z" "$proof" \
 '05e4906f082cee31898b9f0b40cdae11fe5a863e851f5157140902ff16aa0a0b' "$ah" \
 'ef5d0910cfeca8982cf84284ac745290a3d12361d64c8163d80138d2d5105453' "$sh" \
 '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" \
 '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" |sha256sum --strict -c -
 cmp -s "$proof" <(/usr/bin/python3 -B "$seal" "$base" "$slug" "$scope")
}
(
 flock -n 9 || { echo 'Shared native lane busy; no root crest author';exit 75; }
 test ! -e "$out";test ! -L "$out"
 test "$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)" -ge 7340032
 test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
 verify
 mkdir -m700 "$out";mkdir -m700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
 trap 'date -u "+Root crest author lane released %FT%TZ"' EXIT
 date -u '+Root crest author lane acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 {
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" \
 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy \
 /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 \
 --python "$src" -- "$slug" "$target" "$old" "$old_author" "$identity" "$patch" "$initial" "$final" "$array" "$bed" "$stock" "$R" "$scope" "$proof" "$Z"
 } >"$out/native-author.log" 2>&1
 test -s "$target";test -s "${target%.blend}.author.json";verify
 /usr/bin/python3 -B - "$target" "$NM" "$NA" "$J" "$R" "$scope" "$Z" <<'PY'
from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1]);a=json.loads(p.with_suffix('.author.json').read_text())
with p.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert a['sha256']==h and a['nbytes']==p.stat().st_size
r=a['local_root_crest_and_optional_upper_cambial_study']
assert [r[k]for k in ('actual_parent_master_sha256','actual_parent_author_sha256','exact_root_foot_patch_sha256','exact_source_stock_receipt_sha256','actual_author_scope','exact_complete_pure_author_input_sha256')]==sys.argv[2:]
assert r['actual_modified_native_stored_key_count']>44 and r['actual_no_render'] and r['actual_all_native_wood_key_payloads_before_and_after'] in (22731,31427)
assert r['actual_original_base_meshes_and_native_topology_exact']and r['actual_original_shape_clocks_and_actor_refs_exact']and r['actual_original_relative_soil_key_and_pressure_action_exact']
PY
 sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256";cat "$out/EXACT_OUTPUTS.sha256"
) 9<>"$lock"
