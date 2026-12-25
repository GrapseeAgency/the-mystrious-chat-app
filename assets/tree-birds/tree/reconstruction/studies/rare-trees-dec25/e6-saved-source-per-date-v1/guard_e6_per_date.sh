#!/usr/bin/env bash
# Existing E6 exact native: distinct single-date scopes after actual multi-date time hold.
# No author/save/render, no retry or guard cap change. Ordinary stock policy.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;test -n "${RARE_NATIVE_SLOT:-}"||exit 29
[ "$#" = 2 ]||exit 30
mode="$1";prev="$2";case "$mode" in f043|f085|f241|f261|f423|f506|f593|f672|f696|restore) ;;*) exit 30;;esac
[[ "$prev" =~ ^[a-f0-9]{64}$ ]]||exit 30
here="$(cd "$(dirname "$0")"&&pwd)";src="$base/eucalyptus-e6-structural-v1";prior="$base/e6-saved-source-reopen-v1";held="$base/rainbow-eucalyptus/native-e6-reopen-saved-source-v1";composed="$base/e6-saved-source-composable-v1";oldphase="$base/rainbow-eucalyptus/native-e6-reopen-composable-v1"
root="$base/rainbow-eucalyptus/native-author-guarded-e6-cache-legacy-v1";master="$root/Rainbow-Eucalyptus-Native-E6.blend";author="$root/author-proof.json";failed="$root/reopen.log"
diag="$base/rainbow-eucalyptus/native-driver-diagnostic-e5-for-e6/driver-proof.json";restoreproof="$base/rainbow-eucalyptus/native-e6-restore-ledger-diagnostic-v1/restore-ledger-proof.json"
sourceproof="$base/rainbow-eucalyptus/native-e6-transform-source-proof-v1/persistent-transform-proof.json";old="$base/rainbow-eucalyptus/native-reopen-clean-e5/reopen-clean.json";oldmaster="$base/rainbow-eucalyptus/native-author-e5-neutral/Rainbow-Eucalyptus-Native-E5.blend"
cache="$base/rainbow-eucalyptus/e5-pure-expectations/source-expectations.json";localcache="$base/rainbow-eucalyptus/e6-native-expectations";genome="$base/rainbow-eucalyptus/revision-e5/checks/wood-genome-final.json";g="$base/no_network_native_exec.py"
for f in "$master" "$author" "$failed" "$diag" "$restoreproof" "$sourceproof" "$old" "$oldmaster" "$cache" "$genome" "$g" /usr/bin/blender "$src/e6_author_cached_legacy.py" "$src/e6_original_driver_ledger.py" "$src/e6_surface.py" "$src/e6_material.py" "$src/e6-pure-expected.json" "$prior/e6_persistent_transform_proof.py" "$prior/e6_transform_authority.py" "$prior/e6_reopen_saved_source.py" "$base/maple-metadata-proof/clean_native_fileselect_metadata.py" "$prior/guard_e6_reopen_saved_source.sh" "$held/native.log" "$held/Root-Actual-Reopen-Timeout.json" "$held/independent-persistent-transform-proof.json" "$composed/e6_saved_source_composable.py" "$composed/assemble_e6_composable.py" "$composed/guard_e6_composable.sh" "$oldphase/baseline/proof.json" "$oldphase/static/proof.json" "$oldphase/phase-a/native.log" "$here/e6_per_date_reopen.py" "$here/assemble_e6_per_date.py";do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' \
 98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d "$master" \
 9c2734d0fb9e8033f9c05df8ead9996ed364f37f8cb92f558ddb3c55a4ab8e38 "$author" \
 87572eafffd3f697a0204bd1eddd581cf397077bc89ef72739a3bbd36d9ffdbf "$failed" \
 2a35e2cc20752fad14362f2bc825cb50168bad4ffdf6353c9e8894c293de4814 "$diag" \
 0555d63f089db91c363fd4bddb71323384c4ea68c24cba5d5d5eecfa1c39dc80 "$restoreproof" \
 f6cd203ba261dd073dc0462cbaf0e4e0f9cae3132eb2ffe984eb52b4b8de33e5 "$sourceproof" \
 927aa80e220e41436c8d9836c9ba1ffa8679e3a51a3eed53adc381552866d83d "$old" \
 0c6daa5bc3f60a8eff2957e05973f47450bc8a6f7a797afb308f475381e63f7e "$oldmaster" \
 c5bf44ec968d6eda1025ce8beecaa9335754597ed9cc00e2e084c50a6b089c49 "$cache" \
 bbadb64bd5dcd12f289a2624b7f1fee22ec36cee4524b970d56779abe18beecb "$genome" \
 b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d "$base/maple-metadata-proof/clean_native_fileselect_metadata.py" \
 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" \
 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender \
 76d958b2ce33a6a13dbe26cf4447160cc63d8fb463e268f578f15ea08676d47b "$src/e6_author_cached_legacy.py" \
 56c2949f0c74ab2dfa41541831076981e383d33922c4147a28ca1ae323809d57 "$src/e6_original_driver_ledger.py" \
 1c0a71dde01eb9a5883c18f928455b4354173fdfafe3550b7369ebe3e41c5675 "$src/e6_surface.py" \
 b3d45030e79f04ecec57a241835e026b5f99fdb8797db7e095d2ef6bff6aae5d "$src/e6_material.py" \
 e71dc2d276a36a4ddebf4b046f4e148520d2cebd1d4ba07de84ec9edc0bd6b57 "$src/e6-pure-expected.json" \
 ba930e4eb1014184bd7ffbc963f3ae1683af51f1a9934c6d1fee382f6ae75e0d "$prior/e6_persistent_transform_proof.py" \
 2c448f0f3f04eb98181ead54ddda7f814bcc27fb6fdebc882f5f9345e83e895d "$prior/e6_transform_authority.py" \
 ec5c4b40f091acc76773251a12c0f0fa24db2cc4810e4fede14b95678a584bcc "$prior/e6_reopen_saved_source.py" \
 6fc23d1d9dbc0f418abf7b36228c30e6b9e103385345fcb5379ad0e0e781312f "$prior/guard_e6_reopen_saved_source.sh" \
 9b9aa8b9c3945b2453fe0b8a075f7387132f1a9d2361e4284900d422103a9092 "$held/native.log" \
 aa86c459268ead7d6ac335cdaa49ae2c9b30a326e6b87d1d6b70f273ed47aa0b "$held/Root-Actual-Reopen-Timeout.json" \
 f6cd203ba261dd073dc0462cbaf0e4e0f9cae3132eb2ffe984eb52b4b8de33e5 "$held/independent-persistent-transform-proof.json" \
 4cf67d0cd895a71d0b9fdac14bb5aee2c64e10bb91270dad0f04e650fc8aed29 "$composed/e6_saved_source_composable.py" \
 a450882d10eb325a555508dfc11d855a93eaafd34cfabd14d4192c9304faceb2 "$composed/assemble_e6_composable.py" \
 5d18fe1fc3e0ef59e1ab88acbbecf6ff165fefe156bc71c0af6a5b5ff2b808d6 "$composed/guard_e6_composable.sh" \
 28d833370d28f68ce0492bf5a5fd01054f848f7b5b1f3a0c700bd9a303bc964d "$oldphase/baseline/proof.json" \
 f79eb9c055cfef746a17f3a61eab34c40737f090a7b51e3bf763edc399ff80c6 "$oldphase/static/proof.json" \
 f62e1a4924120bc683b80d3afce5263a6d26e33770f2625237984c4a523db2f5 "$oldphase/phase-a/native.log" \
 540235d8e6e160e8042cb2c9b85e0cdc1a71f97538ae8a3fa43ecdee001efd37 "$here/e6_per_date_reopen.py" \
 4366123e0d210c7e521752e247f288649c17e7611d0ee7a180a8cdd09f8dbbfd "$here/assemble_e6_per_date.py" | sha256sum --strict -c -
