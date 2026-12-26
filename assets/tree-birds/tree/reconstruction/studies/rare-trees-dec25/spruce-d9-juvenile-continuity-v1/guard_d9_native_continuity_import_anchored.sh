#!/usr/bin/env bash
# One exact D9 native author or independent source/root/lifecycle/needle scope.
# Same reviewed native wall/memory/CPU/network limits and shared lock.
# Never author over D8, re-run a failed scope, render, or mutate Git.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;test -n "${RARE_NATIVE_SLOT:-}"||exit 29
[ "$#" = 4 ]||exit 30
mode="$1";mp="$2";ap="$3";prev="$4"
case "$mode" in author|verify-source|verify-root|verify-root-lifecycle|verify-needle) ;;*) exit 30;;esac
[[ "$mp" =~ ^[a-f0-9]{64}$ ]]&&[[ "$ap" =~ ^[a-f0-9]{64}$ ]]&&[[ "$prev" == - || "$prev" =~ ^[a-f0-9]{64}$ ]]||exit 30
here="$(cd "$(dirname "$0")"&&pwd)";test "$here" = "$base/spruce-d9-juvenile-continuity-v1"
s="$base/colorado-blue-spruce";d8="$base/spruce-d8-juvenile-anatomy-v1";d7="$base/spruce-d7-root-continuity-v1";src="$s/revision-d6";cache="$s/native-reopen-clean-d5-1-cached-v1/source-expectations.json"
o="$s/native-author-guarded-d8";oldmaster="$o/Colorado-Blue-Spruce-Native-D8.blend";oldauthor="$o/author-proof.json";prior="$s/native-reopen-guarded-d8-import-fixed";d8cache="$s/d8-native-expectations";root="$s/native-author-guarded-d9-import-anchored"
optic="$s/native-structural-scout-d8-ancestry-fixed/young-anatomy-matched-d8-f43";R="$s/native-d8-f43-root-ray-diagnostic/ray-proof.json";P="$here/spruce_d9_native_continuity_import_anchored.py";g="$base/no_network_native_exec.py"
for p in "$g" /usr/bin/blender "$oldmaster" "$oldauthor" "$prior/native-reopen-base.json" "$prior/juvenile-native-proof.json" "$prior/continuity-receipt.json" "$R" "$optic/native-exposures.jsonl" "$optic/young-anatomy-matched-d8-f43-f0043.png" "$src/checks/source-checkpoint.json" "$src/checks/juvenile-source-proof.json" "$src/checks/wood-genome-final.json" "$cache" "$s/native-author-guarded-d7/source-root-proof.json" "$d7/d7_root_source.py" "$d8/spruce_d8_geometry.py" "$d8/spruce_d8_native.py" "$d8/spruce_d8_verify_text_fixed.py" "$d8cache/source-proof.json" "$d8cache/juvenile-shape-keys.f32" "$d8cache/additive-single-needle-sites.json" "$here/spruce_d9_needle_direction.py" "$here/direction-source-expected.json" "$here/spruce_d9_root_continuity.py" "$here/spruce_d9_native_needle_direction.py" "$here/spruce_d9_native_needle_direction_strict.py" "$P" "$s/d9-direct-needle-expectations-source-proof.json" "$s/d9-direct-needle-expectations/direction-records.json" "$s/d9-root-curve-expectations-source-proof.json" "$s/d9-root-curve-expectations/root-curve-additive.f32";do test -f "$p"&&test ! -L "$p";done
printf '%s %s\n' \
 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" \
 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender \
 75f98ee20ca77059cf927524cdb1fe6c7e065d4104df4fcb3895260a5b9443af "$oldmaster" \
 f0a6347ceb19788a177f59cca25416e78d63b9c61b0116f025fe3778e7421ef6 "$oldauthor" \
 90e25df770fbc4c04dc12cdd4cfe4ec02faa858c1f2e656705ffbc891d5e14f3 "$prior/native-reopen-base.json" \
 2b096d6ada50b6a0dbebdf31a86bcd3001de4be9ae543daf29e0b2f3de228c35 "$prior/juvenile-native-proof.json" \
 21c7c64120931203a4575d4b6a7b93b1a23a6649e97ea90287cc42d3e73407d8 "$prior/continuity-receipt.json" \
 4992fdc2a85dc4d9885c4613ddce0c6253acfcf69cef51f9cf03742b529fe031 "$R" \
 29f6457f3fc6b017af58c9d0db550722ee5b44a68db4999491df0aab4d0d4242 "$optic/native-exposures.jsonl" \
 3914d97380e84e87f7b43ad2ecd263c7de01a5ef854747b8a39d59c96d31bc76 "$optic/young-anatomy-matched-d8-f43-f0043.png" \
 4064163478fd96a444014caab92fc9b41f0da30331f42b1a208e7c9ff318c794 "$src/checks/source-checkpoint.json" \
 039a43b152da4f776be924fb13c61ecefb33c72d3b78967e4f417678aaa51cca "$src/checks/juvenile-source-proof.json" \
 aba3371f80d8322db3990094424bb6e03553573ea0c971209aae5ed85d1c1861 "$src/checks/wood-genome-final.json" \
 8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801 "$cache" \
 a2471ee6afadc08a8c82ac6ada71f9aa1569afd34d0300fc3034f00432b967cf "$s/native-author-guarded-d7/source-root-proof.json" \
 22ff03a4548e7dc29b6c020eb0a6922ea4aebb0bb32720ea787046efac83dcfb "$d7/d7_root_source.py" \
 43493d1f242ae0a52259eae35df3a580c46ae82831340f44ba1561f97c221a66 "$d8/spruce_d8_geometry.py" \
 a4b0f139d3f1c51b28cef86afa28140c0f19aa7a1fc437058e6c07bd933e417f "$d8/spruce_d8_native.py" \
 3bab4e74672d12184959f1a314fe5cc2b70a8dac2069674537e17831d5987db4 "$d8/spruce_d8_verify_text_fixed.py" \
 2853664c1fc92dfab7620c36c3f654a1a1efc9417da7967675e8eeb146333051 "$d8cache/source-proof.json" \
 bb10155da87c574f33c732733bfd77470156b927dae7a09d4f82062a8c64f13d "$d8cache/juvenile-shape-keys.f32" \
 e55871590b49851127e492a91a3aeb181f2855598ad5c2a090b4f886cadf12fe "$d8cache/additive-single-needle-sites.json" \
 29057866e746248ae7f87a8da62683dbef4e7eabfe8ae04cf3c1a9f605c39b56 "$here/spruce_d9_needle_direction.py" \
 9b92869a9b249594377d40ff341b176625876f98bff3b43e8bf126e0173048da "$here/direction-source-expected.json" \
 e16a7723889adff22bc2fa516f2bacd02d677126d7544b4426e7a314c9b58e15 "$here/spruce_d9_root_continuity.py" \
 9463e84e750c816e71678070da073758fdc401775125be30a18c249656aa7cf9 "$here/spruce_d9_native_needle_direction.py" \
 ec2abfd1ae750c62a0465ab6b6032cabe86530928eca70e365be993d72085905 "$here/spruce_d9_native_needle_direction_strict.py" \
 3107ffdf577e57f9522d7c9eed9dd3e19dfec96da2d2a6b63ed410ad908e3df6 "$P" \
 9b92869a9b249594377d40ff341b176625876f98bff3b43e8bf126e0173048da "$s/d9-direct-needle-expectations-source-proof.json" \
 30f666d4037cdfdd693feaec43a08c1d49ea61fde73031b97acf4efd2d66c390 "$s/d9-direct-needle-expectations/direction-records.json" \
 f8ddfa94b1cacbb59855c3423eb57202b5b00bbf02dc68981ecfa9f4062af692 "$s/d9-root-curve-expectations-source-proof.json" \
 49afa5a665010602adfb25b0b0c8001264e478d2351565b0074db6312681a1ef "$s/d9-root-curve-expectations/root-curve-additive.f32"|sha256sum --strict -c -
