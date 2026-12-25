#!/usr/bin/env bash
# Exact V9.1 source-cache additive native structural author/reopen, root-assigned lane only.
# Preserves V8.1, prior native evidence, all original clocks and source refs.
# No render or retries; original stock no-network resource caps unchanged.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must assign the native lane.' >&2;exit 29; }
[ "$#" = 0 ] || exit 30
here="$(cd "$(dirname "$0")" && pwd)"
master="$base/japanese-maple/native-author-guarded-structural-v8-1/Japanese-Maple-Structural-V8-1.blend"
donor="$base/japanese-maple/maple-native-author-input.json"
old="$base/japanese-maple-structural-v7/author_structural_maple.py"
oldproof="$base/japanese-maple/native-reopen-structural-v7-clean/reopen-proof.json"
v81="$base/japanese-maple-structural-v8-1/maple_v8_author.py";v81skin="$base/japanese-maple-structural-v8-1/maple_v8_skin.py";v81audit="$base/japanese-maple-structural-v8-1/maple_v8_forensic.py"
v81proof="$base/japanese-maple/native-author-guarded-structural-v8-1/reopen-proof.json"
hold="$base/japanese-maple/native-structural-scout-v81-import-fixed/root-adult-matched-v81-import-fixed"
source="$here/maple_v9_author_cached.py";cache="$base/japanese-maple/v9-exact-source-poses-local/expected-f32.raw";numeric="$base/japanese-maple/native-numeric-diagnostic-v9/numeric-proof.json";failure="$base/japanese-maple/native-author-guarded-structural-v9/author.log";core="$here/maple_v9_skin.py";mat="$here/maple_v9_material.py";grass="$here/maple_v9_grass.py";audit="$here/maple_v9_forensic.py";pure="$here/forensic-source-expected.json"
pure_sha=f391748e56e5357bc31c615b03068472a9f7cb387ff63b46dcba74538d32685b
guard="$base/no_network_native_exec.py";helper="$base/maple-metadata-proof/clean_native_fileselect_metadata.py"
for p in "$master" "$donor" "$old" "$oldproof" "$v81" "$v81skin" "$v81audit" "$v81proof" "$hold/native-exposures.jsonl" "$hold/root-adult-matched-v81-import-fixed-f0366.png" "$source" "$cache" "$numeric" "$failure" "$core" "$mat" "$grass" "$audit" "$pure" "$guard" "$helper" /usr/bin/blender;do test -f "$p" && test ! -L "$p";done
printf '%s  %s\n' \
 022dd04b84542f162e585c230ed701800a3e3f1e890415ec563d4f8a83e35dce "$master" \
 d736387b4351199787e559cde7b13ef6c6ee1ee411cbbf667b8545fa3ec5892b "$donor" \
 275e22fff5942cf7ed72a74814072051d5f52e370d8c1e2ed3ec433b66802ec2 "$old" \
 34f240e0c6cbb13aeddb3949a17482ceeb707ad4d23000d947de58805c6a7d90 "$oldproof" \
 e02561c2925dce0cd32c938b65491fca18ec2c02029a77b88643d3f98d271171 "$v81" \
 d64c801f3cb741f2b35e1a07bfed7876fcb2f81f4824f303f5fac0656c3c45ba "$v81skin" \
 878573ae6e91d39cb2587b438bb6d4c654ae6583edb1e9dcd47264644385d43b "$v81audit" \
 6b8f986466aab46a4e96822bd1899c154dcd3cafafa9c8b5b6176f893cc8d764 "$v81proof" \
 f6fd11d203dda76a69f0cb9f8077076b5702bd66f30e76c325c67240dd957671 "$hold/native-exposures.jsonl" \
 d532c53d3c821714dcf769cbcaf2a666d9ebd699b0c0f2160986273ecd7717ee "$hold/root-adult-matched-v81-import-fixed-f0366.png" \
 1c38d814038e9bb55ac4ac8d971c67b7600e29062ff5dce3484fd0f22599d04c "$source" \
 e0d3968b3ec330d69f193c4fca59f2841d8a7a28c06b32cfc79aad8f4103bcb8 "$cache" \
 9ce23ec66b5e5f0f97c88bdcb8452219deb3da3d626ad9d2339170d85202ee19 "$numeric" \
 718bbb3ea19fc3cb5ea7a362b889256bae1c8c78f02cef5e66844921e7529adf "$failure" \
 fa1fe0bc0b6ac13b6323c9fd685177d752b92adf52ecd84093b41713176216a9 "$core" \
 59ae87047411c90e7c36630544fe0f7d31aefc798fc704040d99b4bd0312b2da "$mat" \
 484718a547435e32e0f45f51762b796f80be3a3e03f5dd769be2883e428af6ea "$grass" \
 fe599606178b7b50cb72685f5235496d4c68fb1f819bce245ef60e7d9e1734bf "$audit" "$pure_sha" "$pure" \
 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" \
 b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d "$helper" \
 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/japanese-maple/native-author-guarded-structural-v9-1";test ! -e "$w" && test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
out="$w/Japanese-Maple-Structural-V9-1.blend"
# Recompute exact immutable stored V8.1 and original V7 geometry in a
# separate pure source step, require exact expected receipt bytes.
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B "$audit" "$base" > "$w/forensic-source-audit.json"
printf '%s %s\n' "$pure_sha" "$w/forensic-source-audit.json"|sha256sum -c -
cmp "$pure" "$w/forensic-source-audit.json"
runner(){
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1;shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
(
 flock -w 260 9
 date -u '+Japanese Maple V9.1 exact-cache additive native author-only %FT%TZ'
 runner 120s --background "$master" --threads 2 --python-exit-code 17 -P "$source" -- author "$donor" "$old" "$oldproof" "$v81" "$v81proof" "$pure" "$pure_sha" "$cache" "$numeric" "$out" "$w/author-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/author.log" 2>&1
test -s "$out" && test -s "$w/author-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Failed to |Traceback' "$w/author.log" || exit 87
(
 flock -w 260 9
 date -u '+Japanese Maple V9.1 exact independent native reopen %FT%TZ'
 runner 75s --background "$out" --threads 2 --python-exit-code 17 -P "$source" -- verify "$donor" "$old" "$oldproof" "$v81" "$v81proof" "$pure" "$pure_sha" "$cache" "$numeric" "$w/reopen-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/reopen.log" 2>&1
test -s "$w/reopen-proof.json"
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Failed to |Traceback' "$w/reopen.log" || exit 87
python3 -B - "$w/author-proof.json" "$w/reopen-proof.json" "$out" <<'PY'
import json,sys,hashlib
from pathlib import Path
a,b=[json.loads(Path(p).read_bytes())for p in sys.argv[1:3]]
with Path(sys.argv[3]).open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
assert a['native_sha256']==b['native_sha256']==h and b['independent_reopen']
assert {k:v for k,v in b.items()if k not in ('independent_reopen','actual_independently_reconstructed_pose_witnesses','actual_root_growth_and_season_readback')}==a
assert len(b['actual_independently_reconstructed_pose_witnesses'])==5 and len(b['actual_root_growth_and_season_readback'])==7
PY
printf '%s %s\n' 022dd04b84542f162e585c230ed701800a3e3f1e890415ec563d4f8a83e35dce "$master"|sha256sum -c -
sha256sum "$out" "$w/forensic-source-audit.json" "$w/author-proof.json" "$w/reopen-proof.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
