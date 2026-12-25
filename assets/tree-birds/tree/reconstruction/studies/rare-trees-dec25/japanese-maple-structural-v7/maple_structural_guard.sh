#!/usr/bin/env bash
# Japanese Maple V7 mapped native ancestry additive author and independent reopen. No render, no retry.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must explicitly assign native lane.' >&2;exit 29; }
[ "$#" = 3 ] || exit 30
master="$1"; donor="$2"; source="$3"; guard="$base/no_network_native_exec.py"
here="$(cd "$(dirname "$0")" && pwd)"; audit="$here/inspect_maple_v5_mapping.py"; helper="$base/maple-metadata-proof/clean_native_fileselect_metadata.py"
failed="$base/japanese-maple/native-author-guarded-structural-v6/author.log"
for p in "$master" "$donor" "$source" "$audit" "$helper" "$failed" "$guard" /usr/bin/blender; do test -f "$p" && test ! -L "$p";done
printf '%s  %s\n' fb6bb918c1dc1f1ceffcc068078d0830ee2fa83c31fea318b7ebc754a7d72012 "$master" d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b "$donor" 275e22fff5942cf7ed72a74814072051d5f52e370d8c1e2ed3ec433b66802ec2 "$source" bf97ac361b08e79c63ff37a84b63ea7a67ea8f21a401bff5a090bfbb5e4599d2 "$audit" b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d "$helper" 20e54810eaee2acfcf21cd8787226450d0a481fdff1ea9aebba3b2c0af6c6185 "$failed" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
test "$(df -B1 --output=avail "$base" | tail -1)" -gt 2000000000
work="$base/japanese-maple/native-author-guarded-structural-v7";test ! -e "$work" && test ! -L "$work"
test -d "$base/japanese-maple" && test ! -L "$base/japanese-maple"
mkdir -m700 "$work";mkdir -m700 "$work"/{home,tmp,config,cache}
out="$work/Japanese-Maple-Structural-V7.blend"
# Source-only exact native SDNA proof on all 1040 ancestry rows and actual pose partitions, before native.
python3 -B "$audit" "$master" "$donor" "$helper" "$source" >"$work/forensic-source-audit.json"
test -s "$work/forensic-source-audit.json"
runner() {
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
(
 flock -w 260 9
 date -u '+Japanese Maple V7 native author-only %FT%TZ'
 runner 120s --background "$master" --threads 2 --python-exit-code 17 -P "$source" -- author "$donor" "$out" "$work/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$work/author.log" 2>&1
test -s "$out";test -s "$work/author-proof.json"
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted' "$work/author.log" || exit 87
(
 flock -w 260 9
 date -u '+Japanese Maple V7 independent native reopen %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$source" -- verify "$donor" "$work/reopen-proof.json"
) 9>/tmp/anuxeve-native.lock >"$work/reopen.log" 2>&1
test -s "$work/reopen-proof.json"
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted' "$work/reopen.log" || exit 87
python3 -B - "$work/author-proof.json" "$work/reopen-proof.json" "$out" <<'PY'
import json,sys,hashlib
from pathlib import Path
a,b=[json.loads(Path(p).read_text())for p in sys.argv[1:3]]
with Path(sys.argv[3]).open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert a['native_sha256']==b['native_sha256']==h and b['independent_reopen']
assert a['leaves_sha256']==b['leaves_sha256'] and a['revised_wood_sha256']==b['revised_wood_sha256']
assert a['stable_axes']==b['stable_axes']==1040 and a['untouched_v4_fan_axes']==b['untouched_v4_fan_axes']==60
assert a['untouched_v4_pose_sha256']==b['untouched_v4_pose_sha256']=='4c05a2fde8aa35012905d7fa393af5262efa74a8f2932ca00a5c9b8398a112f2'
PY
sha256sum "$out" "$work/forensic-source-audit.json" "$work/author-proof.json" "$work/reopen-proof.json" >"$work/EXACT_OUTPUTS.sha256"
cat "$work/EXACT_OUTPUTS.sha256"
