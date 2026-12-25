#!/usr/bin/env bash
# Distinct Maple V9 read-only source numeric mismatch diagnostic. No native save,
# no render, no retry failed author, no resource cap changes.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || exit 29
[ "$#" = 0 ] || exit 30
here="$(cd "$(dirname "$0")" && pwd)";P="$here/maple_v9_numeric_diagnostic.py"
src="$base/japanese-maple-structural-v9";master="$base/japanese-maple/native-author-guarded-structural-v8-1/Japanese-Maple-Structural-V8-1.blend"
cache="$base/japanese-maple/v9-exact-source-poses-local/expected-f32.raw"
failure="$base/japanese-maple/native-author-guarded-structural-v9/author.log";g="$base/no_network_native_exec.py"
for f in "$P" "$master" "$cache" "$failure" "$g" "$src/maple_v9_author.py" "$src/maple_v9_skin.py" "$src/forensic-source-expected.json" /usr/bin/blender;do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' d49aeca8f7b7c5b7ca173cc5084e33e0e09b0f60a55a05fd42aea6e098286020 "$P" 022dd04b84542f162e585c230ed701800a3e3f1e890415ec563d4f8a83e35dce "$master" e0d3968b3ec330d69f193c4fca59f2841d8a7a28c06b32cfc79aad8f4103bcb8 "$cache" 718bbb3ea19fc3cb5ea7a362b889256bae1c8c78f02cef5e66844921e7529adf "$failure" 12fd6fee777f9c4f3a43d629352e634f3c28ee017b4ee2af8bfbec542ff2ffd4 "$src/maple_v9_author.py" fa1fe0bc0b6ac13b6323c9fd685177d752b92adf52ecd84093b41713176216a9 "$src/maple_v9_skin.py" f391748e56e5357bc31c615b03068472a9f7cb387ff63b46dcba74538d32685b "$src/forensic-source-expected.json" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/japanese-maple/native-numeric-diagnostic-v9";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+Maple V9 exact native numeric comparison %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$P" -- "$base" "$cache" "$w/numeric-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
test -s "$w/numeric-proof.json";sha256sum "$w/numeric-proof.json"
