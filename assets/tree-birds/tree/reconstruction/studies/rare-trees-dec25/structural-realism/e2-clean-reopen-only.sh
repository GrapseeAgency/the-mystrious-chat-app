#!/usr/bin/env bash
# Eucalyptus E2 exact clean derivative independent reopen only; no author/render/retry.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must assign the shared native lane.' >&2;exit 29; }
[ "$#" = 0 ] || exit 30
r="$base/rainbow-eucalyptus/revision-e2"
d="$base/rainbow-eucalyptus/clean-derivative-e2"
o="$base/rainbow-eucalyptus/native-author-guarded-e2/native-reopen.json"
src="$d/Rainbow-Eucalyptus-Native-E2.blend"; clean="$d/metadata-derivative-receipt.json"
guard="$base/no_network_native_exec.py"; rsrc="$r/Source/reopen_native.py"; genome="$r/checks/wood-genome-final.json"
expected=b70a96de85a043d8ef655b773ed42ebc6c1259adba78b00a3ab7d7ec2611173b
for p in "$src" "$clean" "$o" "$guard" "$rsrc" "$genome" "$r/checks/source-checkpoint.json" /usr/bin/blender; do test -f "$p" && test ! -L "$p"; done
printf '%s  %s\n' "$expected" "$src" 24d9ee0e51eaa34869d5ba2883e5b74c1b8c6a3829d7f9e53111b8351e62525f "$o" 7734169655018ee2fe2c41344c546da61c4227d5a44588698386dda77d38d7f9 "$r/checks/source-checkpoint.json" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
python3 -B - "$r" "$clean" <<'PY'
import json,hashlib,sys
from pathlib import Path
r=Path(sys.argv[1]); q=json.loads((r/'checks/source-checkpoint.json').read_bytes())
assert len(q['paths'])==10
for x in q['paths']:
 p=Path(x['path']);assert not p.is_absolute() and '..' not in p.parts
 t=r/p;assert t.is_file() and not t.is_symlink()
 b=t.read_bytes();assert len(b)==x['bytes']and hashlib.sha256(b).hexdigest()==x['sha256']
m=json.loads(Path(sys.argv[2]).read_bytes())
assert m['source_sha256']=='88f3cc5b36fd4fce746c44246d10856e84c7cfac3e915adb3fdfa024e1825ff9' and m['source_bytes']==7799012
assert m['target_sha256']=='b70a96de85a043d8ef655b773ed42ebc6c1259adba78b00a3ab7d7ec2611173b' and m['target_bytes']==7638581
assert m['source_decoded_sha256']=='c0fd720e18f5f1a246c8b90a998b3bfae7263408c4d923798e3b2110ca90ad3b'
assert m['target_decoded_sha256']=='c42ec4c765bd6edb5e326556d29016a31d44823d2b00b4fc2aa3e9e6cbd04e38'
assert m['all_other_decoded_bytes_equal'] and m['decoded_compressed_roundtrip_equal'] and m['original_verified_unchanged']
assert m['recognized_private_path_markers_remaining']==0 and m['different_decoded_bytes']==82 and m['sdna_verified']['field']=='dir[1090]'
PY
test "$(df -B1 --output=avail "$base" | tail -1)" -gt 2000000000
w="$base/rainbow-eucalyptus/native-reopen-clean-e2";test ! -e "$w" && test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+E2 exact clean independent native reopen %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup --background "$src" --threads 2 --python-exit-code 17 -P "$rsrc" -- eucalyptus "$genome" "$w/reopen-clean.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Failed to |Traceback' "$w/native.log" || exit 87
test -s "$w/reopen-clean.json"
printf '%s  %s\n' "$expected" "$src"|sha256sum -c -
python3 -B - "$o" "$w/reopen-clean.json" "$expected" <<'PY'
import json,sys
a,b=[json.load(open(p))for p in sys.argv[1:3]]
assert a['verified'] and b['verified'] and b['sha256']==sys.argv[3] and b['exact_bytes']==7638581
# Same stock strict verifier on byte-equivalent authored data, not a weaker validator.
assert {k:v for k,v in a.items()if k not in ('sha256','exact_bytes')}=={k:v for k,v in b.items()if k not in ('sha256','exact_bytes')}
PY
sha256sum "$src" "$clean" "$w/reopen-clean.json" "$r/checks/source-checkpoint.json" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