python3 -B - "$src" <<'PY'
import hashlib,json,sys
from pathlib import Path
src=Path(sys.argv[1]);q=json.loads((src/'checks/source-checkpoint.json').read_bytes());assert len(q['paths'])==15
for r in q['paths']:
 p=src/r['path'];assert p.is_file()and not p.is_symlink()and p.stat().st_size==r['bytes'] and hashlib.file_digest(p.open('rb'),'sha256').hexdigest()==r['sha256']
PY
failed="$s/native-author-guarded-d9/author-scope/native.log"
test -f "$failed"&&test ! -L "$failed"
printf '%s %s\n' 642666ff5016ead221e99d806bfd7d6127a6fa37f169a3fa7bf4d314bb5714ca "$failed"|sha256sum --strict -c -
test ! -e "$s/native-author-guarded-d9/Colorado-Blue-Spruce-Native-D9.blend" && test ! -e "$s/native-author-guarded-d9/author-proof.json"
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
if [ "$mode" = author ];then
 test "$mp" = 75f98ee20ca77059cf927524cdb1fe6c7e065d4104df4fcb3895260a5b9443af
 test "$ap" = f0a6347ceb19788a177f59cca25416e78d63b9c61b0116f025fe3778e7421ef6
 test "$prev" = -;test ! -e "$root"&&test ! -L "$root";mkdir -m700 "$root"
 master="$oldmaster";author="$oldauthor";w="$root/author-scope";out="$root/author-proof.json";wall=120
else
 master="$root/Colorado-Blue-Spruce-Native-D9.blend";author="$root/author-proof.json";wall=75;w="$root/$mode";out="$w/proof.json"
 test -d "$root"&&test ! -L "$root"
 for f in "$master" "$author";do test -f "$f"&&test ! -L "$f";done
 printf '%s %s\n' "$mp" "$master" "$ap" "$author"|sha256sum --strict -c -
 if [ "$mode" = verify-source ];then
  test "$prev" = -
 else
  p="$root/verify-source/proof.json";test -f "$p"&&test ! -L "$p";printf '%s %s\n' "$prev" "$p"|sha256sum --strict -c -
 fi
fi
test ! -e "$w"&&test ! -L "$w";test ! -e "$out"&&test ! -L "$out"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 printf '%s %s\n' "$mp" "$master" "$ap" "$author" 3107ffdf577e57f9522d7c9eed9dd3e19dfec96da2d2a6b63ed410ad908e3df6 "$P"|sha256sum --strict -c -
 date -u "+D9 actual native root neck and needles $mode %FT%TZ"
 /usr/bin/timeout --kill-after=9s "${wall}s" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$P" -- "$mode" "$mp" "$ap" "$prev" "$out"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
test -s "$out";printf '%s %s\n' "$mp" "$master" "$ap" "$author"|sha256sum --strict -c -
if [ "$mode" = author ];then
 test -s "$root/Colorado-Blue-Spruce-Native-D9.blend";sha256sum "$root/Colorado-Blue-Spruce-Native-D9.blend" "$out"
else
 python3 -B - "$out" "$mode" "$mp" "$ap" "$prev" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['complete']and q['mode']==sys.argv[2]and q['native_sha256']==sys.argv[3]and q['author_sha256']==sys.argv[4]and q['previous_source_receipt_sha256']==sys.argv[5]
PY
 sha256sum "$out"
fi
