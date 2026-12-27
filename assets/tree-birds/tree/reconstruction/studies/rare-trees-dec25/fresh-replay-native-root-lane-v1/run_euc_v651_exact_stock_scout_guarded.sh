#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25;D="$R/fresh-replay-native-root-lane-v1"
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender
N="$R/no_network_official_blender_432_exec.py";S="$D/render_euc_v65_exact_stock_matched_scout.py"
test "$#" -eq 7;kind="$1";frame="$2";mh="$3";lh="$4";ph="$5";dh="$6";permit="$7"
test "$permit" = ROOT_COORDINATED_EUC_V65_EXACT_STOCK_SCOUT_ONLY
case "$kind-$frame" in original-bark-detail-423|young-root-43|young-portrait-43);;*)exit 29;;esac
M="$D/eucalyptus-author-v65/fresh-source-native.blend";L="$D/eucalyptus-v65-stock-lineage/stock.json";P="$D/eucalyptus-v65-stock-physical/stock.json";DT="$D/eucalyptus-v651-stock-date-$frame/stock.json"
check() { test -f "$1" && test ! -L "$1" && test "$(sha256sum "$1"|cut -d' ' -f1)" = "$2"; }
check "$M" "$mh";check "$L" "$lh";check "$P" "$ph";check "$DT" "$dh";check "$S" 9475b64d693f911800f4bcdc411e11398ef7822f2d41c48282ff103c2d358a89;check "$N" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
test "$(df -B1 --output=avail "$D"|tail -1)" -gt 4000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000
O="$D/eucalyptus-v651-scout-$kind-$frame";test ! -e "$O";mkdir -m700 "$O";mkdir -m700 "$O"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s 180s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$O/home" TMPDIR="$O/tmp" BLENDER_USER_CONFIG="$O/config" XDG_CACHE_HOME="$O/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup --background "$M" --threads 2 --python-exit-code 17 -P "$S" -- "$M" "$L" "$P" "$DT" "$O" "$mh" "$lh" "$ph" "$dh" "$kind" "$frame" --permit "$permit"
) 9>/tmp/anuxeve-native.lock >"$O/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$O/native.log"
test -s "$O/actual.png";test -s "$O/receipt.json";check "$M" "$mh";sha256sum "$O/actual.png" "$O/receipt.json"
