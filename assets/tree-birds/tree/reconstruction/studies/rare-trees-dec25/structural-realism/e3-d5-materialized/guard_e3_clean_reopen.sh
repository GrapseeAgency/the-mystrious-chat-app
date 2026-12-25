#!/usr/bin/env bash
# Eucalyptus E3 exact clean derivative independent reopen only; no author/render/retry.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must assign the shared native lane.' >&2;exit 29; }
[ "$#" = 0 ] || exit 30
r="$base/rainbow-eucalyptus/revision-e3"
d="$base/rainbow-eucalyptus/clean-derivative-e3"
o="$base/rainbow-eucalyptus/native-author-guarded-e3/native-reopen.json"
src="$d/Rainbow-Eucalyptus-Native-E3.blend"; clean="$d/metadata-derivative-receipt.json"
guard="$base/no_network_native_exec.py"; rsrc="$r/Source/reopen_native.py"; genome="$r/checks/wood-genome-final.json"
expected=d05c73c576903ae80d16de429464b930fe08f906a6aada6106a9bb4fbb1e2d70
for p in "$src" "$clean" "$o" "$guard" "$rsrc" "$genome" "$r/checks/source-checkpoint.json" /usr/bin/blender; do test -f "$p" && test ! -L "$p"; done
printf '%s  %s\n' "$expected" "$src" ccb7189c0e8f241dca0310c0dcadbd8eb55b55c5669f5f93bf2a35fb174f9f4d "$o" 84f6ee2d73319f1da36600e9483e55abcbb36507c81f5600054335568c4be1d3 "$r/checks/source-checkpoint.json" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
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
assert m['source_sha256']=='41fe0acc9b09374802b3ff7d5c68477ed088506ab6a433a7123f7ab8fda38d6d' and m['source_bytes']==12302122
assert m['target_sha256']=='d05c73c576903ae80d16de429464b930fe08f906a6aada6106a9bb4fbb1e2d70' and m['target_bytes']==12100514
assert m['source_decoded_sha256']=='627ea4eb13b0b412e27837790aff8881150c5de29109cd56afdb074c3b69dd16'
assert m['target_decoded_sha256']=='b0fa227c22de777615f61a5bb5e6162b96cc9b195a1c31a0125e4aceddd954b0'
assert m['all_other_decoded_bytes_equal'] and m['decoded_compressed_roundtrip_equal'] and m['original_verified_unchanged']
assert m['recognized_private_path_markers_remaining']==0 and m['different_decoded_bytes']==82 and m['sdna_verified']['field']=='dir[1090]'
PY
test "$(df -B1 --output=avail "$base" | tail -1)" -gt 2000000000
w="$base/rainbow-eucalyptus/native-reopen-clean-e3";test ! -e "$w" && test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+E3 exact clean independent native reopen %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup --background "$src" --threads 2 --python-exit-code 17 -P "$rsrc" -- eucalyptus "$genome" "$w/reopen-clean.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Failed to |Traceback' "$w/native.log" || exit 87
test -s "$w/reopen-clean.json"
printf '%s  %s\n' "$expected" "$src"|sha256sum -c -
python3 -B - "$o" "$w/reopen-clean.json" "$expected" <<'PY'
import json,sys
a,b=[json.load(open(p))for p in sys.argv[1:3]]
assert a['verified'] and b['verified'] and b['sha256']==sys.argv[3] and b['exact_bytes']==12100514
# Same stock strict verifier on byte-equivalent authored data, not a weaker validator.
assert {k:v for k,v in a.items()if k not in ('sha256','exact_bytes')}=={k:v for k,v in b.items()if k not in ('sha256','exact_bytes')}
PY
sha256sum "$src" "$clean" "$w/reopen-clean.json" "$r/checks/source-checkpoint.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
