#!/usr/bin/env bash
# D6 actual f43 point bounds investigation, no render/author/retry.
# Same pinned official no-network process, 2 CPU/7 GiB, bounded 75s native read.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || exit 29
[ "$#" = 0 ] || exit 30
here="$(cd "$(dirname "$0")" && pwd)";P="$here/spruce_d6_f43_bounds_diagnostic.py"
master="$base/colorado-blue-spruce/native-author-d6-neutral/Colorado-Blue-Spruce-Native-D6.blend";old="$base/d6-young-structural-scout-v1/visual-plan.json"
failure="$base/colorado-blue-spruce/native-structural-scout-d6/young-visible-whole-f43/native.log"
guard="$base/no_network_official_blender_432_exec.py";rt=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64
for f in "$P" "$master" "$old" "$failure" "$guard" "$rt/blender";do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' 774518440b8049093ab0f7c11d3850d7614505d59d499890320f4e0d340625c0 "$P" 75f55f54c78a41205260a0ea5c50411d2d81484c6c42445ad9ccc83493bebb0c "$master" 07e3859930754964a94da12b1622dde73d2f75e26e3fe11c917a7de99ad01c61 "$old" 8b362a8af0e72f3b238ffd51a23b1210a0618da0775cdd0d164ebab89c7be70f "$failure" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$guard" 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender"|sha256sum -c -
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/colorado-blue-spruce/native-bounds-diagnostic-d6-f43";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+D6 actual rejected native f43 bounds investigation %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" "$rt/blender" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$P" -- "$base" "$w/bounds-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
test -s "$w/bounds-proof.json"
printf '%s %s\n' 75f55f54c78a41205260a0ea5c50411d2d81484c6c42445ad9ccc83493bebb0c "$master"|sha256sum -c -
sha256sum "$w/bounds-proof.json"
