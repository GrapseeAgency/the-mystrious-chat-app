#!/bin/bash
# Separate V3.1 native author-only candidate. Root must assign one exact slot.
set -euo pipefail
umask 077
test "$#" -eq 0
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)"
shared="$(dirname -- "$base")"
parent="$base/persian-silk-tree/neutral-factory-ui-v1/persian-silk-tree-native-v1-neutral-ui.blend"
receipt="$base/persian-silk-tree/neutral-factory-ui-v1/native-neutral-reopen.json"
proof="$base/persian-silk-tree/neutral-factory-ui-v1/neutral-factory-ui-proof.json"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
prior="$base/persian-silk-tree/v3-recovery-source"
fail="$base/persian-silk-tree/v3-native-source-attempt1/native-author.log"
for p in "$parent" "${parent%.blend}.author.json" "$receipt" "$proof" "$guard" "$binary" "$prior/author_living_crown_v3.py" "$prior/source-only-geometry-verification.json" "$work/author_living_crown_v3_1.py" "$work/existing_axis_recipe.py" "$work/verify_extant_v1_legume_pairs.py" "$work/extant-v1-legume-pairs-proof.json" "$fail";do test -f "$p" && test ! -L "$p";done
printf '%s  %s\n' 'a94f438b07a973c348087347268a35e6f1f525c4e4750b00e6bee9b236688e5d' "$parent" '87be691c0d69f432b433b86895383626e5a9bd63ac95cd5b6292deef6f9331be' "${parent%.blend}.author.json" '44e7cba16a12b22388fb1c9198192e17e58a988ebe3ea58c6be228c456c7ff90' "$receipt" 'e69d44f0662caefc91963fefc9d18da0c753ef4bcf6c6b6ced3897344deb0a60' "$proof" '3fd4f5f17e9207f00551c0c6d6a521ce95a77c8a334e8d4a2ba56eea93c87785' "$prior/author_living_crown_v3.py" '37898d578a786e39e1c364881b651c5bba78d9cba3f658c26e8692afc3395d55' "$prior/source-only-geometry-verification.json" '6f0d0302f57f6b675b2390539594602a06234c1c8ab4dc1799d83aae2e8b034d' "$work/author_living_crown_v3_1.py" '0999c0eec3a67692f1c2524d82e8e902e8b95a735484e32b2dd68ec3cfb2ea81' "$work/existing_axis_recipe.py" '7159bfb6586040fa5fedb21091c8fb0218160d638912677e0f82f78992872f12' "$work/verify_extant_v1_legume_pairs.py" '6298224f520a3a3e3da0709ebe7eea6c0d7369d0e2224a9971f5ced0c57c8f07' "$work/extant-v1-legume-pairs-proof.json" '56fffe39738c72e96661503255a30c79a0f28749775262454329055b08d28f81' "$fail" '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
out="$base/persian-silk-tree/v3-1-native-source-attempt1"
test ! -e "$out"
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
cp -- "$work/author_living_crown_v3_1.py" "$work/existing_axis_recipe.py" "$out/source/"
printf '%s  %s\n' '6f0d0302f57f6b675b2390539594602a06234c1c8ab4dc1799d83aae2e8b034d' "$out/source/author_living_crown_v3_1.py" '0999c0eec3a67692f1c2524d82e8e902e8b95a735484e32b2dd68ec3cfb2ea81' "$out/source/existing_axis_recipe.py" | sha256sum --strict -c -
target="$out/persian-silk-tree-native-v3-1-living-crown.blend";test ! -e "$target"
(
 flock -w 600 9
 date -u '+V3.1 native author slot acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n 8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$parent" --threads 4 --python-exit-code 17 --python "$out/source/author_living_crown_v3_1.py" -- "$target"
 date -u '+V3.1 native author slot released %FT%TZ'
) 9>/tmp/anuxeve-native.lock >"$out/native-author.log" 2>&1
test -s "$target" && test -s "${target%.blend}.author.json"
printf '%s  %s\n' 'a94f438b07a973c348087347268a35e6f1f525c4e4750b00e6bee9b236688e5d' "$parent" '56fffe39738c72e96661503255a30c79a0f28749775262454329055b08d28f81' "$fail" | sha256sum --strict -c -
sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
cat "$out/EXACT_OUTPUTS.sha256"
