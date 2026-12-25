#!/usr/bin/env bash
# Exact V9.1 f366 actual evaluated source geometry ray/read-only diagnosis.
# No render, save, retry or cap change. Same pinned official stock no-network.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || exit 29
[ "$#" = 0 ] || exit 30
here="$(cd "$(dirname "$0")" && pwd)";P="$here/maple_v91_actual_ray_diagnostic.py"
master="$base/japanese-maple/native-author-guarded-structural-v9-1/Japanese-Maple-Structural-V9-1.blend"
prior="$base/japanese-maple/native-author-guarded-structural-v9-1/reopen-proof.json"
optics="$base/japanese-maple/native-structural-scout-v91/root-adult-matched-v91"
g="$base/no_network_official_blender_432_exec.py";rt=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64
for f in "$P" "$master" "$prior" "$optics/native-exposures.jsonl" "$optics/root-adult-matched-v91-f0366.png" "$g" "$rt/blender";do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' \
 4a4fbb657d9ab1954ed8fd99099cbd2a5d13051e523433905abf1edbee103a47 "$P" \
 0ca302fbc07001b29cf9b79d590fc1f35a3ce3f60b786b23040e6da0874f8823 "$master" \
 8763711789731cad6f980dd87813103972f0a30c6067abbba02869eab4fbe7a0 "$prior" \
 498ce1da744e697e37f8d27210f7a64b2d33f816655bfd864d9d505195d40d2e "$optics/native-exposures.jsonl" \
 e31b0b3ce0c5c5aff5bdd58b45a6e5e92e430b74405595eee2a87997acb90f16 "$optics/root-adult-matched-v91-f0366.png" \
 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$g" \
 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender" | sha256sum -c -
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/japanese-maple/native-v91-f366-ray-diagnostic";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+Maple V9.1 actual evaluated source f366 slit ray diagnosis %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" "$rt/blender" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$P" -- "$base" "$w/ray-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
test -s "$w/ray-proof.json"
printf '%s %s\n' 0ca302fbc07001b29cf9b79d590fc1f35a3ce3f60b786b23040e6da0874f8823 "$master"|sha256sum -c -
sha256sum "$w/ray-proof.json"
