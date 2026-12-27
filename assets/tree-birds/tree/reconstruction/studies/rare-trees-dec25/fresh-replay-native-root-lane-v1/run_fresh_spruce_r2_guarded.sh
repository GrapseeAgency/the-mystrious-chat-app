#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25
W=/workspace/scratch/95c7f6fd97aa
D="$R/fresh-replay-native-root-lane-v1"
E="$R/eucalyptus-github-reconstruction-r1"
P="$R/spruce-github-reconstruction-r1"
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender
N="$R/no_network_official_blender_432_exec.py"
test "$#" -ge 3
species="$1"; mode="$2"; permit="$3"; shift 3
test "$permit" = ROOT_COORDINATED_FRESH_SPRUCE_R2_NATIVE_LANE_ONLY
test "$(sha256sum "$N" | cut -d' ' -f1)" = 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
test "$(df -B1 --output=avail "$W" | tail -1)" -gt 2000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000
test "$species" = spruce
case "$species" in
 eucalyptus)
 A="$E/native_rebuild_from_exact_replay_source_v42.py"; AS=3e15ba80053c19d4c109c6da4996b3abbb1e04c9c42f9cb540ee9441072b4747
 S="$E/verify_fresh_replayed_native_source_v42.py"; SS=79f288aee96607e458ba2bdf298e78b08bef4d6206b445c4ba1ab8dcaad32712
 dirs=("$W/euc-e5-source-rebuild-r1" "$W/euc-e5-positive-root-chart-r4" "$W/euc-e5-late-bole-r2" "$W/euc-e5-physical-roll-r1")
 taildirs=("$W/euc-e5-age-specific-strata-r1" "$W/euc-e5-close-paper-source-r1")
 adirs=("${dirs[@]}" "$W/euc-e5-combined-mature-r1" "${taildirs[@]}")
 sdirs=("${dirs[@]}" "${taildirs[@]}")
 ap=ROOT_COORDINATED_FRESH_E5_REPLAY_SOURCE_ONLY_AUTHOR; sp=ROOT_COORDINATED_FRESH_REPLAY_INDEPENDENT_STOCK_ONLY;;
 spruce)
 A="$P/native_rebuild_replayed_spruce_source_r2.py"; AS=d56103ecd4a9155bf1b96236fdc52fcdf163b25199b1062efb3f875a76388275
 S="$P/verify_fresh_replayed_spruce_native_r2.py"; SS=8233eda26553d8dffa116332d41e16687493aecdc49b77b57d801e9f1994a45e
 adirs=("$W/spruce-d6-source-rebuild-r1" "$W/spruce-d6-juvenile-root-r1" "$W/spruce-d6-root-relative-key-proof" "$W/spruce-d6-juvenile-needle-r1" "$W/spruce-d6-interwhorl-r2-source"); sdirs=("${adirs[@]}")
 ap=ROOT_COORDINATED_FRESH_D6_REPLAY_SOURCE_ONLY_AUTHOR; sp=ROOT_COORDINATED_FRESH_D6_REPLAY_INDEPENDENT_STOCK_ONLY;;
 *) exit 29;;
esac
test "$(sha256sum "$A" | cut -d' ' -f1)" = "$AS"; test "$(sha256sum "$S" | cut -d' ' -f1)" = "$SS"
test "$(sha256sum "$P/native_install_fresh_d6_interwhorl.py"|cut -d' ' -f1)" = ce969bfd45c2cd141998a26d904d42ff49fd6c618b696c036965c3f0f5dca3e7
test "$(sha256sum "$W/spruce-d6-interwhorl-r2-source/source-proof.json"|cut -d' ' -f1)" = f3cefcaa546aa43f8d311495d3e5d9c7104cb1253a4dd41f2e7f4b0e76181ecd
test "$(sha256sum "$W/spruce-d6-interwhorl-r2-source/actual-interwhorl-shoot-meshes.json"|cut -d' ' -f1)" = 8461e1a92d7532392b5aaa75b2eb3a627789bc6b186c467f85adb824e7bc471c
if [ "$species" = eucalyptus ]; then test "$(sha256sum "$E/native_age_specific_strata_from_exact_fields_v31.py"|cut -d' ' -f1)" = bd0703ff746ae4eba003e4f6d366c4f516d6886885d696196e5cc481e985569f; fi
python3 -I -B - "$R" <<'PY'
import hashlib,json,sys
from pathlib import Path
r=Path(sys.argv[1]);m=r/'eucalyptus-github-reconstruction-r1/fresh-replay-source-closure-manifest-r1.json'
for row in json.loads(m.read_bytes())['files']:
    p=r/row['path'];assert p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
PY
case "$mode" in
 author)
 test "$#" -eq 0
 O="$D/$species-author-r2"; test ! -e "$O"; mkdir -m 700 "$O"; master="$O/fresh-source-native.blend"
 work="$O"; cmd=(--background --threads 2 --python-exit-code 17 -P "$A" -- "$master" "${adirs[@]}" --permit "$ap"); time=240s ;;
 static|date)
 test "$#" -ge 1; hash="$1"; shift
 O="$D/$species-author-r2"; master="$O/fresh-source-native.blend"; test -f "$master" && test ! -L "$master"; test "$(sha256sum "$master"|cut -d' ' -f1)" = "$hash"
 if [ "$mode" = date ]; then test "$#" -eq 1; [[ "$1" =~ ^[0-9]+$ ]]; frame="$1"; suffix="-$frame"; f=(--frame "$frame"); else test "$#" -eq 0; suffix=""; f=(); fi
 work="$D/$species-stock-$mode$suffix-r2"; test ! -e "$work"; mkdir -m 700 "$work"; receipt="$work/stock.json"
 cmd=(--background "$master" --threads 2 --python-exit-code 17 -P "$S" -- "$master" "$hash" "${sdirs[@]}" "$mode" "$receipt" "${f[@]}" --permit "$sp"); time=120s ;;
 *) exit 29;;
esac
mkdir -m 700 "$work"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s "$time" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup "${cmd[@]}"
) 9>/tmp/anuxeve-native.lock >"$work/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$work/native.log"
if [ "$mode" = author ]; then test -s "$master"; sha256sum "$master"; else test -s "$receipt"; test "$(sha256sum "$master"|cut -d' ' -f1)" = "$hash"; sha256sum "$receipt"; fi
