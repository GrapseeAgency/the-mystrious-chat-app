#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25;W=/workspace/scratch/95c7f6fd97aa;D="$R/fresh-replay-native-root-lane-v1";E="$R/eucalyptus-github-reconstruction-r1"
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender
N="$R/no_network_official_blender_432_exec.py"
test "$#" -eq 2;test "$1" = eucalyptus;test "$2" = ROOT_COORDINATED_EUC_V65_NEW_DIRECT_SOURCE_PATCH_NATIVE_LANE_ONLY
check(){ test -f "$1" && test ! -L "$1" && test "$(sha256sum "$1"|cut -d' ' -f1)" = "$2"; }
test "$(df -B1 --output=avail "$W"|tail -1)" -gt 2000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000

check "$R/no_network_official_blender_432_exec.py" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
check "$E/native_patch_euc_v65_actual_young_root_and_torn_cortex.py" 499b00381e222cb84e28987d8d567962a35f29b34fd528cd03862dd2dc13d6f3
check "$E/native_install_v62_young_root_foot.py" f2aa69e31b946e0a714aa1d143fe753181bd7990d55de039ce9eb4ff037ca3b3
check "$E/native_install_v631_v641_exact_inset_cortex_and_metric_fibres.py" be5303cc12d8c10980a351a9454ab338e63de4c4fe1bacf444612fc7c80980c3
check "$E/native_install_v61_temporally_separated_host_bound_cortex.py" c478df79cc12f3b5a83985d1098ed03dd26ac3830a3b5f8a18e2a3cef76ccf42
check "$W/euc-v62-young-root-foot-source/source-proof.json" ea1207e170f214744d6f6dad0c79f88386dad59b77ee94b8f9f782dfa6808148
check "$W/euc-v62-young-root-foot-source/independent-3d-proof.json" a9256db21345f6ed28f5be2c85765498507780f1b68bf521da87ad0bd7542dc3
check "$W/euc-v62-young-root-foot-source/young-root-foot-target.f32" 95659423ea288670fce3bd8be0376711ec0873a45d31c1f10a690627521b74e9
check "$W/euc-v61-weather-phase-metric-raised-free-lip-cortex-source/source-proof.json" 43f60a5f871d802fdf92c03c902f7a90c05d558896d8c24c1ba5b91c9757800f
check "$W/euc-v61-weather-phase-metric-raised-free-lip-cortex-source/new-host-bound-cortical-shell-source.json" 78ce662772afd7376dfc66ce29f9f2562351f3db5d6493688ec2ef546f7476a2
check "$W/euc-v631-exact-boundary-convex-source/source-proof.json" 96c2fcd55c22194ada688ad50f231463225898f00463d71185e4014f2716734e
check "$W/euc-v631-exact-boundary-convex-source/actual-refined-real-shell-source.json" fa8e8343ac8d9a2c53b5ed66c1643a9b18f84c8b6cfda41c891c832bb1183215
check "$W/euc-v631-exact-boundary-convex-source/independent-exact-inherited-sweep-proof.json" bf82b4b0b67c898573f5c53060fa984870845bda6ab008b4485f806a6cc59745
check "$W/euc-v641-exact-cortex-fibre-chart-source/source-proof.json" 59e15963ef6742162f2eeaeea3d3d27d55e71ce903d88054c5b22de6b983632b
check "$W/euc-v641-exact-cortex-fibre-chart-source/actual-refined-metric-fibre-fields.json" dfd717bff934ff2c108547420eec5eca9e144789e3817fa073ba1340023ed126
check "$D/eucalyptus-author-v61/fresh-source-native.blend" bb91aa852331a356f2d78c11b53b8c0590ee4e08639518a6b31f18bcce11d8af
check "$D/eucalyptus-v61-static-composed-v611/stock.json" cc33f9d03ddfe5a9488d18ff284eb597f3228bfbe2ef010893db76f469adad96
check "$D/eucalyptus-stock-date-423-v61/stock.json" 7fd9ae1f1cd6ab0a12b5418a7ef6bc12fd1d32bab17f3b129a72f73eacf41e1a
check "$D/eucalyptus-v61-composed-scout-original-bark-detail-423-v611/receipt.json" cd1263c23177841e9a49e88cb539ac5631219b0088b338c17df36a19c70d340f
master="$D/eucalyptus-author-v61/fresh-source-native.blend"
st="$D/eucalyptus-v61-static-composed-v611/stock.json";dt="$D/eucalyptus-stock-date-423-v61/stock.json";op="$D/eucalyptus-v61-composed-scout-original-bark-detail-423-v611/receipt.json"
root="$W/euc-v62-young-root-foot-source";source="$W/euc-v61-weather-phase-metric-raised-free-lip-cortex-source";refined="$W/euc-v631-exact-boundary-convex-source";fibres="$W/euc-v641-exact-cortex-fibre-chart-source"
A="$E/native_patch_euc_v65_actual_young_root_and_torn_cortex.py";O="$D/eucalyptus-author-v65";test ! -e "$O";mkdir -m700 "$O";mkdir -m700 "$O"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s 240s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$O/home" TMPDIR="$O/tmp" BLENDER_USER_CONFIG="$O/config" XDG_CACHE_HOME="$O/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$A" -- "$master" "$st" "$dt" "$op" "$root" "$source" "$refined" "$fibres" "$O/fresh-source-native.blend" --permit ROOT_COORDINATED_EUC_V65_NEW_DIRECT_SOURCE_PATCH_ONLY
) 9>/tmp/anuxeve-native.lock >"$O/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$O/native.log"
test -s "$O/fresh-source-native.blend";check "$master" bb91aa852331a356f2d78c11b53b8c0590ee4e08639518a6b31f18bcce11d8af;sha256sum "$O/fresh-source-native.blend"
