#!/usr/bin/env bash
# D7 additive young-root burial geometry; old D6 scene, genuine needles, all
# 3110 axes, parent seats & clocks, mature root and camera preserved.
# Original unchanged 120s author + 75s base +75s focused native readback.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || exit 29
[ "$#" = 0 ] || exit 30
here="$(cd "$(dirname "$0")" && pwd)"
src="$base/colorado-blue-spruce/revision-d6"
old="$base/colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1"
cache="$old/source-expectations.json"
master="$base/colorado-blue-spruce/native-author-d6-neutral/Colorado-Blue-Spruce-Native-D6.blend"
prior="$base/colorado-blue-spruce/native-reopen-clean-d6/native-reopen-base.json"
juvenile="$base/colorado-blue-spruce/native-reopen-clean-d6/juvenile-native-proof.json"
bounds="$base/colorado-blue-spruce/native-bounds-diagnostic-d6-f43/bounds-proof.json"
failed="$base/colorado-blue-spruce/native-structural-scout-d6/young-visible-whole-f43/native.log"
g="$base/no_network_native_exec.py";genome="$src/checks/wood-genome-final.json";jp="$src/checks/juvenile-source-proof.json";checker="$src/Source/verify_juvenile_native.py"
pure="$here/d7_root_source.py";author="$here/d7_root_native.py";verify="$here/verify_d7_cached.py";reopen="$here/reopen_d7_cached.py";cmp="$here/verify_d7_receipts.py"
for p in "$g" /usr/bin/blender "$cache" "$master" "$prior" "$juvenile" "$bounds" "$failed" "$genome" "$jp" "$checker" "$src/checks/source-checkpoint.json" "$pure" "$author" "$verify" "$reopen" "$cmp";do test -f "$p"&&test ! -L "$p";done
printf '%s %s\n' \
 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" \
 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender \
 75f55f54c78a41205260a0ea5c50411d2d81484c6c42445ad9ccc83493bebb0c "$master" \
 8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801 "$cache" \
 205f66469e1fa6a65aef7f5f193ac854f161b52daef01859000f3b5e592d7e30 "$prior" \
 78909eb16c17d81b04f03dfbe937ea6239529c5f87d3bc621733adcb56823bda "$juvenile" \
 f618a3c02c48a1bfc8e026cc9b6a92e24622758a1894fc2701d668f9b45431f6 "$bounds" \
 8b362a8af0e72f3b238ffd51a23b1210a0618da0775cdd0d164ebab89c7be70f "$failed" \
 4064163478fd96a444014caab92fc9b41f0da30331f42b1a208e7c9ff318c794 "$src/checks/source-checkpoint.json" \
 aba3371f80d8322db3990094424bb6e03553573ea0c971209aae5ed85d1c1861 "$genome" \
 039a43b152da4f776be924fb13c61ecefb33c72d3b78967e4f417678aaa51cca "$jp" \
 c9b17fcc6429a68f44bc28fa389c90bf0f6a98f55cd5cdcec951838a41c6cd14 "$checker" \
 22ff03a4548e7dc29b6c020eb0a6922ea4aebb0bb32720ea787046efac83dcfb "$pure" \
 be9601145ac8cc5ca6a630095b38c411350f203b7b4e30aa4d7f16bb237f6e80 "$author" \
 2811a655f7e3b9dcb30fbe2e0cfc9ea075beed556d9af80f04689045df93d1fd "$verify" \
 90bea19393417c29c0bd38ea57681abcfd2756756c61a8a962462ba85af571e5 "$reopen" \
 6ef373213b0ffc84872e7264cdc7021fbe7bf1ca19ce764068869dc01adeac00 "$cmp" | sha256sum -c -
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/colorado-blue-spruce/native-author-guarded-d7";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
rootproof="$w/source-root-proof.json";proof_sha=a2471ee6afadc08a8c82ac6ada71f9aa1569afd34d0300fc3034f00432b967cf
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$pure" "$base" >"$rootproof"
test "$(stat -c %s "$rootproof")" = 319200
printf '%s %s\n' "$proof_sha" "$rootproof"|sha256sum -c -
runner(){
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
out="$w/Colorado-Blue-Spruce-Native-D7.blend"
(
 flock -w 260 9
 date -u '+D7 exact additive native juvenile root and mature grade author %FT%TZ'
 runner 120s --background "$master" --threads 2 --python-exit-code 17 -P "$author" -- "$rootproof" "$proof_sha" "$out" "$w/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/author.log" 2>&1
test -s "$out"&&test -s "$w/author-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/author.log"||exit 87
sha="$(sha256sum "$out"|cut -d' ' -f1)"
(
 flock -w 260 9
 printf '%s %s\n' "$sha" "$out" "$proof_sha" "$rootproof"|sha256sum -c -
 date -u '+D7 exact independent base scene, persistent crown and root grade readback %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$reopen" -- spruce "$genome" "$w/native-reopen-base.json" "$cache" "$rootproof"
) 9>/tmp/anuxeve-native.lock >"$w/reopen-base.log" 2>&1
test -s "$w/native-reopen-base.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen-base.log"||exit 87
(
 flock -w 260 9
 printf '%s %s\n' "$sha" "$out" 039a43b152da4f776be924fb13c61ecefb33c72d3b78967e4f417678aaa51cca "$jp"|sha256sum -c -
 date -u '+D7 exact unchanged D6 juvenile genuine single needles and crown readback %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$checker" -- "$sha" "$jp" 039a43b152da4f776be924fb13c61ecefb33c72d3b78967e4f417678aaa51cca "$w/juvenile-native-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen-juvenile.log" 2>&1
test -s "$w/juvenile-native-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen-juvenile.log"||exit 87
python3 -B "$cmp" "$base" "$w" >"$w/continuity-receipt.json"
printf '%s %s\n' 75f55f54c78a41205260a0ea5c50411d2d81484c6c42445ad9ccc83493bebb0c "$master" "$sha" "$out"|sha256sum -c -
sha256sum "$out" "$rootproof" "$w/author-proof.json" "$w/native-reopen-base.json" "$w/juvenile-native-proof.json" "$w/continuity-receipt.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
