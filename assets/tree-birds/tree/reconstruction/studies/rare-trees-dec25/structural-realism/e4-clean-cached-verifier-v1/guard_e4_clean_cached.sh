#!/usr/bin/env bash
# Eucalyptus E4 distinct cache-bound strict clean verification. Original 75s held scope untouched; no render/author/cap change/retry.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must assign the shared native lane.' >&2;exit 29; }
[ "$#" = 0 ] || exit 30
r="$base/rainbow-eucalyptus/revision-e4"
d="$base/rainbow-eucalyptus/clean-derivative-e4"
o="$base/rainbow-eucalyptus/native-author-guarded-e4/native-reopen.json"
src="$d/Rainbow-Eucalyptus-Native-E4.blend"; clean="$d/metadata-derivative-receipt.json"
here="$(cd "$(dirname "$0")" && pwd)";guard="$base/no_network_native_exec.py";rsrc="$here/reopen_e4_cached.py";vsrc="$here/verify_e4_cached.py";prep="$here/prepare_e4_cache.py"; genome="$r/checks/wood-genome-final.json";oldfailure="$base/rainbow-eucalyptus/native-reopen-clean-e4/native.log"
expected=5f9f03b8c5159fc613c63c1421d013d4d741b5747b66cd79cd5143b6662482d3
for p in "$src" "$clean" "$o" "$guard" "$rsrc" "$vsrc" "$prep" "$oldfailure" "$genome" "$r/checks/source-checkpoint.json" /usr/bin/blender; do test -f "$p" && test ! -L "$p"; done
printf '%s  %s\n' "$expected" "$src" a01d3d7fb333d94974d3068e3d9f3b4e59a1cf9cedd332568b005bc2f0ce672d "$prep" 9de80bd9f77fc13f583f2d3a93ee44b40c7f2f70f869acab516a63bb8a7ea68c "$vsrc" 22fcca08e374e11c5ecc921610e5f68e08e862609859e5c116b9c06a4fdb7d79 "$rsrc" 7a0eb2ca3b0cf2f8fe49a22849c91d4d4df25ad92e9053e3cfc88e5dfedf05cb "$oldfailure" abed9268229b34ca285294fabf35b967af32361b3b6868f9e6d4ccdcd1842b5f "$clean" 8d50fd3b1af7297d9f783b81936e80cbf9105963080574d18f3e28a8e9693a04 "$o" 881358d50fa1048eef1c166a37b639486fb2e4ef5373d4331181388d971eaf83 "$r/checks/source-checkpoint.json" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
python3 -B - "$r" "$clean" <<'PY'
import json,hashlib,sys
from pathlib import Path
r=Path(sys.argv[1]); q=json.loads((r/'checks/source-checkpoint.json').read_bytes())
assert len(q['paths'])==13
for x in q['paths']:
 p=Path(x['path']);assert not p.is_absolute() and '..' not in p.parts
 t=r/p;assert t.is_file() and not t.is_symlink()
 b=t.read_bytes();assert len(b)==x['bytes']and hashlib.sha256(b).hexdigest()==x['sha256']
m=json.loads(Path(sys.argv[2]).read_bytes())
assert m['source_sha256']=='12aee2af29cbb16e63ee8814f61e838e403a94d6d708e33fba6a29c835f98f2b' and m['source_bytes']==15137671
assert m['target_sha256']=='5f9f03b8c5159fc613c63c1421d013d4d741b5747b66cd79cd5143b6662482d3' and m['target_bytes']==14783845
assert m['source_decoded_sha256']=='d7ed1c7c1c7b3c441b445587215aa63a747bcbe2ea83bd6477026c337d05d369'
assert m['target_decoded_sha256']=='12e02c4ddd3edaeeb5249c3b245fe13ba68d9e2a7335ddfed91ae96fdb7004e3'
assert m['all_other_decoded_bytes_equal'] and m['decoded_compressed_roundtrip_equal'] and m['original_verified_unchanged']
assert m['recognized_private_path_markers_remaining']==0 and m['different_decoded_bytes']==82 and m['sdna_verified']['field']=='dir[1090]'
PY
test "$(df -B1 --output=avail "$base" | tail -1)" -gt 2000000000
w="$base/rainbow-eucalyptus/native-reopen-clean-e4-cached-v1";test ! -e "$w" && test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
expect="$w/source-expectations.json"
# Deterministic source-only computation; no Blender; original 75s native cap
# stays unchanged. This local JSON is not a native master or transfer.
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /usr/bin/python3 -B "$prep" "$r" "$expect" >"$w/source-cache-proof.log"
test "$(stat -c%s "$expect")" = 22913334
printf '%s  %s\n' '4e9a1d1b063d074e214de451b599db91f4c06110de3a4b09ee9725220ab62bf4' "$expect" | sha256sum -c -
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+E4 cache-bound exact clean independent native reopen %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup --background "$src" --threads 2 --python-exit-code 17 -P "$rsrc" -- eucalyptus "$genome" "$w/reopen-clean.json" "$expect"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Failed to |Traceback' "$w/native.log" || exit 87
test -s "$w/reopen-clean.json"
printf '%s  %s\n' "$expected" "$src"|sha256sum -c -
python3 -B - "$o" "$w/reopen-clean.json" "$expected" <<'PY'
import json,sys
a,b=[json.load(open(p))for p in sys.argv[1:3]]
assert a['verified'] and b['verified'] and b['sha256']==sys.argv[3] and b['exact_bytes']==14783845
# Same stock strict verifier on byte-equivalent authored data, not a weaker validator.
assert {k:v for k,v in a.items()if k not in ('sha256','exact_bytes')}=={k:v for k,v in b.items()if k not in ('sha256','exact_bytes')}
PY
sha256sum "$src" "$clean" "$w/reopen-clean.json" "$r/checks/source-checkpoint.json" "$expect" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
