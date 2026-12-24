#!/bin/bash
# One independently authorized stock reopen; two read-only audit scripts in the same process.
set -euo pipefail
umask 077
test "$#" -eq 0
work="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
base="$(cd -- "$work/../.." && pwd -P)"
shared="$(dirname -- "$base")"
master="$work/cerrado-jacaranda-native-v2-dry-living-crown.blend"
proof="$work/neutral-factory-ui-identity-proof.json"
review="$base/review_native_tree.py"
taper="$work/verify_jac_v2_actual_live_taper_on_reopen.py"
guard="$base/no_network_official_blender_432_exec.py"
binary="$shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
for p in "$master" "${master%.blend}.author.json" "$proof" "$review" "$taper" "$guard" "$binary";do test -f "$p" && test ! -L "$p";done
printf '%s  %s\n' '99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7' "$master" '539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3' "${master%.blend}.author.json" 'd13609d639b20ea4113fc0583e5069ec0b6f434259168ef423a1c5393a18c924' "$proof" 'c1501ad45e09eb426bf9262efc7ec672da7360595538cccbb48467f7e353b55b' "$review" '3fb358eea669e3cc43897cb89c9e662f188fcacf2d1cfb0ebf9bd2ef6dcee617' "$taper" '63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd' "$guard" '23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4' "$binary" | sha256sum --strict -c -
out="$work/independent-stock-reopen-v1"
test ! -e "$out"
test "$(df -B1 --output=avail "$base"|tail -1)" -ge 805306368
mkdir -m 700 "$out";mkdir -m 700 "$out/home" "$out/tmp" "$out/cache" "$out/config"
(
 flock -w 600 9
 date -u '+Jacaranda V2 provisional clean independent native reopen acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n 8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" XDG_CACHE_HOME="$out/cache" BLENDER_USER_CONFIG="$out/config" OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" "$binary" --disable-autoexec --factory-startup --background "$master" --threads 4 --python-exit-code 17 --python "$taper" --python "$review" -- audit "$out/native-reopen.json"
 date -u '+Jacaranda V2 provisional clean independent native reopen released %FT%TZ'
) 9>/tmp/anuxeve-native.lock >"$out/reopen.log" 2>&1
test -s "$out/native-reopen.json" && test -s "$out/actual-live-taper-and-bed.json"
printf '%s  %s\n' '99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7' "$master" | sha256sum --strict -c -
sha256sum "$master" "$out/native-reopen.json" "$out/actual-live-taper-and-bed.json" >"$out/EXACT_OUTPUTS.sha256"
cat "$out/EXACT_OUTPUTS.sha256"
