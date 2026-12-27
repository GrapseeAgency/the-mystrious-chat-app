#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25
W=/workspace/scratch/95c7f6fd97aa
D="$R/fresh-replay-native-root-lane-v1";P="$R/japanese-maple-independent-reconstruction-r1"
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender
N="$R/no_network_official_blender_432_exec.py"
A="$P/native_author_maple_v16_independent.py";S="$P/verify_native_maple_v16_independent.py"
test "$#" -ge 4;mode="$1";permit="$2";age_sha="$3";age_data_sha="$4";shift 4
test "$permit" = ROOT_COORDINATED_INDEPENDENT_MAPLE_V16_NATIVE_LANE_ONLY
check(){ test -f "$1" && test ! -L "$1" && test "$(sha256sum "$1"|cut -d' ' -f1)" = "$2"; }
check "$N" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
check "$A" 45c4e35db29441b8adbaba46176147886b0808ab3dc1453ecc5f5359cff935bb
check "$S" 1a4abe684e697fa2d893969e02651528b232dc877221a39fd5962fce5d0ce47a
check "$P/native_maple_v14_leaf_fields.py" b7927963aed7731fc70dd28f32cbbb0bbd1119fc1c93d9ae2eaf876beec96cc5
check "$P/native_maple_v14_reproductive_fields.py" a508b58abac03de92542b8fb113c0f3b6f565a2626eb8b19d2b7ee49534caaab
check "$P/maple_source_age_pose_and_organ_clock_v14.py" ce4b31adbdfe27b37932d3c1730e0238b3f24ca36343014b8d66ffcdd5718dd1
cache="$W/japanese-maple-independent-r7";face="$W/japanese-maple-r7-temporal-face-schedule-v13-fast";age="$W/japanese-maple-r7-native-age-cache-v141";juvenile="$W/japanese-maple-independent-r714-juvenile-leaves-source";repro="$W/japanese-maple-independent-r7-age-organs-v14";axillary="$W/japanese-maple-v151-juvenile-opposed-shoots-source"
check "$P/native_maple_v151_juvenile_axillary_fields.py" 4586eb91aa0ceec7a38ec8a5c9cc0f47b5ff7a1e29fdd8ea65d3b33c28acc790
check "$P/verify_native_maple_v16_axillary_fields.py" 612c167f9d4d491de17bb9a2fddaec8f4f856b02036a949e25eb3d3afabda8c4
check "$axillary/source-proof.json" 39cbea4e4b9fe714b875ad56e252cea943f149fd3d68eb8ca21d75009134bb0c
check "$axillary/new-juvenile-axillary-shoots.json" 7fddbca2ba73e561de418b3e0a98f389f705c1db8aa9cd8d4d76bafb8f18d808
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
basal="$W/japanese-maple-v16-sparse-early-basal-age-source-v3"
check "$P/native_maple_v16_sparse_basal_fields.py" 7b70cff7527bf519906ee4a70f9c39bd82f978b0f980303cbed3ed7e520346b9
check "$P/maple_source_age_pose_and_organ_clock_v16.py" f1c17cfed4d1661005e71588c86283c13ac44340a6070dd777176952f13dfa33
check "$basal/source-proof.json" 2885754457f0cf2a9b51d049aca301e9492a2bbb2119a943ad86914d6b578233
check "$basal/actual_sparse_original_indices.json" bcc59fe9856696bd3e781498cb7c3681b2fb31d5b922ff42516505d3f6a8b1ed
check "$basal/early-basal-crown-sparse-targets.f32" 8841f7d7f363b6a52228fc59fe2a7f4b34193d5678c7dbf7682f0b4ca3c5aeb3
test "$(df -B1 --output=avail "$D"|tail -1)" -gt 4000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 5500000
author="$D/independent-maple-author-v16";master="$author/fresh-source-native.blend"
case "$mode" in
 author)
  test "$#" -eq 0;work="$author";limit=300s;cmd=(--background --threads 2 --python-exit-code 17 -P "$A" -- "$master" "$cache" "$face" "$age" "$juvenile" "$repro" "$axillary" "$basal" --permit ROOT_COORDINATED_INDEPENDENT_MAPLE_V14_NATIVE_SOURCE_AUTHOR_ONLY);;
 static|date)
  test "$#" -ge 1;mh="$1";shift;check "$master" "$mh";suffix="";f=()
  if [ "$mode" = date ]; then test "$#" -eq 1;[[ "$1" =~ ^[0-9]+$ ]];f=(--frame "$1");suffix="-$1";else test "$#" -eq 0;fi
  work="$D/independent-maple-stock-$mode$suffix-v16";limit=180s;receipt="$work/stock.json"
  cmd=(--background "$master" --threads 2 --python-exit-code 17 -P "$S" -- "$master" "$cache" "$face" "$age" "$juvenile" "$repro" "$axillary" "$basal" "$receipt" "$mh" "$mode" "${f[@]}" --permit ROOT_COORDINATED_INDEPENDENT_MAPLE_V14_STOCK_ONLY);;
 *)exit 29;;
esac
test ! -e "$work";mkdir -m700 "$work";mkdir -m700 "$work"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s "$limit" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup "${cmd[@]}"
) 9>/tmp/anuxeve-native.lock >"$work/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$work/native.log"
if [ "$mode" = author ];then test -s "$master";sha256sum "$master";else test -s "$receipt";check "$master" "$mh";sha256sum "$receipt";fi
