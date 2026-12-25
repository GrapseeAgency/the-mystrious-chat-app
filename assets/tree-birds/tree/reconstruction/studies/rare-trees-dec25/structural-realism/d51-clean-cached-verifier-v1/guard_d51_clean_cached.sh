#!/usr/bin/env bash
# D5.1 distinct cache-bound exact clean verification; original 75s hold untouched. No author/render/retry/transfer/cap change.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must assign the shared native lane.' >&2;exit 29; }
[ "$#" = 0 ] || exit 30
r="$base/colorado-blue-spruce/revision-d5-1"
d="$base/colorado-blue-spruce/clean-derivative-d5-1"
o="$base/colorado-blue-spruce/native-author-guarded-d5-1/native-reopen.json"
src="$d/Colorado-Blue-Spruce-Native-D5-1.blend"; clean="$d/metadata-derivative-receipt.json"
here="$(cd "$(dirname "$0")" && pwd)";guard="$base/no_network_native_exec.py";rsrc="$here/reopen_d51_cached.py";vsrc="$here/verify_d51_cached.py";prep="$here/prepare_d51_cache.py";genome="$r/checks/wood-genome-final.json";oldfailure="$base/colorado-blue-spruce/native-reopen-clean-d5-1/native.log"
expected=ca6a77d83f63a0509f719192b825d6027e07dfd3284691b430a63143587f5240
for p in "$src" "$clean" "$o" "$guard" "$rsrc" "$vsrc" "$prep" "$oldfailure" "$genome" "$r/checks/source-checkpoint.json" /usr/bin/blender; do test -f "$p" && test ! -L "$p"; done
printf '%s  %s\n' "$expected" "$src" 131d7c561fab88f211aa94f5679e9118010dfe71a8cf19bd548efe81562d3b69 "$prep" 6bbec7e6c22d88234a780a4de3fd9557b08bed1e69d6d58f7a6fdaaa677a1e78 "$vsrc" cd81559a75adf2015679065ceb6a8a68451d7a509560d939cc09f939a16cd5fb "$rsrc" 7a4a8b196589236dd033d26ea71e0865f794374f7454bd965f60fb06f9343b05 "$oldfailure" 8f83107ee0c31b7ed698c920264ff588e4a7061bb0f6735321cb91b9a6ade3c4 "$clean" b0255ed1b030fde0a557ba6a2c5248c56e875c7a3317899c9f33660ee877a1eb "$o" 1cd4c25d6c8cf7fdd99fdf70427718d3a7e206ff1e06cdcdce9defea65916e98 "$r/checks/source-checkpoint.json" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
python3 -B - "$r" "$clean" <<'PY'
import json,hashlib,sys
from pathlib import Path
r=Path(sys.argv[1]); q=json.loads((r/'checks/source-checkpoint.json').read_bytes())
assert len(q['paths'])==12
for x in q['paths']:
 p=Path(x['path']);assert not p.is_absolute() and '..' not in p.parts
 t=r/p;assert t.is_file() and not t.is_symlink()
 b=t.read_bytes();assert len(b)==x['bytes']and hashlib.sha256(b).hexdigest()==x['sha256']
m=json.loads(Path(sys.argv[2]).read_bytes())
assert m['source_sha256']=='e49b3e6f26aa4664650d5c880183b21e404370d015106aa229f032aaf3528875' and m['source_bytes']==24210876
assert m['target_sha256']=='ca6a77d83f63a0509f719192b825d6027e07dfd3284691b430a63143587f5240' and m['target_bytes']==24209925
assert m['source_decoded_sha256']=='b1381f251188da505d318cc538522f9bb709e61aaf982cd6ad11f25441ad9b06'
assert m['target_decoded_sha256']=='45358f8c09b962fdd3fce22e646b17a872dc441bd6b0371ac425d1d82724bccc'
assert m['all_other_decoded_bytes_equal'] and m['all_other_151_compressed_frames_equal'] and m['original_verified_unchanged']
assert m['source_decoded_bytes']==m['target_decoded_bytes']==289834518 and m['source_max_admitted_frame_bytes']==2097152
assert m['recognized_private_path_markers_remaining']==0 and m['unchanged_generic_scene_factory_render_path'] and m['native_reopen_required'] and m['sdna_verified']['field']=='dir[1090]'
assert m['sdna_verified']['decoded_file_byte_offset']==171624 and m['sdna_verified']['field_bytes']==1090
PY
test "$(df -B1 --output=avail "$base" | tail -1)" -gt 2000000000
w="$base/colorado-blue-spruce/native-reopen-clean-d5-1-cached-v1";test ! -e "$w" && test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
expect="$w/source-expectations.json"
# Local pure exact source expected computation; no native, no transfer.
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /usr/bin/python3 -B "$prep" "$r" "$expect" >"$w/source-cache-proof.log"
test "$(stat -c%s "$expect")" = 23068128
printf '%s  %s\n' '8ec617390c2a30d5d51a8b940ebdc80447e7b32257190f607ed51f6792082801' "$expect" | sha256sum -c -
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+D5.1 cache-bound exact clean independent native reopen %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup --background "$src" --threads 2 --python-exit-code 17 -P "$rsrc" -- spruce "$genome" "$w/reopen-clean.json" "$expect"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Failed to |Traceback' "$w/native.log" || exit 87
test -s "$w/reopen-clean.json"
printf '%s  %s\n' "$expected" "$src"|sha256sum -c -
python3 -B - "$o" "$w/reopen-clean.json" "$expected" <<'PY'
import json,sys
a,b=[json.load(open(p))for p in sys.argv[1:3]]
assert a['verified'] and b['verified'] and b['sha256']==sys.argv[3] and b['exact_bytes']==24209925
# Same stock strict verifier on byte-equivalent authored data, not a weaker validator.
assert {k:v for k,v in a.items()if k not in ('sha256','exact_bytes')}=={k:v for k,v in b.items()if k not in ('sha256','exact_bytes')}
PY
sha256sum "$src" "$clean" "$w/reopen-clean.json" "$r/checks/source-checkpoint.json" "$expect" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
