#!/usr/bin/env bash
# Rainbow Eucalyptus E6 exact source-cache-bound RNA-complete local bark/crest author + independent
# reopen. No render, source overwrite, opaque transfer, retry or cap change.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || exit 29
[ "$#" = 0 ] || exit 30
here="$(cd "$(dirname "$0")" && pwd)"
master="$base/rainbow-eucalyptus/native-author-e5-neutral/Rainbow-Eucalyptus-Native-E5.blend"
old="$base/rainbow-eucalyptus/native-reopen-clean-e5/reopen-clean.json"
orig="$base/rainbow-eucalyptus/native-author-guarded-e5/Rainbow-Eucalyptus-Native-E5.blend"
metadata="$base/rainbow-eucalyptus/native-author-e5-neutral/metadata-only.json"
hold="$base/rainbow-eucalyptus/native-structural-scout-e5/matched-bark-root-f261"
cache="$base/rainbow-eucalyptus/e5-pure-expectations/source-expectations.json";csha=c5bf44ec968d6eda1025ce8beecaa9335754597ed9cc00e2e084c50a6b089c49
g="$base/no_network_native_exec.py";source="$here/e6_author_cached_legacy.py";compat="$here/e6_original_driver_ledger.py";oldauthor="$here/e6_author_cached_rna.py";oldguard="$here/guard_e6_cached_rna.sh";driverdiag="$base/rainbow-eucalyptus/native-driver-diagnostic-e5-for-e6/driver-proof.json";driverlog="$base/rainbow-eucalyptus/native-driver-diagnostic-e5-for-e6/native.log";failedrna="$base/rainbow-eucalyptus/native-author-guarded-e6-cache-rna-v1/author.log";failed="$base/rainbow-eucalyptus/native-author-guarded-e6-cache-v1/author.log";failed_pure="$base/rainbow-eucalyptus/native-author-guarded-e6-cache-v1/pure-source-audit.json";prep="$here/prepare_e6_local_cache.py";surface="$here/e6_surface.py";mat="$here/e6_material.py";pure="$here/e6-pure-expected.json";p_sha=e71dc2d276a36a4ddebf4b046f4e148520d2cebd1d4ba07de84ec9edc0bd6b57
for f in "$master" "$old" "$orig" "$metadata" "$hold/native-exposures.jsonl" "$hold/matched-bark-root-f261-f0261.png" "$cache" "${cache%/*}/phase-primary.raw" "${cache%/*}/phase-neighbor.raw" "$g" "$source" "$compat" "$oldauthor" "$oldguard" "$driverdiag" "$driverlog" "$failedrna" "$failed" "$failed_pure" "$prep" "$surface" "$mat" "$pure" /usr/bin/blender;do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' \
 0c6daa5bc3f60a8eff2957e05973f47450bc8a6f7a797afb308f475381e63f7e "$master" \
 927aa80e220e41436c8d9836c9ba1ffa8679e3a51a3eed53adc381552866d83d "$old" \
 6cac4bac6511f3d9cc649094a035e7cc9c6ebf4fec48e8dd331d06ec76985146 "$orig" \
 e8eac4ea7abd2da6a7fbca6bf583d1845312cfd8112f4981a20c5ece31b6717f "$metadata" \
 2a1d246c8d2c0c68a650344f8b8f8db00ab372a2b0230427a86d6338af4f4f08 "$hold/native-exposures.jsonl" \
 14aa5c54b5079082fbcc402696c0c315b50f3188db269f95541b5db78191dd1a "$hold/matched-bark-root-f261-f0261.png" \
 "$csha" "$cache" \
 34e7a24df9dcea06f5cd0b06d3796ba956dfd66f08a467de453b73468fad69ef "${cache%/*}/phase-primary.raw" \
 9e84c378a64885e67ce93522f3b644759ebae15e165df3489739b6dcabae64ae "${cache%/*}/phase-neighbor.raw" \
 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" \
 76d958b2ce33a6a13dbe26cf4447160cc63d8fb463e268f578f15ea08676d47b "$source" \
 56c2949f0c74ab2dfa41541831076981e383d33922c4147a28ca1ae323809d57 "$compat" \
 46d0129785ff8ada62388174e28484ade8bbba08fd150ae4b5bb65ca71947266 "$oldauthor" \
 aedd3e29de190ee18f45430a0aaaa95f30e823bba0da8151eefb8fe1fbe7b26d "$oldguard" \
 2a35e2cc20752fad14362f2bc825cb50168bad4ffdf6353c9e8894c293de4814 "$driverdiag" \
 5718852e5451be1ed03fa46bb6a4cc6bcb7062fb8dffbd80c3dbd1d6cd9b5737 "$driverlog" \
 6cd70a55395899edd4b1a4116b2dc7514b90c431fd547e93e972f818051e796c "$failedrna" \
 c6a299914573320cdd183369f1f1780d25b85ff41a3f2147ceee2c7bae2c5aea "$failed" \
 "$p_sha" "$failed_pure" \
 0edf2e2c7bbe5a20f629b265842a3144a5974b06f4f8d4ee97a6fab4db49427e "$prep" \
 1c0a71dde01eb9a5883c18f928455b4354173fdfafe3550b7369ebe3e41c5675 "$surface" \
 b3d45030e79f04ecec57a241835e026b5f99fdb8797db7e095d2ef6bff6aae5d "$mat" \
 "$p_sha" "$pure" \
 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/rainbow-eucalyptus/native-author-guarded-e6-cache-legacy-v1";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
