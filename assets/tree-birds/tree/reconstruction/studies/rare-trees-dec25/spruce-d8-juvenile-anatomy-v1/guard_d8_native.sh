#!/usr/bin/env bash
# D8 exact additive juvenile biological source. Original native bounds:
# 120s author, 75s stock base, 75s focused juvenile, 2 threads, no render.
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
w="$base/colorado-blue-spruce/native-author-guarded-d8"
for p in "$master" "$prior/author-proof.json" "$prior/native-reopen-base.json" "$prior/juvenile-native-proof.json" "$prior/source-root-proof.json" "$prior/continuity-receipt.json" "$bounds/native-exposures.jsonl" "$bounds/young-physically-rooted-whole-f43-f0043.png" "$g" /usr/bin/blender "$cache" "$genome" "$jp" "$src/checks/source-checkpoint.json" "$old/d7_root_source.py" "$here/spruce_d8_geometry.py" "$here/spruce_d8_native.py" "$here/spruce_d8_verify.py" "$here/verify_d8_cached.py" "$here/reopen_d8_cached.py" "$proof" "$d/juvenile-shape-keys.f32" "$d/additive-single-needle-sites.json";do test -f "$p"&&test ! -L "$p";done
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
 e55871590b49851127e492a91a3aeb181f2855598ad5c2a090b4f886cadf12fe "$d/additive-single-needle-sites.json"|sha256sum --strict -c -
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
out="$w/Colorado-Blue-Spruce-Native-D8.blend"
(
 flock -w 260 9
 date -u '+Spruce D8 exact juvenile cambium, true edge seated direct needle author %FT%TZ'
 runner 120s --background "$master" --threads 2 --python-exit-code 17 -P "$here/spruce_d8_native.py" -- "$d" "$out" "$w/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/author.log" 2>&1
test -s "$out"&&test -s "$w/author-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/author.log"||exit 87
sha="$(sha256sum "$out"|cut -d' ' -f1)"
(
 flock -w 260 9
 printf '%s %s\n' "$sha" "$out" 2853664c1fc92dfab7620c36c3f654a1a1efc9417da7967675e8eeb146333051 "$proof"|sha256sum --strict -c -
 date -u '+D8 exact original persistent scene, corrected cambium, root, mature source independent base %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$here/reopen_d8_cached.py" -- spruce "$genome" "$w/native-reopen-base.json" "$cache" "$prior/source-root-proof.json" "$d" "$w/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen-base.log" 2>&1
test -s "$w/native-reopen-base.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen-base.log"||exit 87
(
 flock -w 260 9
 printf '%s %s\n' "$sha" "$out" 2853664c1fc92dfab7620c36c3f654a1a1efc9417da7967675e8eeb146333051 "$proof"|sha256sum --strict -c -
 date -u '+D8 exact old and new direct individual needles evaluated surface seating independent juvenile %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$here/spruce_d8_verify.py" -- "$d" "$w/author-proof.json" "$w/juvenile-native-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen-juvenile.log" 2>&1
test -s "$w/juvenile-native-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen-juvenile.log"||exit 87
python3 -B - "$w" "$sha" <<'PY' >"$w/continuity-receipt.json"
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);a,b,c=[json.loads((p/n).read_bytes())for n in ('author-proof.json','native-reopen-base.json','juvenile-native-proof.json')]
assert a['native_sha256']==b['sha256']==c['native_sha256']==sys.argv[2] and b['verified'] and c['verified'] and b['actual_old_D7_base_nonjuvenile_fields_exact']
assert b['persistent_timed_axes']==c['actual_original_3110_axes']==3110 and b['linked_distal_shoot_objects']==c['actual_old_linked_sprays']==5488 and c['actual_744_original_direct_sites']==744 and c['actual_1635_new_true_direct_sites']==1635
q=dict(scope='D8 exact independent actual native source candidate; no art or film claim.',native_sha256=a['native_sha256'],source_D7_sha256=a['source_D7_sha256'],source_original_camera_timing_parent_sha256=a['actual_preserved_timing_parent_camera_sha256'],actual_same_D7_nonjuvenile_base_except_documented_source_identity=True,source_old_axes=3110,source_old_linked_sprays=5488,source_original_direct_needle_sites=744,new_genuine_direct_needle_sites=1635,receipts={n:hashlib.file_digest((p/n).open('rb'),'sha256').hexdigest()for n in ('author-proof.json','native-reopen-base.json','juvenile-native-proof.json')})
print(json.dumps(q,sort_keys=True,indent=2))
PY
printf '%s %s\n' 4c822d0acfe5e0c898023b991cdb7cf75991fd0dc034c4e75ca678f3f58884e3 "$master" "$sha" "$out"|sha256sum --strict -c -
sha256sum "$out" "$proof" "$w/author-proof.json" "$w/native-reopen-base.json" "$w/juvenile-native-proof.json" "$w/continuity-receipt.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
