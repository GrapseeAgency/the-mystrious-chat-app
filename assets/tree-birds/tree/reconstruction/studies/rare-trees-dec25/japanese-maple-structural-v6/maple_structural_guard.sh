#!/usr/bin/env bash
# Japanese Maple V6 additive author and independent reopen. No render, no retry.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must explicitly assign native lane.' >&2;exit 29; }
[ "$#" = 3 ] || exit 30
master="$1"; donor="$2"; source="$3"; guard="$base/no_network_native_exec.py"
for p in "$master" "$donor" "$source" "$guard" /usr/bin/blender; do test -f "$p" && test ! -L "$p";done
printf '%s  %s\n' fb6bb918c1dc1f1ceffcc068078d0830ee2fa83c31fea318b7ebc754a7d72012 "$master" d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b "$donor" 2c668d42ff4a6f8227c65f105db61aaa3665ab8b341e44ead5f9f64e03c4b7cf "$source" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
test "$(df -B1 --output=avail "$base" | tail -1)" -gt 2000000000
work="$base/japanese-maple/native-author-guarded-structural-v6";test ! -e "$work" && test ! -L "$work"
test -d "$base/japanese-maple" && test ! -L "$base/japanese-maple"
mkdir -m700 "$work";mkdir -m700 "$work"/{home,tmp,config,cache}
out="$work/Japanese-Maple-Structural-V6.blend"
runner() {
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
(
 flock -w 260 9
 date -u '+Japanese Maple V6 native author-only %FT%TZ'
 runner 120s --background "$master" --threads 2 --python-exit-code 17 -P "$source" -- author "$donor" "$out" "$work/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$work/author.log" 2>&1
test -s "$out";test -s "$work/author-proof.json"
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted' "$work/author.log" || exit 87
(
 flock -w 260 9
 date -u '+Japanese Maple V6 independent native reopen %FT%TZ'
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
PY
sha256sum "$out" "$work/author-proof.json" "$work/reopen-proof.json" >"$work/EXACT_OUTPUTS.sha256"
cat "$work/EXACT_OUTPUTS.sha256"
