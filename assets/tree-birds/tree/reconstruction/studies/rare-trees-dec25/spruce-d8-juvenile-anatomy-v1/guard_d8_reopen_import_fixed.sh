#!/usr/bin/env bash
# D8 existing exact saved native; audited missing-import-only correction. Original native bounds:
# 75s stock base, 75s focused juvenile, 2 threads, no reauthor/save/render.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}"||exit 29
[ "$#" = 0 ]||exit 30
here="$(cd "$(dirname "$0")"&&pwd)";src="$base/colorado-blue-spruce/revision-d6";old="$base/spruce-d7-root-continuity-v1"
prior="$base/colorado-blue-spruce/native-author-guarded-d7";master="$prior/Colorado-Blue-Spruce-Native-D7.blend"
cache="$base/colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1/source-expectations.json"
bounds="$base/colorado-blue-spruce/native-structural-scout-d7/young-physically-rooted-whole-f43"
g="$base/no_network_native_exec.py";genome="$src/checks/wood-genome-final.json";jp="$src/checks/juvenile-source-proof.json"
d="$base/colorado-blue-spruce/d8-native-expectations";proof="$d/source-proof.json"
orig="$base/colorado-blue-spruce/native-author-guarded-d8";existing="$orig/Colorado-Blue-Spruce-Native-D8.blend";held="$base/colorado-blue-spruce/native-reopen-guarded-d8-text-fixed";w="$base/colorado-blue-spruce/native-reopen-guarded-d8-import-fixed"
for p in "$master" "$prior/author-proof.json" "$prior/native-reopen-base.json" "$prior/juvenile-native-proof.json" "$prior/source-root-proof.json" "$prior/continuity-receipt.json" "$bounds/native-exposures.jsonl" "$bounds/young-physically-rooted-whole-f43-f0043.png" "$g" /usr/bin/blender "$cache" "$genome" "$jp" "$src/checks/source-checkpoint.json" "$old/d7_root_source.py" "$here/spruce_d8_geometry.py" "$here/spruce_d8_native.py" "$here/spruce_d8_verify.py" "$here/verify_d8_cached.py" "$here/reopen_d8_cached.py" "$proof" "$d/juvenile-shape-keys.f32" "$d/additive-single-needle-sites.json" "$existing" "$orig/author-proof.json" "$orig/reopen-base.log" "$orig/Root-Actual-Source-Author-and-Reopen-Held.json" "$base/maple-metadata-proof/clean_native_fileselect_metadata.py" "$here/d8_text_forensic.py" "$here/spruce_d8_verify_text_fixed.py" "$here/verify_d8_cached_text_fixed.py" "$here/reopen_d8_cached_text_fixed.py" "$held/reopen-base.log" "$held/actual-saved-text-proof.json" "$here/guard_d8_reopen_text_fixed.sh" "$here/verify_d8_cached_import_fixed.py" "$here/reopen_d8_cached_import_fixed.py" "$here/d8_import_audit.py";do test -f "$p"&&test ! -L "$p";done
printf '%s %s\n' \
 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" \
 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender \
 4c822d0acfe5e0c898023b991cdb7cf75991fd0dc034c4e75ca678f3f58884e3 "$master" \
 a36fb76c925491b2e44733a4255296022abdbdb35bb3475c07d5a000ca335f28 "$prior/author-proof.json" \
 6962724a56d040441783ed50845c2de19738130fd0348a9e11ee299210cd4926 "$prior/native-reopen-base.json" \
 317940917662bd5f8ae1e7e82c546147e90454d019ffe65eec1a95120cbe866c "$prior/juvenile-native-proof.json" \
 a2471ee6afadc08a8c82ac6ada71f9aa1569afd34d0300fc3034f00432b967cf "$prior/source-root-proof.json" \
 5e0483dbd28dd993cfc0c119ace96287c16ebb9ce22d72bfd0780ea9349c16f4 "$prior/continuity-receipt.json" \
 a9c6c3880a0e144f57a0c37cf73ba7f6bd274148c46703b60bf083f1ba6cba50 "$bounds/native-exposures.jsonl" \
 902709f5c5ec253dde9df770c121e313835c2a7f62b6a510da40c7d2ffc53a7d "$bounds/young-physically-rooted-whole-f43-f0043.png" \
 8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801 "$cache" \
 4064163478fd96a444014caab92fc9b41f0da30331f42b1a208e7c9ff318c794 "$src/checks/source-checkpoint.json" \
 aba3371f80d8322db3990094424bb6e03553573ea0c971209aae5ed85d1c1861 "$genome" \
 039a43b152da4f776be924fb13c61ecefb33c72d3b78967e4f417678aaa51cca "$jp" \
 22ff03a4548e7dc29b6c020eb0a6922ea4aebb0bb32720ea787046efac83dcfb "$old/d7_root_source.py" \
 43493d1f242ae0a52259eae35df3a580c46ae82831340f44ba1561f97c221a66 "$here/spruce_d8_geometry.py" \
 a4b0f139d3f1c51b28cef86afa28140c0f19aa7a1fc437058e6c07bd933e417f "$here/spruce_d8_native.py" \
 721c0fccba3f6ba11f3b5e0b40f3fc5034c1c82e901ef0d6bcb8574b2b8b3b05 "$here/spruce_d8_verify.py" \
 7d720afc9fd573e293c3858f73fdca2d06a23878f38639064f9f9ac606f1a140 "$here/verify_d8_cached.py" \
 88991f561f83c4e8575b219eeaefc9cbeea9a793b64b0f27538ab839c5f38539 "$here/reopen_d8_cached.py" \
 2853664c1fc92dfab7620c36c3f654a1a1efc9417da7967675e8eeb146333051 "$proof" \
 bb10155da87c574f33c732733bfd77470156b927dae7a09d4f82062a8c64f13d "$d/juvenile-shape-keys.f32" \
 e55871590b49851127e492a91a3aeb181f2855598ad5c2a090b4f886cadf12fe "$d/additive-single-needle-sites.json" \
 75f98ee20ca77059cf927524cdb1fe6c7e065d4104df4fcb3895260a5b9443af "$existing" \
 f0a6347ceb19788a177f59cca25416e78d63b9c61b0116f025fe3778e7421ef6 "$orig/author-proof.json" \
 447ea41726410266d0b49d8b48365897df9c25f87203c71adf52a7b3e31271be "$orig/reopen-base.log" \
 d8d6998a80d547f52288115c0e9231ea3cfbd09742839ede5bba3b51bc11438b "$orig/Root-Actual-Source-Author-and-Reopen-Held.json" \
 b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d "$base/maple-metadata-proof/clean_native_fileselect_metadata.py" \
 f6819af2a2c2078563871e2260f101646f733a1ed2fd56a124e3dd25defb0e81 "$here/d8_text_forensic.py" \
 3bab4e74672d12184959f1a314fe5cc2b70a8dac2069674537e17831d5987db4 "$here/spruce_d8_verify_text_fixed.py" \
 c20cb91a7a3eb826f7328fad0abac979f9dbd2cd31560b6d9a3208dcf75b8ef7 "$here/verify_d8_cached_text_fixed.py" \
 e20bf4aa4fe6968161c5091e044227be6bf8e5dc903967c5f5b74df1a3ec86e4 "$here/reopen_d8_cached_text_fixed.py" \
 5f4a22470c7af4531d984a24549d930529691fb5195d14f805025b3707f58262 "$held/reopen-base.log" \
 ff33ae017993a86ae1841c51071be0684e7d2598e3a10e70283ed3bab21afee3 "$held/actual-saved-text-proof.json" \
 bfa59da63d87cf9e132d3137a8855578327fd4703a7d48afbe4d20e1bb2097d7 "$here/guard_d8_reopen_text_fixed.sh" \
 0cfc742f0406b329e421d0b7108e95805f859f2e972d03f7bbb28f2e29302b99 "$here/verify_d8_cached_import_fixed.py" \
 418792146f5e630ad852cf1ef8635d7126e86acbc94e3aaf10358992a2f30495 "$here/reopen_d8_cached_import_fixed.py" \
 2c7b9dd71e5c04cdab27183289ef33635e32ba181b03bfdcf3854cb190b302f6 "$here/d8_import_audit.py"|sha256sum --strict -c -
