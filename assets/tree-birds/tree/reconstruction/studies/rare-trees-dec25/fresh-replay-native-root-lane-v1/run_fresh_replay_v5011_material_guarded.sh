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
test "$permit" = ROOT_COORDINATED_FRESH_REPLAY_V5011_NATIVE_LANE_ONLY
test "$(sha256sum "$N" | cut -d' ' -f1)" = 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
test "$(df -B1 --output=avail "$W" | tail -1)" -gt 2000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000
test "$species" = eucalyptus
case "$species" in
 eucalyptus)
 A="$E/native_author_euc_v5011_actual_material_patch.py"; AS=f279b91192c52707534023ace7f6efb00632bc5748cc98bbcf19dffb55629c0e
 S="$E/verify_fresh_replayed_native_source_v5011.py"; SS=20e8dc6e18321fbbb2c9f062784b9b95fda99f9ad104860c12051afe88126f32
 dirs=("$W/euc-e5-source-rebuild-r1" "$W/euc-e5-positive-root-chart-r4" "$W/euc-e5-late-bole-r2" "$W/euc-e5-physical-roll-r1")
 taildirs=("$W/euc-e5-age-specific-strata-r1" "$W/euc-e5-close-paper-source-r1" "$W/euc-v43-independent-peel-age-layer-source" "$W/euc-v44-secondary-flakes-all-witness-source" "$W/euc-v45-broad-primary-lamina-witness-source" "$W/euc-v46-root-tube-crest-source-v4" "$W/euc-v49-real-cortex-relief-source-v2" "$W/euc-v49-relief-paper-separation-source")
 adirs=("${dirs[@]}" "$W/euc-e5-combined-mature-r1" "${taildirs[@]}")
 sdirs=("${dirs[@]}" "${taildirs[@]}" "$W/euc-v50-exposed-cortex-source-material-audit-v2")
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
 test "$(sha256sum "$E/native_patch_euc_v5011_actual_exposed_cortex_material.py"|cut -d' ' -f1)" = 98f84bd7c5455827b5b01331f15b4c0080ea9f678668a7ff864b769170436914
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
case "$mode" in
 author)
 test "$#" -eq 0
 O="$D/$species-author-v5011"; test ! -e "$O"; mkdir -m 700 "$O"; master="$O/fresh-source-native.blend"
 old="$D/eucalyptus-author-v49/fresh-source-native.blend";st="$D/eucalyptus-stock-static-v49/stock.json";dt="$D/eucalyptus-stock-date-423-v49/stock.json"
 test "$(sha256sum "$old"|cut -d' ' -f1)" = 0dcd3bdffc4d2b668578ec734cc10570a22601dc69b70c9efaa56d6c8765b7db
 test "$(sha256sum "$st"|cut -d' ' -f1)" = f59b759a9d992a3affd0a1414a6118c03418ab1ed05b0dddc441347dd5e18354
 test "$(sha256sum "$dt"|cut -d' ' -f1)" = 08e7807af15503f490dc642bc7bae98f846c4940006d4da5a6cfdabee163d37a
 work="$O"; cmd=(--background "$old" --threads 2 --python-exit-code 17 -P "$A" -- "$old" "$st" "$dt" "$master" "$W/euc-e5-source-rebuild-r1" "$W/euc-e5-age-specific-strata-r1" "$W/euc-v50-exposed-cortex-source-material-audit-v2/source-proof.json" --permit ROOT_COORDINATED_ACTUAL_EUC_V5011_MATERIAL_ONLY_AUTHOR); time=180s ;;
 static|date)
 test "$#" -ge 1; hash="$1"; shift
 O="$D/$species-author-v5011"; master="$O/fresh-source-native.blend"; test -f "$master" && test ! -L "$master"; test "$(sha256sum "$master"|cut -d' ' -f1)" = "$hash"
 if [ "$mode" = date ]; then test "$#" -eq 1; [[ "$1" =~ ^[0-9]+$ ]]; frame="$1"; suffix="-$frame"; f=(--frame "$frame"); else test "$#" -eq 0; suffix=""; f=(); fi
 work="$D/$species-stock-$mode$suffix-v5011"; test ! -e "$work"; mkdir -m 700 "$work"; receipt="$work/stock.json"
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
