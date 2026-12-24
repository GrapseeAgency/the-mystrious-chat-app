#!/bin/bash
# Root-authorized single-slot V3 author only. No native render, reopen or retry.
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
geom="$work/source-only-geometry-verification.json"
for f in "$parent" "${parent%.blend}.author.json" "$receipt" "$proof" "$guard" "$binary" "$geom" "$work/author_living_crown_v3.py" "$work/existing_axis_recipe.py" "$work/verify_v3_source_geometry.py";do
 test -f "$f" && test ! -L "$f"
done
printf '%s  %s\n' 'a94f438b07a973c348087347268a35e6f1f525c4e4750b00e6bee9b236688e5d' "$parent" '87be691c0d69f432b433b86895383626e5a9bd63ac95cd5b6292deef6f9331be' "${parent%.blend}.author.json" '44e7cba16a12b22388fb1c9198192e17e58a988ebe3ea58c6be228c456c7ff90' "$receipt" 'e69d44f0662caefc91963fefc9d18da0c753ef4bcf6c6b6ced3897344deb0a60' "$proof" '3fd4f5f17e9207f00551c0c6d6a521ce95a77c8a334e8d4a2ba56eea93c87785' "$work/author_living_crown_v3.py" '0999c0eec3a67692f1c2524d82e8e902e8b95a735484e32b2dd68ec3cfb2ea81' "$work/existing_axis_recipe.py" '266fbcd9df12c49752f3ebe1c80294702e20127666a51180051b6e45824e82ab' "$work/verify_v3_source_geometry.py" '37898d578a786e39e1c364881b651c5bba78d9cba3f658c26e8692afc3395d55' "$geom" '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
# The guard independently pins the portable OIDN dynamic libraries, verifies
# seccomp and restricts file/CPU/address-space limits immediately before exec.
out="$base/persian-silk-tree/v3-native-source-attempt1"
test ! -e "$out"
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
# Source copies are tiny and ensure Python bytecode caches, if any, go only
# into this isolated fresh job directory, never into the prior source tree.
cp -- "$work/author_living_crown_v3.py" "$work/existing_axis_recipe.py" "$out/source/"
printf '%s  %s\n' '3fd4f5f17e9207f00551c0c6d6a521ce95a77c8a334e8d4a2ba56eea93c87785' "$out/source/author_living_crown_v3.py" '0999c0eec3a67692f1c2524d82e8e902e8b95a735484e32b2dd68ec3cfb2ea81' "$out/source/existing_axis_recipe.py" | sha256sum --strict -c -
target="$out/persian-silk-tree-native-v3-living-crown.blend"
test ! -e "$target"
(
 flock -w 600 9
 date -u '+V3 source-only native author slot acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n 8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$parent" --threads 4 --python-exit-code 17 --python "$out/source/author_living_crown_v3.py" -- "$target"
 date -u '+V3 native author slot released %FT%TZ'
) 9>/tmp/anuxeve-native.lock >"$out/native-author.log" 2>&1
test -s "$target" && test -s "${target%.blend}.author.json"
printf '%s  %s\n' 'a94f438b07a973c348087347268a35e6f1f525c4e4750b00e6bee9b236688e5d' "$parent" '87be691c0d69f432b433b86895383626e5a9bd63ac95cd5b6292deef6f9331be' "${parent%.blend}.author.json" | sha256sum --strict -c -
sha256sum "$target" "${target%.blend}.author.json" > "$out/EXACT_OUTPUTS.sha256"
cat "$out/EXACT_OUTPUTS.sha256"
