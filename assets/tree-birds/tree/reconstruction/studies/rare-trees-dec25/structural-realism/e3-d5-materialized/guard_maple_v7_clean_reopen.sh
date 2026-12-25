#!/usr/bin/env bash
# Maple V7 exact portable clean independent reopen only. No render or author. Same native guard.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
[ -n "${RARE_NATIVE_SLOT:-}" ] || exit 29
[ "$#" = 0 ] || exit 30
master="$base/japanese-maple/native-author-structural-v7-neutral/Japanese-Maple-Structural-V7.blend"
metadata="$base/japanese-maple/native-author-structural-v7-neutral/metadata-only.json"
donor="$base/japanese-maple/maple-native-author-input.json";src="$base/japanese-maple-structural-v7/author_structural_maple.py"
original="$base/japanese-maple/native-author-guarded-structural-v7/Japanese-Maple-Structural-V7.blend"
prior="$base/japanese-maple/native-author-guarded-structural-v7/reopen-proof.json";guard="$base/no_network_native_exec.py"
for p in "$master" "$metadata" "$donor" "$src" "$original" "$prior" "$guard" /usr/bin/blender;do [ -f "$p" ]&&[ ! -L "$p" ];done
printf '%s  %s\n' 89d3d3ddeb3754b34eb299332d73e14178a568d82090f9338d1acb8cdd822e96 "$master" 95308d9b279ee15f61ab607a95553ca6afe157aec1c3bb664981e97172f26217 "$metadata" d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b "$donor" 275e22fff5942cf7ed72a74814072051d5f52e370d8c1e2ed3ec433b66802ec2 "$src" 82b6ba14f833f56345fb3bb968dce31ccfe1d9481ae746d5f74d1fd5a369c09f "$original" 769b72bb361268b76d8bfd23d2a3bbf4538317eb2e841f8b6d15876488f87f2d "$prior" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
python3 -B - "$metadata" "$prior" "$master" <<'PY'
from pathlib import Path
import sys,json,hashlib
m,o=[json.loads(Path(x).read_text())for x in sys.argv[1:3]];p=Path(sys.argv[3]);h=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert m['derived_sha256']==h and m['derived_bytes']==p.stat().st_size==7545074 and m['source_sha256']==o['native_sha256'] and m['all_other_decoded_bytes_identical'] and m['decoded_compressed_roundtrip_exact'] and m['original_verified_unchanged']
assert o['independent_reopen']and o['stable_axes']==1040 and o['untouched_v4_fan_axes']==60
PY
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]
w="$base/japanese-maple/native-reopen-structural-v7-clean";[ ! -e "$w" ]&&[ ! -L "$w" ]
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+Maple V7 portable clean independent reopen only %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$src" -- verify "$donor" "$w/reopen-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen.log" 2>&1
[ -s "$w/reopen-proof.json" ]
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Out of memory|Traceback|Error:' "$w/reopen.log" || exit 87
python3 -B - "$prior" "$w/reopen-proof.json" "$master" <<'PY'
from pathlib import Path
import hashlib,json,sys
o,c=[json.loads(Path(x).read_text())for x in sys.argv[1:3]];m=Path(sys.argv[3]);h=hashlib.file_digest(m.open('rb'),'sha256').hexdigest()
assert c['independent_reopen']and c['native_sha256']==h and c['native_bytes']==m.stat().st_size
assert {k:v for k,v in o.items()if k not in ('native_sha256','native_bytes')}=={k:v for k,v in c.items()if k not in ('native_sha256','native_bytes')}
assert c['untouched_v4_pose_sha256']=='4c05a2fde8aa35012905d7fa393af5262efa74a8f2932ca00a5c9b8398a112f2'
PY
sha256sum "$master" "$w/reopen-proof.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
