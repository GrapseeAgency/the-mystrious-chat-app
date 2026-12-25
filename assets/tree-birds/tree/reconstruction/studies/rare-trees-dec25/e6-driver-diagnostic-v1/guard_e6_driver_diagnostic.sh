#!/usr/bin/env bash
# Exact E5 driver classes and current validity, no author/save/render.
# Existing stock/autoexec-disabled guard and original 75s native cap only.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || exit 29
[ "$#" = 0 ] || exit 30
here="$(cd "$(dirname "$0")" && pwd)";P="$here/e6_driver_diagnostic.py"
master="$base/rainbow-eucalyptus/native-author-e5-neutral/Rainbow-Eucalyptus-Native-E5.blend"
old="$base/rainbow-eucalyptus/native-reopen-clean-e5/reopen-clean.json"
failure="$base/rainbow-eucalyptus/native-author-guarded-e6-cache-rna-v1/author.log"
guard="$base/no_network_native_exec.py"
for f in "$P" "$master" "$old" "$failure" "$guard" /usr/bin/blender;do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' cda49b2f931f11ebe3bc5e5018573910ccb735685da68ae1360f10af18d5a5f5 "$P" 0c6daa5bc3f60a8eff2957e05973f47450bc8a6f7a797afb308f475381e63f7e "$master" 927aa80e220e41436c8d9836c9ba1ffa8679e3a51a3eed53adc381552866d83d "$old" 6cd70a55395899edd4b1a4116b2dc7514b90c431fd547e93e972f818051e796c "$failure" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender|sha256sum -c -
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/rainbow-eucalyptus/native-driver-diagnostic-e5-for-e6";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+E5 exact pre-existing driver diagnosis %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$P" -- "$base" "$w/driver-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
# Report hashes first, then any native driver rejection remains a strict HOLD.
test -s "$w/driver-proof.json"
printf '%s %s\n' 0c6daa5bc3f60a8eff2957e05973f47450bc8a6f7a797afb308f475381e63f7e "$master"|sha256sum -c -
sha256sum "$w/driver-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
