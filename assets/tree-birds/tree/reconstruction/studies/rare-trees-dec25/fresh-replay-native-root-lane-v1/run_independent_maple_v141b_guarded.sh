#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25
W=/workspace/scratch/95c7f6fd97aa
D="$R/fresh-replay-native-root-lane-v1";P="$R/japanese-maple-independent-reconstruction-r1"
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender
N="$R/no_network_official_blender_432_exec.py"
A="$P/native_author_maple_v141_independent.py";S="$P/verify_native_maple_v141_independent.py"
test "$#" -ge 4;mode="$1";permit="$2";age_sha="$3";age_data_sha="$4";shift 4
test "$permit" = ROOT_COORDINATED_INDEPENDENT_MAPLE_V141_NATIVE_LANE_ONLY
check(){ test -f "$1" && test ! -L "$1" && test "$(sha256sum "$1"|cut -d' ' -f1)" = "$2"; }
check "$N" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
check "$A" d039f7053dcf7fae79edb317de357bb212724bf1bc6eec9b7f386d17247b584c
check "$S" e1cefb6363d35c7d96fe405e1cc41da33f9ee7ab61d75ea9c88ae965b1c22be4
check "$P/native_maple_v14_leaf_fields.py" b7927963aed7731fc70dd28f32cbbb0bbd1119fc1c93d9ae2eaf876beec96cc5
check "$P/native_maple_v14_reproductive_fields.py" a508b58abac03de92542b8fb113c0f3b6f565a2626eb8b19d2b7ee49534caaab
check "$P/maple_source_age_pose_and_organ_clock_v14.py" ce4b31adbdfe27b37932d3c1730e0238b3f24ca36343014b8d66ffcdd5718dd1
cache="$W/japanese-maple-independent-r7";face="$W/japanese-maple-r7-temporal-face-schedule-v13-fast";age="$W/japanese-maple-r7-native-age-cache-v141";juvenile="$W/japanese-maple-independent-r714-juvenile-leaves-source";repro="$W/japanese-maple-independent-r7-age-organs-v14"
check "$P/derive_maple_v141_native_age_pose_cache.py" 69211326019090bddd702c4b96129d63d913e480153da47bd1ad8d66a910fcfe
check "$cache/source-proof.json" 4a75731c9f456623c468d53a453772ae870bea8af47fa7f92a5f66708a00de66
check "$face/source-proof.json" 054d5f30fb4ba1f04334011026555a8bb78ec8f4a693b4472c5c5587c6beeef7
check "$juvenile/source-proof.json" 6c56d6bd7cf9e40d0648d43c59d9bf3c8a5555ac308026d70af35c4fe58d4490
check "$repro/source-proof.json" d7ab93e8d70c820dca3f60f6c9e8fe75f33dd389f43f3580c848f9d3c6cb7c39
check "$cache/source-geometry-plan.json" 0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b
check "$face/temporal-face-schedule.json" 2a3dee301ac336569d0892d153ce1017fce24906b5535b4d2b4a1ad5bbe027cd
check "$age/source-proof.json" "$age_sha";check "$age/native-age-key-poses.f32" "$age_data_sha"
check "$juvenile/juvenile-opposed-leaf-source.json" 9909eaa576afb2798c16544081fa0758e9f8829f59af89db7c5922b42a3719a9
check "$repro/reproductive-source-plan.json" 1af240652c4504097302880e4d60920826e2a60d3d93f938fed50ee3347496c4
test "$(df -B1 --output=avail "$D"|tail -1)" -gt 4000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 5500000
author="$D/independent-maple-author-v141";master="$author/fresh-source-native.blend"
case "$mode" in
 author)
  test "$#" -eq 0;work="$author";limit=300s;cmd=(--background --threads 2 --python-exit-code 17 -P "$A" -- "$master" "$cache" "$face" "$age" "$juvenile" "$repro" --permit ROOT_COORDINATED_INDEPENDENT_MAPLE_V14_NATIVE_SOURCE_AUTHOR_ONLY);;
 static|date)
  test "$#" -ge 1;mh="$1";shift;check "$master" "$mh";suffix="";f=()
  if [ "$mode" = date ]; then test "$#" -eq 1;[[ "$1" =~ ^[0-9]+$ ]];f=(--frame "$1");suffix="-$1";else test "$#" -eq 0;fi
  work="$D/independent-maple-stock-$mode$suffix-v141";limit=180s;receipt="$work/stock.json"
  cmd=(--background "$master" --threads 2 --python-exit-code 17 -P "$S" -- "$master" "$cache" "$face" "$age" "$juvenile" "$repro" "$receipt" "$mh" "$mode" "${f[@]}" --permit ROOT_COORDINATED_INDEPENDENT_MAPLE_V14_STOCK_ONLY);;
 *)exit 29;;
esac
test ! -e "$work";mkdir -m700 "$work";mkdir -m700 "$work"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s "$limit" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup "${cmd[@]}"
) 9>/tmp/anuxeve-native.lock >"$work/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$work/native.log"
if [ "$mode" = author ];then test -s "$master";sha256sum "$master";else test -s "$receipt";check "$master" "$mh";sha256sum "$receipt";fi
