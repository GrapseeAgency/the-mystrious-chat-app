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
test "$permit" = ROOT_COORDINATED_EUC_V651_INDEPENDENT_DATE_NATIVE_LANE_ONLY
test "$(sha256sum "$N" | cut -d' ' -f1)" = 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
test "$(df -B1 --output=avail "$W" | tail -1)" -gt 2000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000
test "$species" = eucalyptus
case "$species" in
 eucalyptus)
 A="$E/native_rebuild_from_exact_replay_source_v61.py"; AS=fd178843553982ed80f7b68e0000ba7dd29ebf25298dbca97505e1e3c9db809b
 S="$E/verify_fresh_replayed_native_source_v61.py"; SS=cb173018ca5b09d6d7656a83a55f605ec4f11fbce3c5d07cae5708aafa79a35c
 dirs=("$W/euc-e5-source-rebuild-r1" "$W/euc-e5-positive-root-chart-r4" "$W/euc-e5-late-bole-r2" "$W/euc-e5-physical-roll-r1")
 taildirs=("$W/euc-e5-age-specific-strata-r1" "$W/euc-e5-close-paper-source-r1" "$W/euc-v43-independent-peel-age-layer-source" "$W/euc-v44-secondary-flakes-all-witness-source" "$W/euc-v45-broad-primary-lamina-witness-source" "$W/euc-v46-root-tube-crest-source-v4" "$W/euc-v49-real-cortex-relief-source-v2" "$W/euc-v49-relief-paper-separation-source")
 adirs=("${dirs[@]}" "$W/euc-e5-combined-mature-r1" "${taildirs[@]}" "$W/euc-v61-weather-phase-metric-raised-free-lip-cortex-source")
 sdirs=("${dirs[@]}" "${taildirs[@]}" "$W/euc-v50-exposed-cortex-source-material-audit-v2" "$W/euc-v61-weather-phase-metric-raised-free-lip-cortex-source")
 ap=ROOT_COORDINATED_FRESH_E5_REPLAY_SOURCE_ONLY_AUTHOR; sp=ROOT_COORDINATED_FRESH_REPLAY_INDEPENDENT_STOCK_ONLY;;
 spruce)
 A="$P/native_rebuild_replayed_spruce_source_v41.py"; AS=ee41660617b5738bb75c22257993fc8612fdf7029be9464a4bb1ed4c878ddc6b
 S="$P/verify_fresh_replayed_spruce_native_v41.py"; SS=ca405b4436f85f8a41c9f037fc17750454c9f74c47b9f4c95b057d6449541b26
 adirs=("$W/spruce-d6-source-rebuild-r1" "$W/spruce-d6-juvenile-root-r1" "$W/spruce-d6-root-relative-key-proof" "$W/spruce-d6-juvenile-needle-r1"); sdirs=("${adirs[@]}")
 ap=ROOT_COORDINATED_FRESH_D6_REPLAY_SOURCE_ONLY_AUTHOR; sp=ROOT_COORDINATED_FRESH_D6_REPLAY_INDEPENDENT_STOCK_ONLY;;
 *) exit 29;;
