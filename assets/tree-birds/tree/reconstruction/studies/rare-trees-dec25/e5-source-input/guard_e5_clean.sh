#!/usr/bin/env bash
# Exact E5 independent clean stock reopen, same existing successful cache-bound verifier, no author/render or cap changes.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must assign the shared native lane.' >&2;exit 29; }
[ "$#" = 2 ] || exit 30
expected="$1";metadata_sha="$2";[[ "$expected" =~ ^[a-f0-9]{64}$ && "$metadata_sha" =~ ^[a-f0-9]{64}$ ]] || exit 30
r="$base/rainbow-eucalyptus/revision-e5"
d="$base/rainbow-eucalyptus/native-author-e5-neutral"
o="$base/rainbow-eucalyptus/native-author-guarded-e5/native-reopen.json"
orig="$base/rainbow-eucalyptus/native-author-guarded-e5/Rainbow-Eucalyptus-Native-E5.blend"
src="$d/Rainbow-Eucalyptus-Native-E5.blend";clean="$d/metadata-only.json"
guard="$base/no_network_native_exec.py";rsrc="$r/Source/reopen_native.py";genome="$r/checks/wood-genome-final.json"
expect="$base/rainbow-eucalyptus/e5-pure-expectations/source-expectations.json"
cache_sha=c5bf44ec968d6eda1025ce8beecaa9335754597ed9cc00e2e084c50a6b089c49
manifest="$r/checks/source-checkpoint.json"
for p in "$src" "$clean" "$o" "$orig" "$guard" "$rsrc" "$genome" "$manifest" "$expect" "${expect%/*}/phase-primary.raw" "${expect%/*}/phase-neighbor.raw" /usr/bin/blender; do test -f "$p" && test ! -L "$p"; done
printf '%s  %s\n' "$expected" "$src" "$metadata_sha" "$clean" 6cac4bac6511f3d9cc649094a035e7cc9c6ebf4fec48e8dd331d06ec76985146 "$orig" fb2cf1ce0c61c84a983b27845eadf8a406950dc11f362a379e16a5a06e3d9c4f "$o" dea7189c66689cc8cf35ef335155daa24282644edce269f0c50fea053b77179a "$manifest" "$cache_sha" "$expect" 34e7a24df9dcea06f5cd0b06d3796ba956dfd66f08a467de453b73468fad69ef "${expect%/*}/phase-primary.raw" 9e84c378a64885e67ce93522f3b644759ebae15e165df3489739b6dcabae64ae "${expect%/*}/phase-neighbor.raw" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
python3 -B - "$r" "$clean" "$src" "$expected" <<'PY'
import json,hashlib,sys
from pathlib import Path
r=Path(sys.argv[1]);q=json.loads((r/'checks/source-checkpoint.json').read_bytes())
assert q['phase']=='revision-e5'and len(q['paths'])==16
for x in q['paths']:
 p=Path(x['path']);assert not p.is_absolute() and '..' not in p.parts
 t=r/p;assert t.is_file() and not t.is_symlink()
 b=t.read_bytes();assert len(b)==x['bytes']and hashlib.sha256(b).hexdigest()==x['sha256']
m=json.loads(Path(sys.argv[2]).read_bytes())
assert m['source_sha256']=='6cac4bac6511f3d9cc649094a035e7cc9c6ebf4fec48e8dd331d06ec76985146'and m['source_bytes']==18182266
assert m['target_sha256']==sys.argv[4] and m['target_bytes']==Path(sys.argv[3]).stat().st_size
assert m['source_decoded_sha256']=='33a45b0c3d1bc3d57a9e193e623f60b24049feba25b4ad895ec9e9caa7cde5f1'
assert m['target_decoded_sha256']=='5fb69d4e6f8414bbf47f0fd98324312547ff8490940a4dbe8b1d8641db3d9bc9'
assert m['source_decoded_bytes']==m['target_decoded_bytes']==97615982
assert m['all_other_decoded_bytes_equal'] and m['decoded_compressed_roundtrip_equal'] and m['original_verified_unchanged']
assert m['recognized_private_path_markers_remaining']==0 and m['different_decoded_bytes']==82 and m['sdna_verified']['field']=='dir[1090]' and m['sdna_verified']['decoded_file_byte_offset']==171624
assert m['unchanged_generic_blender_factory_render_path']['value']=='/tmp/'
PY
test "$(stat -c%s "$expect")" = 29865020
test "$(df -B1 --output=avail "$base" | tail -1)" -gt 2000000000
w="$base/rainbow-eucalyptus/native-reopen-clean-e5";test ! -e "$w" && test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+E5 exact same cache-bound clean independent native reopen %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup --background "$src" --threads 2 --python-exit-code 17 -P "$rsrc" -- eucalyptus "$genome" "$w/reopen-clean.json" "$expect" "$cache_sha"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Failed to |Traceback' "$w/native.log" || exit 87
test -s "$w/reopen-clean.json"
printf '%s  %s\n' "$expected" "$src"|sha256sum -c -
python3 -B - "$o" "$w/reopen-clean.json" "$expected" "$src" <<'PY'
import json,sys
from pathlib import Path
a,b=[json.load(open(p))for p in sys.argv[1:3]]
assert a['verified'] and b['verified'] and b['sha256']==sys.argv[3] and b['exact_bytes']==Path(sys.argv[4]).stat().st_size
assert {k:v for k,v in a.items()if k not in ('sha256','exact_bytes')}=={k:v for k,v in b.items()if k not in ('sha256','exact_bytes')}
PY
sha256sum "$src" "$clean" "$w/reopen-clean.json" "$manifest" "$expect" >"$w/EXACT_OUTPUTS.sha256"
cat "$w/EXACT_OUTPUTS.sha256"
