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
test "$permit" = ROOT_COORDINATED_FRESH_REPLAY_V46_NATIVE_LANE_ONLY
test "$(sha256sum "$N" | cut -d' ' -f1)" = 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
test "$(df -B1 --output=avail "$W" | tail -1)" -gt 2000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000
test "$species" = eucalyptus
case "$species" in
 eucalyptus)
 A="$E/native_rebuild_from_exact_replay_source_v46.py"; AS=beb6d8ac99653a8db2460fa06ec85c9c596ec6714638dc8a226d226448cc1875
 S="$E/verify_fresh_replayed_native_source_v46.py"; SS=98e8b2858ebb7e42d97d97a0d6bab6f97b2abfaa34b8025eed2e7a1fd2ac65a4
 dirs=("$W/euc-e5-source-rebuild-r1" "$W/euc-e5-positive-root-chart-r4" "$W/euc-e5-late-bole-r2" "$W/euc-e5-physical-roll-r1")
 taildirs=("$W/euc-e5-age-specific-strata-r1" "$W/euc-e5-close-paper-source-r1" "$W/euc-v43-independent-peel-age-layer-source" "$W/euc-v44-secondary-flakes-all-witness-source" "$W/euc-v45-broad-primary-lamina-witness-source" "$W/euc-v46-root-tube-crest-source-v4")
 adirs=("${dirs[@]}" "$W/euc-e5-combined-mature-r1" "${taildirs[@]}")
 sdirs=("${dirs[@]}" "${taildirs[@]}")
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
 test "$(sha256sum "$E/native_age_specific_strata_from_exact_fields_v44.py"|cut -d' ' -f1)" = a6428419140df5c62ca5ed293acfe3f6912df790a48d07b26a9851cbd39e5f32
 test "$(sha256sum "$E/native_install_v43_additive_peel_cohorts_v432.py"|cut -d' ' -f1)" = af7cbfa45c0ea265ccb1a11beb10231028a74aff88bc61f05f3b8e0cd446bb98
 test "$(sha256sum "$W/euc-v43-independent-peel-age-layer-source/source-proof.json"|cut -d' ' -f1)" = b2d3186b75c77bb261c30cb4c959178e242bfefcf653a479f54a1fbeecbbe94b
 test "$(sha256sum "$W/euc-v43-independent-peel-age-layer-source/new-accepted-peel-source.json"|cut -d' ' -f1)" = 96afc30d9309ae1f9dcf206ea264942f40a9d04133b7b4d24a6254e54786318a
 test "$(sha256sum "$E/native_install_v44_small_torn_flakes.py"|cut -d' ' -f1)" = 61f95ef6281dadd2fe5cd679b3c365b5011626f8728d2dc0339f83e09b740bff
 test "$(sha256sum "$W/euc-v44-secondary-flakes-all-witness-source/source-proof.json"|cut -d' ' -f1)" = 9511fe59efa0c2c3438b5de9d9f804e4bc266345b8bbbea3f01d93854824f006
 test "$(sha256sum "$W/euc-v44-secondary-flakes-all-witness-source/new-accepted-secondary-flake-source.json"|cut -d' ' -f1)" = 641593ff62b7450df80935918679702909221c347992e3db695c9fcb2574a09a
 test "$(sha256sum "$E/native_install_v45_broad_primary_laminae.py"|cut -d' ' -f1)" = aff03426ec2803bc58e14e3f47df5624e7e8bbe7bbdcf77a9c09f2bce846b355
 test "$(sha256sum "$E/native_install_v46_actual_root_flank_crest.py"|cut -d' ' -f1)" = 48a223d547b158e89b89a4b2a071dd64d666868a20cdc9f8eb1d41d89195bdee
 test "$(sha256sum "$E/verify_fresh_replayed_native_source_v46_core.py"|cut -d' ' -f1)" = 9dd61012192cc9c50b89dbac661c9a88b6424e442f1a69f7b44b64c25ded0d7f
 test "$(sha256sum "$W/euc-v46-root-tube-crest-source-v4/source-proof.json"|cut -d' ' -f1)" = 5b8af3cc5fc47707401bdf36456866ad86d963f5821c92bc333590a840e8c258
 test "$(sha256sum "$W/euc-v46-root-tube-crest-source-v4/new-root-tube-crest-target.f32"|cut -d' ' -f1)" = 03a93d6b64d4b0b8fd3e926c6112425e52a0dec7878ce344f50cc79c83dfd16a
 test "$(sha256sum "$W/euc-v45-broad-primary-lamina-witness-source/source-proof.json"|cut -d' ' -f1)" = 316123c07a9b83d79a8c913878d11b921da51a70c3a3bada4755a5b4817baeb3
 test "$(sha256sum "$W/euc-v45-broad-primary-lamina-witness-source/new-accepted-broad-primary-lamina-source.json"|cut -d' ' -f1)" = 3dafdc870a98a704ab9507bf993edf94ef186ab4d26cde2cdbac07d4acd6988b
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
 O="$D/$species-author-v46"; test ! -e "$O"; mkdir -m 700 "$O"; master="$O/fresh-source-native.blend"
 work="$O"; cmd=(--background --threads 2 --python-exit-code 17 -P "$A" -- "$master" "${adirs[@]}" --permit "$ap"); time=240s ;;
 static|date)
 test "$#" -ge 1; hash="$1"; shift
 O="$D/$species-author-v46"; master="$O/fresh-source-native.blend"; test -f "$master" && test ! -L "$master"; test "$(sha256sum "$master"|cut -d' ' -f1)" = "$hash"
 if [ "$mode" = date ]; then test "$#" -eq 1; [[ "$1" =~ ^[0-9]+$ ]]; frame="$1"; suffix="-$frame"; f=(--frame "$frame"); else test "$#" -eq 0; suffix=""; f=(); fi
 work="$D/$species-stock-$mode$suffix-v46"; test ! -e "$work"; mkdir -m 700 "$work"; receipt="$work/stock.json"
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