esac
test "$(sha256sum "$A" | cut -d' ' -f1)" = "$AS"; test "$(sha256sum "$S" | cut -d' ' -f1)" = "$SS"
if [ "$species" = eucalyptus ]; then
 test "$(sha256sum "$E/native_install_v61_temporally_separated_host_bound_cortex.py"|cut -d' ' -f1)" = c478df79cc12f3b5a83985d1098ed03dd26ac3830a3b5f8a18e2a3cef76ccf42
 test "$(sha256sum "$E/verify_native_v61_actual_host_bound_cortex.py"|cut -d' ' -f1)" = 0a3e7e00d0d8d3c9bae31e42e7a8ca2a2428d44f08fd0fed62684e7b2e481f7a
 test "$(sha256sum "$E/v61-actual-swept-host-source-and-visibility-proof.json"|cut -d' ' -f1)" = 7152cc0542a118851a16c8ec18f2b24646f36cd53c444accec2a58f158a21775
 test "$(sha256sum "$E/v61-actual-host-shell-source-projection-proof.json"|cut -d' ' -f1)" = c4ae77af33de8522d4e5e0a1971c99bed246ccf8514167463667b628a6ae98e7
 test "$(sha256sum "$W/euc-v61-weather-phase-metric-raised-free-lip-cortex-source/source-proof.json"|cut -d' ' -f1)" = 43f60a5f871d802fdf92c03c902f7a90c05d558896d8c24c1ba5b91c9757800f
 test "$(sha256sum "$W/euc-v61-weather-phase-metric-raised-free-lip-cortex-source/new-host-bound-cortical-shell-source.json"|cut -d' ' -f1)" = 78ce662772afd7376dfc66ce29f9f2562351f3db5d6493688ec2ef546f7476a2
 test "$(sha256sum "$E/native_age_specific_strata_from_exact_fields_v50.py"|cut -d' ' -f1)" = 4ac5d99260b2e6cd42ec22301b40b9e7361dd55e371fc1f929e17d933617c4ed
 test "$(sha256sum "$E/native_install_v43_additive_peel_cohorts_v432.py"|cut -d' ' -f1)" = af7cbfa45c0ea265ccb1a11beb10231028a74aff88bc61f05f3b8e0cd446bb98
 test "$(sha256sum "$W/euc-v43-independent-peel-age-layer-source/source-proof.json"|cut -d' ' -f1)" = b2d3186b75c77bb261c30cb4c959178e242bfefcf653a479f54a1fbeecbbe94b
 test "$(sha256sum "$W/euc-v43-independent-peel-age-layer-source/new-accepted-peel-source.json"|cut -d' ' -f1)" = 96afc30d9309ae1f9dcf206ea264942f40a9d04133b7b4d24a6254e54786318a
 test "$(sha256sum "$E/native_install_v44_small_torn_flakes.py"|cut -d' ' -f1)" = 61f95ef6281dadd2fe5cd679b3c365b5011626f8728d2dc0339f83e09b740bff
 test "$(sha256sum "$W/euc-v44-secondary-flakes-all-witness-source/source-proof.json"|cut -d' ' -f1)" = 9511fe59efa0c2c3438b5de9d9f804e4bc266345b8bbbea3f01d93854824f006
 test "$(sha256sum "$W/euc-v44-secondary-flakes-all-witness-source/new-accepted-secondary-flake-source.json"|cut -d' ' -f1)" = 641593ff62b7450df80935918679702909221c347992e3db695c9fcb2574a09a
 test "$(sha256sum "$E/native_install_v45_broad_primary_laminae.py"|cut -d' ' -f1)" = aff03426ec2803bc58e14e3f47df5624e7e8bbe7bbdcf77a9c09f2bce846b355
 test "$(sha256sum "$E/native_install_v46_actual_root_flank_crest.py"|cut -d' ' -f1)" = 48a223d547b158e89b89a4b2a071dd64d666868a20cdc9f8eb1d41d89195bdee
 test "$(sha256sum "$E/verify_fresh_replayed_native_source_v49_core.py"|cut -d' ' -f1)" = bbb14836fb3e495c3d8736b33d64c4fd727eeb15d5e131f9b3e287cbbe25d37f
 test "$(sha256sum "$W/euc-v46-root-tube-crest-source-v4/source-proof.json"|cut -d' ' -f1)" = 5b8af3cc5fc47707401bdf36456866ad86d963f5821c92bc333590a840e8c258
 test "$(sha256sum "$W/euc-v46-root-tube-crest-source-v4/new-root-tube-crest-target.f32"|cut -d' ' -f1)" = 03a93d6b64d4b0b8fd3e926c6112425e52a0dec7878ce344f50cc79c83dfd16a
 test "$(sha256sum "$W/euc-v45-broad-primary-lamina-witness-source/source-proof.json"|cut -d' ' -f1)" = 316123c07a9b83d79a8c913878d11b921da51a70c3a3bada4755a5b4817baeb3
 test "$(sha256sum "$W/euc-v45-broad-primary-lamina-witness-source/new-accepted-broad-primary-lamina-source.json"|cut -d' ' -f1)" = 3dafdc870a98a704ab9507bf993edf94ef186ab4d26cde2cdbac07d4acd6988b
 test "$(sha256sum "$E/native_install_v49_actual_day_cortex_relief.py"|cut -d' ' -f1)" = fcb5083ecd0ba7b108960d674c4f485909319558685946f52bac2eb90b8b6500
 test "$(sha256sum "$W/euc-v50-exposed-cortex-source-material-audit-v2/source-proof.json"|cut -d' ' -f1)" = d7f477f6fbac817570faa848a6fe82008cf4cc532b6b9a3470a60d200ffaad4c
 test "$(sha256sum "$W/euc-v49-real-cortex-relief-source-v2/source-proof.json"|cut -d' ' -f1)" = cb8d73348fa7f7e8c91023573e264b5ac8554282761fe6106f31aba526ecb533
 test "$(sha256sum "$W/euc-v49-real-cortex-relief-source-v2/new-cortex-day-relief-poses.f32"|cut -d' ' -f1)" = 3c3698277120ea2181ff2dcd128c0b8a68e468399da0df96915674805045ab45
 test "$(sha256sum "$W/euc-v49-relief-paper-separation-source/source-proof.json"|cut -d' ' -f1)" = 6704c5611d7886a16c4273519c84af2fe919b212d72b72edcbdf5ea1cf8f4e36
