#!/usr/bin/env bash
# Actual E6 saved scene restore-ledger diagnosis only; no author/save/render.
# Existing stock/no network/autoexec disabled, original 75s/2CPU/7GiB cap.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || exit 29
[ "$#" = 0 ] || exit 30
here="$(cd "$(dirname "$0")" && pwd)";P="$here/e6_restore_ledger_diagnostic.py";src="$base/eucalyptus-e6-structural-v1"
root="$base/rainbow-eucalyptus/native-author-guarded-e6-cache-legacy-v1";master="$root/Rainbow-Eucalyptus-Native-E6.blend"
author="$root/author-proof.json";failed="$root/reopen.log";diag="$base/rainbow-eucalyptus/native-driver-diagnostic-e5-for-e6/driver-proof.json"
old="$base/rainbow-eucalyptus/native-reopen-clean-e5/reopen-clean.json";cache="$base/rainbow-eucalyptus/e5-pure-expectations/source-expectations.json";g="$base/no_network_native_exec.py"
for f in "$P" "$master" "$author" "$failed" "$diag" "$old" "$cache" "$src/e6_author_cached_legacy.py" "$src/e6_original_driver_ledger.py" "$src/e6_surface.py" "$src/e6_material.py" "$g" /usr/bin/blender;do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' \
 908ad7c05680f6ef4b3a5a0e615e0b7a85a7f23d597449a1492a8787b41913f7 "$P" \
 98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d "$master" \
 9c2734d0fb9e8033f9c05df8ead9996ed364f37f8cb92f558ddb3c55a4ab8e38 "$author" \
 87572eafffd3f697a0204bd1eddd581cf397077bc89ef72739a3bbd36d9ffdbf "$failed" \
 2a35e2cc20752fad14362f2bc825cb50168bad4ffdf6353c9e8894c293de4814 "$diag" \
 927aa80e220e41436c8d9836c9ba1ffa8679e3a51a3eed53adc381552866d83d "$old" \
 c5bf44ec968d6eda1025ce8beecaa9335754597ed9cc00e2e084c50a6b089c49 "$cache" \
 76d958b2ce33a6a13dbe26cf4447160cc63d8fb463e268f578f15ea08676d47b "$src/e6_author_cached_legacy.py" \
 56c2949f0c74ab2dfa41541831076981e383d33922c4147a28ca1ae323809d57 "$src/e6_original_driver_ledger.py" \
 1c0a71dde01eb9a5883c18f928455b4354173fdfafe3550b7369ebe3e41c5675 "$src/e6_surface.py" \
 b3d45030e79f04ecec57a241835e026b5f99fdb8797db7e095d2ef6bff6aae5d "$src/e6_material.py" \
 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" \
 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender|sha256sum -c -
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/rainbow-eucalyptus/native-e6-restore-ledger-diagnostic-v1";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+E6 actual original saved source ledger restore diagnosis %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$P" -- "$base" "$w/restore-ledger-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
test -s "$w/restore-ledger-proof.json"
printf '%s %s\n' 98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d "$master"|sha256sum -c -
sha256sum "$w/restore-ledger-proof.json"
