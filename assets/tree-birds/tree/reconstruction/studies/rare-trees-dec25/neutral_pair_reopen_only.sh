#!/bin/bash
# One separately authorized species, one read-only Blender stock reopen, new receipt only.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
cd "$base"
sp="${1-}"
case "$sp" in
 persian-silk-tree)
    native=a94f438b07a973c348087347268a35e6f1f525c4e4750b00e6bee9b236688e5d
    author=87be691c0d69f432b433b86895383626e5a9bd63ac95cd5b6292deef6f9331be
    metadata=e69d44f0662caefc91963fefc9d18da0c753ef4bcf6c6b6ced3897344deb0a60;;
 cerrado-jacaranda-study)
    native=20df01f19937da3f24ee899e1fc1fb472fb65b0c14dc31c586d9d5c7a8d77189
    author=7b84302f48d67bde2a4e713bfe05ed8ca85fd80610c46363c4c1894d9a14d69c
    metadata=a26af949e217d3433e370a8d2e944312371a322b2153f11c3307f25fe715d7ce;;
 *) exit 2;;
esac
root="$base/$sp/neutral-factory-ui-v1"
blend="$root/$sp-native-v1-neutral-ui.blend"
guard="$base/no_network_native_exec.py"
review="$base/review_native_tree.py"
for p in "$blend" "${blend%.blend}.author.json" "$root/neutral-factory-ui-proof.json" "$guard" "$review";do test -f "$p" && test ! -L "$p";done
printf '%s  %s\n' "$native" "$blend" "$author" "${blend%.blend}.author.json" "$metadata" "$root/neutral-factory-ui-proof.json" '38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02' "$guard" 'c1501ad45e09eb426bf9262efc7ec672da7360595538cccbb48467f7e353b55b' "$review" | sha256sum --strict -c -
out="$root/neutral-reopen-guarded-v1"
test ! -e "$out"
test "$(df -B1 --output=avail "$base"|tail -1)" -ge 805306368
mkdir -m 700 "$out"
mkdir -m 700 "$out/home" "$out/tmp" "$out/config" "$out/cache"
(
 flock -w 600 9
 date -u '+neutral-only native slot acquired %FT%TZ'
 TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
 time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n 8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$out/home" TMPDIR="$out/tmp" BLENDER_USER_CONFIG="$out/config" XDG_CACHE_HOME="$out/cache" OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup --background "$blend" --threads 4 --python-exit-code 17 --python "$review" -- audit "$out/native-neutral-reopen.json"
 date -u '+neutral-only native slot released %FT%TZ'
) 9>/tmp/anuxeve-native.lock >"$out/reopen.log" 2>&1
test -s "$out/native-neutral-reopen.json"
printf '%s  %s\n' "$native" "$blend" | sha256sum --strict -c -
sha256sum "$blend" "${blend%.blend}.author.json" "$root/neutral-factory-ui-proof.json" "$out/native-neutral-reopen.json" > "$out/EXACT_OUTPUTS.sha256"
cat "$out/EXACT_OUTPUTS.sha256"
