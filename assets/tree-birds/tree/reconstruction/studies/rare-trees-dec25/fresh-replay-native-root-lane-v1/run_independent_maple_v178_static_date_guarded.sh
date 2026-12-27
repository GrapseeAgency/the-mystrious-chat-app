#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25
W=/workspace/scratch/95c7f6fd97aa
D="$R/fresh-replay-native-root-lane-v1";P="$R/japanese-maple-independent-reconstruction-r1"
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender
N="$R/no_network_official_blender_432_exec.py"
A="$P/native_author_maple_v1752_independent_patch.py";S="$P/verify_native_maple_v178_independent_patch.py"
test "$#" -ge 4;mode="$1";permit="$2";age_sha="$3";age_data_sha="$4";shift 4
test "$permit" = ROOT_COORDINATED_INDEPENDENT_MAPLE_V178_STOCK_NATIVE_LANE_ONLY
check(){ test -f "$1" && test ! -L "$1" && test "$(sha256sum "$1"|cut -d' ' -f1)" = "$2"; }
check "$N" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
check "$A" d39621817589d5ca075f5603c1fa57b969dcd28411bfb828199e430668cc8d27
check "$S" d058fb09b2678975df4c6fc046a3c9726967270c8387d50c13d5477b49fac2b5
check "$P/verify_native_maple_v178_actual_leaf_loam_source.py" c3f81cfa3dac62593308b4bdcc47614b7004a4461de4553323241c8622b8a47d
check "$P/verify_native_maple_v178_physical_palmate_combined_date.py" 1ef017179c0f42389b4fff8eaf51846a84b72255544c4adc34745b4ba9533120
check "$W/japanese-maple-v176-first-two-physical-vein-relief-source/source-proof.json" 936f00c758d684238bd84bfa3158b5d58d98a9756c718477527dfc0ee41e6bdb
check "$W/japanese-maple-v176-first-two-physical-vein-relief-source/actual-first-two-physical-palmate-venation-source.json" 8d9299d321b3435e44f37e4165ec289cbef9e8785925ceb731f77831eaf32bb8
check "$W/japanese-maple-v176-first-two-physical-vein-relief-source/independent-physical-vein-proof.json" fd75bcc2a657028e9cc44d2f3518bcbc60282466df238c11a57ff12bdf6eb367
check "$W/japanese-maple-v177-actual-coherent-seedling-loam-source/source-proof.json" c04f1d127604e225afe2ba2a5319f167999b3527cf2ae7dad6c575b595323548
check "$W/japanese-maple-v177-actual-coherent-seedling-loam-source/actual-existing-actor-coherent-loam-material-source.json" bc6aa0a3ccd139b9546e175b76a7d42e4cdab5f616dd08bf24d39506f1b6f319
check "$W/japanese-maple-v177-actual-coherent-seedling-loam-source/actual-source-local-coherent-loam-field.raw" a6fce2e0dd883057911ea8577b261ac2173cb1ab15e11a50c92169e3d979b9a2
check "$D/independent-maple-author-v1752/fresh-source-native.blend" bc78c6a11e570484d96579e93e829c3fad9cd5678916bb0a58e7ff0e6d39e3ef
check "$D/independent-maple-v1752-actual-native-sdna-text-exact.json" 7e084287006393e7882567adabd584860c8e462c9c26a5ace891a42fe1c475ed
check "$D/independent-maple-v17521-static-native-sdna-text-name-failure-readback.json" c1495393820b60e77eb8e734e3123427891a9a6e7a4a8fd806110de9b61e4653
check "$P/native_maple_v14_leaf_fields.py" b7927963aed7731fc70dd28f32cbbb0bbd1119fc1c93d9ae2eaf876beec96cc5
check "$P/native_maple_v14_reproductive_fields.py" a508b58abac03de92542b8fb113c0f3b6f565a2626eb8b19d2b7ee49534caaab
check "$P/maple_source_age_pose_and_organ_clock_v14.py" ce4b31adbdfe27b37932d3c1730e0238b3f24ca36343014b8d66ffcdd5718dd1
cache="$W/japanese-maple-independent-r7";face="$W/japanese-maple-r7-temporal-face-schedule-v13-fast";age="$W/japanese-maple-r7-native-age-cache-v141";juvenile="$W/japanese-maple-independent-r714-juvenile-leaves-source";repro="$W/japanese-maple-independent-r7-age-organs-v14";axillary="$W/japanese-maple-v174-slender-axillary-source"
check "$P/native_maple_v174_juvenile_axillary_fields.py" 0af1fa74705f8745826863ef637f4867c074ab38a7c35e05d96d8338bc36b05a
check "$P/verify_native_maple_v174_axillary_fields.py" b83c704c008237a4235b4ee8ec785e7031813538741832f036f6cd668c2b940d
check "$axillary/source-proof.json" 3c9ab0633ed97a037045e9f69afc05de57e481586b880d2442c9267485c4eddd
check "$axillary/new-juvenile-axillary-shoots.json" c2598851fc6449d6c18a518468437e75dd59b5ea68e9df88a7f49bf49b67aea5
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
basal="$W/japanese-maple-v173-sparse-young-cambium-age-source"
check "$P/native_maple_v173_sparse_young_cambium_fields.py" b9ebfc0f5fd6a392839d8f35c018214fb4ce80790f9a42d21e09d8da385516e2
check "$P/maple_source_age_pose_and_organ_clock_v172.py" 7b1b7782cd26b700dcfe5639bbf25e33f3fa1fa7dd64965373a3af9503cb8743
check "$basal/source-proof.json" 7d8221481a7df3079b848114e643c8437ab512c3c41ee15766cb0de2e93bf269
check "$basal/actual_sparse_original_indices.json" 4832198f6f582293aa2d8191489afde718acf2abb40917fd05dfcd2953c8df44
check "$basal/early-basal-crown-sparse-targets.f32" d46cf5af6bcb6ec7304e2206917f3fa6f09064b3a3397c0d3a7a9e8ef5f6b3fe
axillary_donors="$W/japanese-maple-v174-actual-axillary-palmate-donor-source"
physical_leaf="$W/japanese-maple-v17-actual-palmate-laminae-source"
bud="$W/japanese-maple-v173-actual-apical-bud-source"
attachment="$P/v173-actual-first-opposite-node-attachment-source-proof.json"
check "$axillary_donors/source-proof.json" fc95e1f67e02301817fe77c6a8b1d11a08d3c1916618af474ec38ac1c79a2b00
check "$axillary_donors/actual-axillary-palmate-donor-source.json" 15e44a2a59cfdc71b906a493d89b147418a2409030864a2e7f6dc08dd9b5fdb5
check "$physical_leaf/source-proof.json" e8a09acf712e407bb6074bc2711521eeb5c3a5e7e628f77170bad2da90ff4d54
check "$physical_leaf/leaf-actor-records.json" 8ac42f21b66d52a2445bf7e26d2585a1254953a02550c4972dfa619d700db66b
check "$physical_leaf/leaf-vertices.f32" 6882d9a6c3d76f99dfd82dd036c14933f0979bc7c7187a5ae08980cea9745289
check "$physical_leaf/leaf-faces.u32" 10ccf443c3105f804214d83552198ab450169cf454076d4fff45de341c2c20f2
check "$physical_leaf/leaf-face-roles.u8" c45be9639b19c49c8a81cdf5107d405be38a9ed80e653c5ac559099a2726ab86
check "$physical_leaf/leaf-vein-mask.f32" 9625b874f48c3d39438fa7aca0469942bc4c585cafa790bd9d842661739dd27e
check "$bud/source-proof.json" 20d1468420f541e1dd7c7faa57ee77b481617360f922cb98221d4432de1849f7
check "$bud/actual-apical-bud-donor-source.json" 7e03993afe537740ffb91807dd2bf7613ee92455d819c13ee7b783b958aec557
check "$attachment" db07c5f2ddf9f225966907fb21fb5dd15c8e4a1dbb79033c9ab2a8b4789b863b
check "$P/native_maple_v173_physical_palmate_leaf_fields.py" 658589fc73b7cb5fb28770054631aa88c855542336b3e4834b5ec86d88f2839d
check "$P/verify_native_maple_v173_physical_palmate_fields.py" a98ef09d19a36d5c6ea5da79fb5c0ace28d22ee1eb63a5cdf31dd13a426023c0
check "$P/native_maple_v171_actual_apical_bud_fields.py" 9b2823dbac748a606404221c3843d42ff16e68e14a219e91fee5763e7f3b87bc
check "$P/verify_native_maple_v174_apical_bud_stock.py" 51b25f6438c8d59591bbaba056b9f99eb9059b4c887f73a62ad0089666614022
new_root="$W/japanese-maple-v1752-sparse-low-root-on-v174-source"
curve="$W/japanese-maple-v1751-actual-curved-first-internode-source"
new_bud="$W/japanese-maple-v175-actual-visible-apical-bud-source"
habitat="$W/japanese-maple-v1752-continuous-native-source-microhabitat"
grass="$W/japanese-maple-v175-actual-curved-shade-grass-source"
oldmaster="$D/independent-maple-author-v174/fresh-source-native.blend"
oldstatic="$D/independent-maple-stock-static-v174/stock.json"
olddate="$D/independent-maple-stock-date-43-v174/stock.json"
check "$new_root/source-proof.json" 88af8eddb8a73086629d4863c051e366971e74a0308d6d33d7b6724a4ac86a66
check "$new_root/actual_sparse_original_indices.json" 639137cc563092d11c8902129472588145bac4e2fcea9c48763297ae0091b06f
check "$new_root/early-basal-crown-sparse-targets.f32" bc60c21271a4d5a4ba91e1f8939f0804009f0acfd440d9d79b93ac87cd5398c1
check "$curve/source-proof.json" 1f3714c3cdf8247d6296ab6d4e2109e6e459a98f20ed2b0079a0212f2e5fd3c8
check "$curve/actual-curved-internode-native-source.json" 4a355a875a37fcd6178e345671612b0fab163066ffcbf6e3a5f644bdf51bf792
check "$new_bud/source-proof.json" 2e087c914ba3fd2e517485630825bfac80d201dbac3fe74d47170fd9c1cb6996
check "$new_bud/actual-apical-bud-donor-source.json" 7e03993afe537740ffb91807dd2bf7613ee92455d819c13ee7b783b958aec557
check "$habitat/source-proof.json" 9dc1045ac85f14055050354d962a21689026feaac53bd1d08bd8e174440010ca
check "$habitat/actual-seedling-microhabitat-source.json" b517488e3c27a340941f70aa69fe17358b3c917204de40898d69875d8ed0f511
check "$grass/source-proof.json" 9db0e727f76e60ef019085d10ddd94da8d7e51505d6ac098ba5ce7c9945a3bb4
check "$grass/actual-curved-shade-grass-source.json" a6f58a7b24956bf1f534e08a6a319d8912aca49af4236c278bed52a89d5426cd
check "$P/native_maple_v1752_additive_low_root_fields.py" a0210e28dabb2eda173bf542fe2a3c087b9a38a6c5b93b79ed44a98eb495f03c
check "$P/native_maple_v1751_actual_curved_first_internode_fields.py" 4e06191a2318ac194f06a29a4210c6960cd5427917f19e27ecdf74a3b833ef41
check "$P/native_maple_v175_actual_apical_bud_fields.py" 1e0c1de8ed63e1a430c60c1a5c4b60b9e8e91f5b63baf2b5c3917c553794e902
check "$P/native_maple_v175_physical_loam_grass_root_color.py" ce5933a742f479035bf4d5a42ea5142d1d171c5da9f33cf0730fb8871b2421ee
check "$P/verify_native_maple_v1751_actual_curved_internode.py" e8ef3e5b742390795a9682b02abf705fcda99d2d4fc9ab7a439772d86a3a8f77
check "$P/verify_native_maple_v1751_actual_curved_internode_v17521.py" eb84615f61a10f1a595adb1437bf75c5026f6d5ae20f277690dc9d6619bf46a7
check "$P/maple_v1751_exact_curve_parameters_native_v17521.py" 6c1e37f7723880c080a3dc5242f2e4c983702da932f0b2661928103a0210cdd2
check "$P/verify_native_maple_v175_apical_bud_stock.py" 7f8a295d9845756a3bd4f8f88f5271819cd46f05423f309962dd4db990db33bb
check "$P/verify_native_maple_v175_actual_loam_grass.py" f1efd3c6da4443bebffcde57e31e18ef56e5be58c69719e35115372dc271fdfb
check "$P/derive_maple_v1751_actual_curved_first_internode.py" 495ff6f15966d89f05c609fd56f8c0a7d45c65cc50622a851b1783393cd4f750
check "$P/maple_source_age_pose_and_organ_clock_v175.py" b48be0b2060b49699067755ec575969d00b402291f4b0dd31fc361a81d0133e3
check "$oldmaster" cd3a56e50acc7ab2526b0f21afb18f0a6bc2caa529dfe47d0d6f68a62da09d7e
check "$oldstatic" ae7d6653cb6a748e9ea88623ede87abe221186c68e9a8a3b0412e7c377e08264
check "$olddate" 2f2b253fc7d7477736921b7b309df479e0541f411de9698525bfb00a3ecda570
test "$(df -B1 --output=avail "$D"|tail -1)" -gt 4000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 5500000
author="$D/independent-maple-author-v178";master="$author/fresh-source-native.blend"
new_leaf="$W/japanese-maple-v176-first-two-physical-vein-relief-source";coherent_loam="$W/japanese-maple-v177-actual-coherent-seedling-loam-source"
case "$mode" in
 static|date)
  test "$#" -ge 1;mh="$1";shift;check "$master" "$mh";suffix="";f=()
  if [ "$mode" = date ]; then test "$#" -eq 1;[[ "$1" =~ ^[0-9]+$ ]];f=(--frame "$1");suffix="-$1";else test "$#" -eq 0;fi
  work="$D/independent-maple-stock-$mode$suffix-v178";limit=180s;receipt="$work/stock.json"
  cmd=(--background "$master" --threads 2 --python-exit-code 17 -P "$S" -- "$master" "$cache" "$face" "$age" "$juvenile" "$repro" "$axillary" "$axillary_donors" "$basal" "$physical_leaf" "$attachment" "$new_bud" "$new_root" "$curve" "$habitat" "$grass" "$oldstatic" "$receipt" "$new_leaf" "$coherent_loam" "$mh" "$mode" "${f[@]}" --permit ROOT_COORDINATED_INDEPENDENT_MAPLE_V178_STOCK_ONLY);;
 *)exit 29;;
esac
test ! -e "$work";mkdir -m700 "$work";mkdir -m700 "$work"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s "$limit" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup "${cmd[@]}"
) 9>/tmp/anuxeve-native.lock >"$work/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$work/native.log"
test -s "$receipt";check "$master" "$mh";sha256sum "$receipt"
