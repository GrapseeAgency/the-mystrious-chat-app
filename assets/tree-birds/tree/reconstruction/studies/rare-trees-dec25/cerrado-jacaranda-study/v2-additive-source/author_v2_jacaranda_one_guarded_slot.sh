#!/bin/bash
# Separate reviewed V2 author-only slot for provisional Jacaranda; do not launch without root.
set -euo pipefail
umask 077
test "$#" -eq 0
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)"
shared="$(dirname -- "$base")"
prior="$base/cerrado-jacaranda-study/neutral-factory-ui-v1"
parent="$prior/cerrado-jacaranda-study-native-v1-neutral-ui.blend"
receipt="$prior/neutral-reopen-guarded-v1/native-neutral-reopen.json"
proof="$prior/neutral-factory-ui-proof.json"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
author="$work/author_jacaranda_dry_crown_v2_reviewed.py"
recipe="$work/existing_jacaranda_axis_recipe.py"
verify="$work/verify_jacaranda_v2_source.py"
sourceproof="$work/v2-source-only-geometry-and-extant-mesh-proof.json"
sourcesums="$work/V2-SHA256SUMS"
for p in "$parent" "${parent%.blend}.author.json" "$receipt" "$proof" "$guard" "$binary" "$author" "$recipe" "$verify" "$sourceproof" "$sourcesums";do test -f "$p" && test ! -L "$p";done
printf '%s  %s\n' '20df01f19937da3f24ee899e1fc1fb472fb65b0c14dc31c586d9d5c7a8d77189' "$parent" '7b84302f48d67bde2a4e713bfe05ed8ca85fd80610c46363c4c1894d9a14d69c' "${parent%.blend}.author.json" '1c12d889ec67d1f43340bf928512b4959c76ce76109d4caaa15bebfaa705d322' "$receipt" 'a26af949e217d3433e370a8d2e944312371a322b2153f11c3307f25fe715d7ce' "$proof" 'ba9a30cdb3608ae7326e04d6a557226fe68ada3536e5058cc2b485ca0994a5f2' "$author" '299ade3512f8feb4ea442fdfa70622acfec783b91bcda327a5cebd273f2834f5' "$recipe" '82496f7533e1e2d10fb64dee02f3b7edbac227ee0a6995f865ca46ff1003d98c' "$verify" 'ea90390bffad4233cc99e7f8e2c817942925d8e2f98b645db38dac98d03c1d1a' "$sourceproof" '7fb1ac8294bbeff73d3bf2d2316a48fb6c93c88b295665b2be096307c7d10069' "$sourcesums" '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
out="$base/cerrado-jacaranda-study/v2-native-source-attempt1"
test ! -e "$out"
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 1073741824
mkdir -m 700 "$out";mkdir -m 700 "$out/source" "$out/home" "$out/tmp" "$out/cache" "$out/config"
cp -- "$author" "$recipe" "$out/source/"
printf '%s  %s\n' 'ba9a30cdb3608ae7326e04d6a557226fe68ada3536e5058cc2b485ca0994a5f2' "$out/source/author_jacaranda_dry_crown_v2_reviewed.py" '299ade3512f8feb4ea442fdfa70622acfec783b91bcda327a5cebd273f2834f5' "$out/source/existing_jacaranda_axis_recipe.py" | sha256sum --strict -c -
target="$out/cerrado-jacaranda-native-v2-dry-living-crown.blend";test ! -e "$target"
(
 flock -w 600 9
 date -u '+Jacaranda provisional V2 author acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n 8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$parent" --threads 4 --python-exit-code 17 --python "$out/source/author_jacaranda_dry_crown_v2_reviewed.py" -- "$target"
 date -u '+Jacaranda provisional V2 author released %FT%TZ'
) 9>/tmp/anuxeve-native.lock >"$out/native-author.log" 2>&1
test -s "$target" && test -s "${target%.blend}.author.json"
printf '%s  %s\n' '20df01f19937da3f24ee899e1fc1fb472fb65b0c14dc31c586d9d5c7a8d77189' "$parent" | sha256sum --strict -c -
sha256sum "$target" "${target%.blend}.author.json" >"$out/EXACT_OUTPUTS.sha256"
cat "$out/EXACT_OUTPUTS.sha256"
