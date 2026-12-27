#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25;D="$R/fresh-replay-native-root-lane-v1"
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender
N="$R/no_network_official_blender_432_exec.py";S="$D/render_euc_v61_actual_scout.py";P="$R/eucalyptus-e8-matched-early-bark-diagnostic-material-composed-v1/visual-plan.json"
test "$#" -eq 6; kind="$1";frame="$2";H="$3";static_sha="$4";date_sha="$5";permit="$6"; [[ "$H" =~ ^[0-9a-f]{64}$ ]]
test "$permit" = ROOT_COORDINATED_EUC_V61_STOCK_BOUND_ACTUAL_SCOUT_ONLY
case "$kind-$frame" in matched-root-261|original-bark-detail-261|original-bark-detail-338|original-bark-detail-423|original-bark-detail-593|original-bark-detail-696|original-bark-detail-506|original-bark-detail-672|neutral-raking-central-423) ;;*) exit 29;;esac
M="$D/eucalyptus-author-v61/fresh-source-native.blend"; ST="$D/eucalyptus-v61-static-composed-v611/stock.json"; DT="$D/eucalyptus-stock-date-$frame-v61/stock.json"
PH=13d1a2b8ecb63c951179c73020968f23ef03a64ce081e20e4de298060cc88a9b
check() { test -f "$1" && test ! -L "$1" && test "$(sha256sum "$1"|cut -d' ' -f1)" = "$2"; }
check "$M" "$H";check "$ST" "$static_sha";check "$DT" "$date_sha";check "$P" "$PH";check "$S" 740ab0e1886f90e2f5a80822f2cca8eb10129547c08f55ea54241b4ff8e79e41;check "$N" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
test "$(df -B1 --output=avail "$D"|tail -1)" -gt 4000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000
O="$D/eucalyptus-v61-composed-scout-$kind-$frame-v611";test ! -e "$O";mkdir -m 700 "$O";mkdir -m 700 "$O"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s 180s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$O/home" TMPDIR="$O/tmp" BLENDER_USER_CONFIG="$O/config" XDG_CACHE_HOME="$O/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup --background "$M" --threads 2 --python-exit-code 17 -P "$S" -- "$M" "$H" "$ST" "$static_sha" "$DT" "$date_sha" "$P" "$PH" "$O" "$kind" "$frame" --permit "$permit"
) 9>/tmp/anuxeve-native.lock >"$O/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$O/native.log"
test -s "$O/actual.png";test -s "$O/receipt.json";check "$M" "$H"
python3 -I -B - "$O" "$H" <<'PY'
from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1]);q=json.loads((p/'receipt.json').read_bytes());b=(p/'actual.png').read_bytes();assert q['actual_native_master_sha256']==sys.argv[2] and len(b)==q['actual_image_bytes'] and hashlib.sha256(b).hexdigest()==q['actual_image_sha256']
PY
sha256sum "$O/actual.png" "$O/receipt.json"