test "$(stat -c %s "$proof")" = 1128561
test "$(stat -c %s "$d/juvenile-shape-keys.f32")" = 5390592
test "$(stat -c %s "$d/additive-single-needle-sites.json")" = 789407
python3 -B - "$src" <<'PY'
import hashlib,json,sys
from pathlib import Path
src=Path(sys.argv[1]);q=json.loads((src/'checks/source-checkpoint.json').read_bytes())
assert len(q['paths'])==15
for r in q['paths']:
 p=src/r['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes'] and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==r['sha256']
PY
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
runner(){
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
# Existing authored master and failed prior scope preserved; no second author.
test "$(stat -c %s "$existing")" = 27757062
test ! -e "$orig/native-reopen-base.json"&&test ! -e "$orig/juvenile-native-proof.json"&&test ! -e "$held/native-reopen-base.json"&&test ! -e "$held/juvenile-native-proof.json"
# Reuse exact actual SDNA forensic from preceding distinct readback; no
# repeated 302MB decode. Verify the complete source import delta independently.
cp --no-clobber "$held/actual-saved-text-proof.json" "$w/actual-saved-text-proof.json"
python3 -B "$here/d8_import_audit.py" "$here" >"$w/actual-import-audit.json"
test "$(stat -c %s "$w/actual-import-audit.json")" = 1646
printf '%s %s\n' 5950c56ec225b4fcdfa3d2f85bb8e8c6c2c0d5d6b008d31771cfd1a8452ec810 "$w/actual-import-audit.json"|sha256sum --strict -c -
test "$(stat -c %s "$w/actual-saved-text-proof.json")" = 1152
printf '%s %s\n' ff33ae017993a86ae1841c51071be0684e7d2598e3a10e70283ed3bab21afee3 "$w/actual-saved-text-proof.json"|sha256sum --strict -c -
out="$existing";sha=75f98ee20ca77059cf927524cdb1fe6c7e065d4104df4fcb3895260a5b9443af
(
 flock -w 260 9
 printf '%s %s\n' "$sha" "$out" 2853664c1fc92dfab7620c36c3f654a1a1efc9417da7967675e8eeb146333051 "$proof"|sha256sum --strict -c -
 date -u '+D8 actual preserved native existing master Text-ID and audited missing imports strict independent base %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$here/reopen_d8_cached_import_fixed.py" -- spruce "$genome" "$w/native-reopen-base.json" "$cache" "$prior/source-root-proof.json" "$d" "$orig/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen-base.log" 2>&1
test -s "$w/native-reopen-base.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen-base.log"||exit 87
(
 flock -w 260 9
 printf '%s %s\n' "$sha" "$out" 2853664c1fc92dfab7620c36c3f654a1a1efc9417da7967675e8eeb146333051 "$proof"|sha256sum --strict -c -
 date -u '+D8 existing master strict genuine individual needle evaluated-seat readback %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$here/spruce_d8_verify_text_fixed.py" -- "$d" "$orig/author-proof.json" "$w/juvenile-native-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen-juvenile.log" 2>&1
test -s "$w/juvenile-native-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen-juvenile.log"||exit 87
python3 -B - "$w" "$orig" "$sha" <<'PY' >"$w/continuity-receipt.json"
import hashlib,json,sys
from pathlib import Path
p,o=map(Path,sys.argv[1:3]);a=json.loads((o/'author-proof.json').read_bytes());b=json.loads((p/'native-reopen-base.json').read_bytes());c=json.loads((p/'juvenile-native-proof.json').read_bytes())
assert a['native_sha256']==b['sha256']==c['native_sha256']==sys.argv[3] and b['verified'] and c['verified'] and b['actual_old_D7_base_nonjuvenile_fields_exact']
assert b['persistent_timed_axes']==c['actual_original_3110_axes']==3110 and b['linked_distal_shoot_objects']==c['actual_old_linked_sprays']==5488 and c['actual_744_original_direct_sites']==744 and c['actual_1635_new_true_direct_sites']==1635
q=dict(scope='D8 exact original authored native, actual independent source candidate; no art/film claim, no reauthor.',native_sha256=a['native_sha256'],source_D7_sha256=a['source_D7_sha256'],source_original_camera_timing_parent_sha256=a['actual_preserved_timing_parent_camera_sha256'],actual_same_D7_nonjuvenile_base_except_documented_source_identity=True,source_old_axes=3110,source_old_linked_sprays=5488,source_original_direct_needle_sites=744,new_genuine_direct_needle_sites=1635,actual_saved_text_proof_sha256=hashlib.file_digest((p/'actual-saved-text-proof.json').open('rb'),'sha256').hexdigest(),original_actual_author_sha256=hashlib.file_digest((o/'author-proof.json').open('rb'),'sha256').hexdigest(),receipts={n:hashlib.file_digest((p/n).open('rb'),'sha256').hexdigest()for n in ('native-reopen-base.json','juvenile-native-proof.json')})
print(json.dumps(q,sort_keys=True,indent=2))
PY
printf '%s %s\n' 4c822d0acfe5e0c898023b991cdb7cf75991fd0dc034c4e75ca678f3f58884e3 "$master" "$sha" "$out"|sha256sum --strict -c -
sha256sum "$out" "$proof" "$orig/author-proof.json" "$w/actual-saved-text-proof.json" "$w/actual-import-audit.json" "$w/native-reopen-base.json" "$w/juvenile-native-proof.json" "$w/continuity-receipt.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