for f in "$localcache"/{cache-receipt.json,root-full.f32,rind-curls.f32,phase-primary.raw,phase-neighbor.raw};do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' a777ea63e34158ad3b12c4f2037126299d07eab3cf491af8dd0b86e96f22b09d "$localcache/cache-receipt.json" 48f7fc170bd38336186fbcf0f5d1dc3ad2ea121da828782703f690280695c37c "$localcache/root-full.f32" 14e954ce0c246cf95ad47370c963d5c732a654073a1a3e441447365f85535a92 "$localcache/rind-curls.f32" 1bdca16ed96f4ad26803cf75f308909eceedb41dba5cc7206169ea1774efd1ab "$localcache/phase-primary.raw" 7a835f77563e0679490bf6b07b02d706cf60a42fdbc5cdc1d80bc47cae79fc54 "$localcache/phase-neighbor.raw"|sha256sum --strict -c -
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
cmp "$sourceproof" "$held/independent-persistent-transform-proof.json"
test ! -e "$held/native-reopen.json"
test ! -e "$oldphase/phase-a/proof.json"&&test ! -e "$oldphase/phase-b"&&test ! -e "$oldphase/restore"
wroot="$base/rainbow-eucalyptus/native-e6-per-date-reopen-v1";w="$wroot/$mode"
if [ "$mode" = f043 ];then test ! -e "$wroot"&&test ! -L "$wroot";mkdir -m700 "$wroot";else test -d "$wroot"&&test ! -L "$wroot";fi
# Every earlier actual native proof must be complete, on same master, with
# exact hash chain; latest predecessor explicitly pinned by root's next slot.
python3 -B - "$wroot" "$mode" "$prev" <<'PY'
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]);mode,prev=sys.argv[2:];modes=('f043','f085','f241','f261','f423','f506','f593','f672','f696','restore');before='f79eb9c055cfef746a17f3a61eab34c40737f090a7b51e3bf763edc399ff80c6'
for m in modes[:modes.index(mode)]:
 p=root/m/'proof.json';assert p.is_file()and not p.is_symlink()
 q=json.loads(p.read_bytes());assert q['complete']and q['mode']==m and q['native_sha256']=='98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d'and q['source_author_sha256']=='9c2734d0fb9e8033f9c05df8ead9996ed364f37f8cb92f558ddb3c55a4ab8e38'and q['previous_receipt_sha256']==before and q['accepted_original_baseline_sha256']=='28d833370d28f68ce0492bf5a5fd01054f848f7b5b1f3a0c700bd9a303bc964d' and q['accepted_original_static_sha256']=='f79eb9c055cfef746a17f3a61eab34c40737f090a7b51e3bf763edc399ff80c6' and q['preserved_failed_multidate_log_sha256']=='f62e1a4924120bc683b80d3afce5263a6d26e33770f2625237984c4a523db2f5'
 before=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert before==prev
PY
test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 printf '%s %s\n' 98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d "$master"|sha256sum --strict -c -
 date -u "+E6 exact immutable native source single-date $mode %FT%TZ"
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$here/e6_per_date_reopen.py" -- "$mode" "$prev" "$w/proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
test -s "$w/proof.json"
sha="$(sha256sum "$w/proof.json"|cut -d' ' -f1)"
printf '%s %s\n' 98c7c5ba537bc327183b8c3a075ce9b50cf2c94168c73083fe80e94f58d9fe3d "$master"|sha256sum --strict -c -
sha256sum "$w/proof.json"
if [ "$mode" = restore ];then python3 -B "$here/assemble_e6_per_date.py" "$sha";fi
