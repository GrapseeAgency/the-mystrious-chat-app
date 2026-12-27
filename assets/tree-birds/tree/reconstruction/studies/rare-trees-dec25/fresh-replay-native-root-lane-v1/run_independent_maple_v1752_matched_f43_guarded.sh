#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25;D="$R/fresh-replay-native-root-lane-v1"
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender
N="$R/no_network_official_blender_432_exec.py";S="$D/render_independent_maple_v1752_matched_f43.py"
test "$#" -eq 6;version="$1";mode="$2";mh="$3";sh="$4";dh="$5";permit="$6";test "$permit" = ROOT_COORDINATED_INDEPENDENT_MAPLE_EXACT_F43_SCOUT_ONLY
case "$version" in v1752);;*)exit 29;;esac
case "$mode" in portrait|basal);;*)exit 29;;esac
M="$D/independent-maple-author-$version/fresh-source-native.blend";ST="$D/independent-maple-stock-static-$version/stock.json";DT="$D/independent-maple-stock-date-43-$version/stock.json"
check(){ test -f "$1" && test ! -L "$1" && test "$(sha256sum "$1"|cut -d' ' -f1)" = "$2"; }
check "$M" "$mh";check "$ST" "$sh";check "$DT" "$dh";check "$S" cad363a08ecdb79b07e97ee2b10e51b86df2cd3b42be1041aae0e4e95441b66c;check "$N" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
test "$(df -B1 --output=avail "$D"|tail -1)" -gt 4000000000;test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 5500000
O="$D/independent-maple-$version-actual-f43-$mode";test ! -e "$O";mkdir -m700 "$O";mkdir -m700 "$O"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s 150s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$O/home" TMPDIR="$O/tmp" BLENDER_USER_CONFIG="$O/config" XDG_CACHE_HOME="$O/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup --background "$M" --threads 2 --python-exit-code 17 -P "$S" -- "$M" "$ST" "$DT" "$O" "$mh" "$sh" "$dh" "$version" "$mode" --permit "$permit"
) 9>/tmp/anuxeve-native.lock >"$O/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$O/native.log"
test -s "$O/actual.png";test -s "$O/receipt.json";check "$M" "$mh";sha256sum "$O/actual.png" "$O/receipt.json"