out="$w/Rainbow-Eucalyptus-Native-E6.blend"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$surface" "$cache" >"$w/pure-source-audit.json"
printf '%s %s\n' "$p_sha" "$w/pure-source-audit.json"|sha256sum -c -
cmp "$pure" "$w/pure-source-audit.json"
localcache="$base/rainbow-eucalyptus/e6-native-expectations";test -d "$localcache" && test ! -L "$localcache"
# Reuse original exact already staged data; do not recreate or overwrite any cache.
printf '%s %s\n' a777ea63e34158ad3b12c4f2037126299d07eab3cf491af8dd0b86e96f22b09d "$localcache/cache-receipt.json" 48f7fc170bd38336186fbcf0f5d1dc3ad2ea121da828782703f690280695c37c "$localcache/root-full.f32" 14e954ce0c246cf95ad47370c963d5c732a654073a1a3e441447365f85535a92 "$localcache/rind-curls.f32" 1bdca16ed96f4ad26803cf75f308909eceedb41dba5cc7206169ea1774efd1ab "$localcache/phase-primary.raw" 7a835f77563e0679490bf6b07b02d706cf60a42fdbc5cdc1d80bc47cae79fc54 "$localcache/phase-neighbor.raw"|sha256sum -c -
runner(){
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
(
 flock -w 260 9
 date -u '+Eucalyptus E6 exact dormant legacy-preserving additive cortex author-only %FT%TZ'
 runner 120s --background "$master" --threads 2 --python-exit-code 17 -P "$source" -- author "$old" "$cache" "$localcache" "$pure" "$p_sha" "$driverdiag" "$out" "$w/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/author.log" 2>&1
test -s "$out"&&test -s "$w/author-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/author.log"||exit 87
(
 flock -w 260 9
 date -u '+Eucalyptus E6 exact dormant legacy-preserving independent native reopen %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$source" -- verify "$old" "$cache" "$localcache" "$pure" "$p_sha" "$driverdiag" "$w/native-reopen.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen.log" 2>&1
test -s "$w/native-reopen.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/reopen.log"||exit 87
python3 -B - "$w/author-proof.json" "$w/native-reopen.json" "$out" <<'PY'
import json,sys,hashlib
from pathlib import Path
a,b=[json.loads(Path(p).read_bytes())for p in sys.argv[1:3]]
with Path(sys.argv[3]).open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert a['native_sha256']==b['native_sha256']==h and b['independent_reopen']
assert {k:v for k,v in b.items()if k not in ('independent_reopen','actual_root_peel_lifecycle_observations')}==a
assert len(b['actual_root_peel_lifecycle_observations'])==9
c=a['actual_original_and_new_complete_driver_native_proof']
assert c['actual_original_all_driver_count']==17757 and c['actual_original_strict_simple_valid_count']==17731 and c['actual_original_dormant_hidden_non_simple_count']==26 and c['actual_new_strict_simple_valid_count']==5
assert c['actual_original_all_driver_source_sha256']=='cfa69e3875ae3f928bd62a653740744e9c1c7385d256aea71fead374ffa2e447'
assert all(x['exact_dormant_legacy_state']['actual_legacy_count']==26 and x['exact_dormant_legacy_state']['all_original_dormant_radius_drivers_exact_and_unevaluated'] for x in b['actual_root_peel_lifecycle_observations'])
PY
printf '%s %s\n' 0c6daa5bc3f60a8eff2957e05973f47450bc8a6f7a797afb308f475381e63f7e "$master"|sha256sum -c -
sha256sum "$out" "$localcache/cache-receipt.json" "$w/pure-source-audit.json" "$w/author-proof.json" "$w/native-reopen.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
