#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25;D="$R/fresh-replay-native-root-lane-v1";P="$R/spruce-github-reconstruction-r1"
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender
N="$R/no_network_official_blender_432_exec.py";S="$D/render_spruce_r551_actual_matched_f43.py";REF="$P/prior-d8-f43-native-exposure-readback.jsonl"
test "$#" -eq 5;version="$1";mh="$2";sh="$3";dh="$4";permit="$5";test "$permit" = ROOT_COORDINATED_SPRUCE_EXACT_STOCK_MATCHED_F43_SCOUT_ONLY
case "$version" in r551);;*)exit 29;;esac
M="$D/spruce-author-$version/fresh-source-native.blend";ST="$D/spruce-stock-static-$version/stock.json";DT="$D/spruce-stock-date-43-$version/stock.json"
check(){ test -f "$1" && test ! -L "$1" && test "$(sha256sum "$1"|cut -d' ' -f1)" = "$2"; }
check "$M" "$mh";check "$ST" "$sh";check "$DT" "$dh";check "$REF" 29f6457f3fc6b017af58c9d0db550722ee5b44a68db4999491df0aab4d0d4242
check "$S" 14e2eeb701c1e593c1de9e4303a4a6f7cf7154f0ef7574de6e35e916358f1de8;check "$N" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
test "$(df -B1 --output=avail "$D"|tail -1)" -gt 4000000000;test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000
O="$D/spruce-$version-actual-matched-f43";test ! -e "$O";mkdir -m700 "$O";mkdir -m700 "$O"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s 120s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$O/home" TMPDIR="$O/tmp" BLENDER_USER_CONFIG="$O/config" XDG_CACHE_HOME="$O/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup --background "$M" --threads 2 --python-exit-code 17 -P "$S" -- "$M" "$ST" "$DT" "$REF" "$O" "$mh" "$sh" "$dh" "$version" --permit "$permit"
) 9>/tmp/anuxeve-native.lock >"$O/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$O/native.log"
test -s "$O/actual.png";test -s "$O/receipt.json";check "$M" "$mh"
python3 -I -B - "$O" "$mh" <<'PY'
from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1]);q=json.loads((p/'receipt.json').read_bytes());b=(p/'actual.png').read_bytes();assert q['actual_native_master_sha256']==sys.argv[2] and len(b)==q['actual_image_bytes'] and hashlib.sha256(b).hexdigest()==q['actual_image_sha256']
PY
sha256sum "$O/actual.png" "$O/receipt.json"