fi
python3 -I -B - "$R" <<'PY'
import hashlib,json,sys
from pathlib import Path
r=Path(sys.argv[1]);m=r/'eucalyptus-github-reconstruction-r1/fresh-replay-source-closure-manifest-r1.json'
for row in json.loads(m.read_bytes())['files']:
    p=r/row['path'];assert p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
PY
V="$E/verify_euc_v611_independent_static_scopes.py"
test "$(sha256sum "$E/verify_euc_v611_independent_static_scopes.py"|cut -d' ' -f1)" = ad457ba1fe65b7d80436cb7905630c9969cf7b94018d295b3561479b703ac986
test "$(sha256sum "$E/verify_euc_v611_static_lineage_and_material_domains.py"|cut -d' ' -f1)" = 189f7aac1dbb343b896490646773dfcf45ff99f8163696bc44dc8c3f4b3c19ef
test "$(sha256sum "$E/verify_native_v611_actual_host_bound_cortex_cached.py"|cut -d' ' -f1)" = 587f4ce1efbdfdd080fcf77831c431f267eb34024c13abed0fbf9ba58f03abe9
test "$(sha256sum "$E/verify_fresh_replayed_native_source_v65.py"|cut -d' ' -f1)" = a6b6e95e9788f3122f66d16dc9751b380c4f7a585067d4983e68836e6605ed81
test "$(sha256sum "$E/verify_fresh_replayed_native_v65_date_core.py"|cut -d' ' -f1)" = 48ec5cff0bdc8d07983d9ad107961a12676322a246f4b3b489fffc75c4c77449
test "$(sha256sum "$E/verify_native_euc_v65_preserved_lineage_and_root.py"|cut -d' ' -f1)" = d8de6f99a55fe705b0c69db5c5be937ee3b1d7a906a76589cf83c48d873aa705
test "$(sha256sum "$E/verify_native_v65_preserved_old_shell_source.py"|cut -d' ' -f1)" = a2892a8a89ce8cf5dc945f35667974ce62cdfc966246796e8d25fdaa674a6678
test "$(sha256sum "$E/verify_native_euc_v65_actual_refined_shell_stock.py"|cut -d' ' -f1)" = 22ef71b6104996f3693dbe035809749678e5ae6280bee78e031614241408c8f3
test "$(sha256sum "$E/native_install_v62_young_root_foot.py"|cut -d' ' -f1)" = f2aa69e31b946e0a714aa1d143fe753181bd7990d55de039ce9eb4ff037ca3b3
test "$(sha256sum "$W/euc-v62-young-root-foot-source/source-proof.json"|cut -d' ' -f1)" = ea1207e170f214744d6f6dad0c79f88386dad59b77ee94b8f9f782dfa6808148
test "$(sha256sum "$W/euc-v62-young-root-foot-source/independent-3d-proof.json"|cut -d' ' -f1)" = a9256db21345f6ed28f5be2c85765498507780f1b68bf521da87ad0bd7542dc3
test "$(sha256sum "$W/euc-v62-young-root-foot-source/young-root-foot-target.f32"|cut -d' ' -f1)" = 95659423ea288670fce3bd8be0376711ec0873a45d31c1f10a690627521b74e9
test "$(sha256sum "$W/euc-v631-exact-boundary-convex-source/source-proof.json"|cut -d' ' -f1)" = 96c2fcd55c22194ada688ad50f231463225898f00463d71185e4014f2716734e
test "$(sha256sum "$W/euc-v631-exact-boundary-convex-source/actual-refined-real-shell-source.json"|cut -d' ' -f1)" = fa8e8343ac8d9a2c53b5ed66c1643a9b18f84c8b6cfda41c891c832bb1183215
test "$(sha256sum "$W/euc-v631-exact-boundary-convex-source/independent-exact-inherited-sweep-proof.json"|cut -d' ' -f1)" = bf82b4b0b67c898573f5c53060fa984870845bda6ab008b4485f806a6cc59745
test "$(sha256sum "$W/euc-v641-exact-cortex-fibre-chart-source/source-proof.json"|cut -d' ' -f1)" = 59e15963ef6742162f2eeaeea3d3d27d55e71ce903d88054c5b22de6b983632b
test "$(sha256sum "$W/euc-v641-exact-cortex-fibre-chart-source/actual-refined-metric-fibre-fields.json"|cut -d' ' -f1)" = dfd717bff934ff2c108547420eec5eca9e144789e3817fa073ba1340023ed126
test "$(sha256sum "$E/verify_native_euc_v651_actual_refined_shell_date_stock.py"|cut -d' ' -f1)" = 8aa030f7cfaea2b623cd41b8498fdb5a2042b00cf3267e2ba2610948ed1906df
test "$(sha256sum "$E/verify_fresh_replayed_native_source_v651_date.py"|cut -d' ' -f1)" = 45980471b47b609150b68370651e5e20b7a4ebaf5ffa6bf84033bbff6f913b07
V="$E/verify_fresh_replayed_native_source_v651_date.py"
young="$W/euc-v62-young-root-foot-source";refined="$W/euc-v631-exact-boundary-convex-source";fibres="$W/euc-v641-exact-cortex-fibre-chart-source";prior="$D/eucalyptus-v61-static-composed-v611/stock.json"
test "$(sha256sum "$prior"|cut -d' ' -f1)" = cc33f9d03ddfe5a9488d18ff284eb597f3228bfbe2ef010893db76f469adad96
test "$#" -ge 1;hash="$1";shift;master="$D/eucalyptus-author-v65/fresh-source-native.blend";test -f "$master" && test ! -L "$master";test "$(sha256sum "$master"|cut -d' ' -f1)" = "$hash"
suffix="";f=()
case "$mode" in date)test "$#" -eq 1;case "$1" in 43|423);;*)exit 29;;esac;suffix="-$1";f=(--frame "$1");;
*)exit 29;;esac
work="$D/eucalyptus-v651-stock-$mode$suffix";test ! -e "$work";mkdir -m700 "$work";receipt="$work/stock.json";time=120s
cmd=(--background "$master" --threads 2 --python-exit-code 17 -P "$V" -- "$master" "$hash" "${sdirs[@]}" "$young" "$refined" "$fibres" "$prior" "$mode" "$receipt" "${f[@]}" --permit ROOT_COORDINATED_EUC_V651_INDEPENDENT_DATE_STOCK_ONLY)
mkdir -m 700 "$work"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s "$time" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup "${cmd[@]}"
) 9>/tmp/anuxeve-native.lock >"$work/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$work/native.log"
test -s "$receipt";test "$(sha256sum "$master"|cut -d' ' -f1)" = "$hash";sha256sum "$receipt"
