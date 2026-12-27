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
test "$permit" = ROOT_COORDINATED_FRESH_SPRUCE_R541_NATIVE_STOCK_ONLY
test "$(sha256sum "$N" | cut -d' ' -f1)" = 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
test "$(df -B1 --output=avail "$W" | tail -1)" -gt 2000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 5500000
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
 A="$P/native_rebuild_replayed_spruce_source_r54.py"; AS=a99d90f0e6d6de7a52fda7229d52534a09883ae382f06b56601482f11fb09783
 S="$P/verify_fresh_replayed_spruce_native_r541.py"; SS=588ae352a49dcf947791c7d6acfdb20ed8380e3f4216635b54051e68b9dfcfc6
 adirs=("$W/spruce-d6-source-rebuild-r1" "$W/spruce-d6-juvenile-root-r1" "$W/spruce-d6-root-relative-key-proof" "$W/spruce-d6-juvenile-needle-r1" "$W/spruce-d6-interwhorl-r2-source" "$D/spruce-native-needle-field-diagnostic-v1/result" "$W/spruce-d6-r51-first-flush-recheck" "$W/spruce-d6-r52-bounded-native-key-schedule" "$W/spruce-d6-r53-early-actual-root-crest-screen" "$W/spruce-d6-juvenile-cambium-r53-source"); sdirs=("${adirs[@]}"); adirs+=("$P/d6-r54-packed-exact-cambium-age-field-source-proof.json")
 ap=ROOT_COORDINATED_FRESH_D6_REPLAY_SOURCE_ONLY_AUTHOR; sp=ROOT_COORDINATED_FRESH_D6_REPLAY_INDEPENDENT_STOCK_ONLY;;
 *) exit 29;;
esac
test "$(sha256sum "$A" | cut -d' ' -f1)" = "$AS"; test "$(sha256sum "$S" | cut -d' ' -f1)" = "$SS"
test "$(sha256sum "$P/native_install_fresh_d6_interwhorl.py"|cut -d' ' -f1)" = ce969bfd45c2cd141998a26d904d42ff49fd6c618b696c036965c3f0f5dca3e7
test "$(sha256sum "$P/native_spruce_r21_exact_authoritative_needle_merge.py"|cut -d' ' -f1)" = 9ee98afef5e65e60c4fce3f2469633f440115d6cbbaf7a1c2dae993772b234b3
test "$(sha256sum "$P/native_spruce_r51_accepted_first_flush.py"|cut -d' ' -f1)" = b1a062376228be3446a41dfe93cfb4bba4ecb33cd31f93da5439190c444d9366
test "$(sha256sum "$P/native_install_spruce_r53_actual_cambium_edges_socket.py"|cut -d' ' -f1)" = 0d32daa82b7bb84fbc8476492cba4d477ab1c44479b1d4502c3b6bbd31e5dc29
test "$(sha256sum "$P/verify_native_spruce_r54_actual_cambium_stock.py"|cut -d' ' -f1)" = e0b159e3e64db89e051a8c8fca179485fed5b9abe51777a7570e7bff2456c2f1
test "$(sha256sum "$P/verify_native_spruce_r541_actual_cambium_stock.py"|cut -d' ' -f1)" = 69870ec14d1c714040461fe1a8a217bb2662bf959c7b93c053ee5206556482ae
test "$(sha256sum "$D/spruce-r54-static-native-sdna-identity-failure-readback.json"|cut -d' ' -f1)" = 0f852a996dc4278f3e1a2105d4070009ba98097720c67a4e33a556ef2df43afd
test "$(sha256sum "$W/spruce-d6-r52-bounded-native-key-schedule/source-proof.json"|cut -d' ' -f1)" = 28634a27277e0612c506d46148bd042246c59562e22a984be06309b6d98ab3cb
test "$(sha256sum "$W/spruce-d6-r52-bounded-native-key-schedule/bounded-native-relative-keys.f32"|cut -d' ' -f1)" = f54c42adaf1350b1365b61c839306b99b0d0d71c3e08f404c2b969e9915347c7
test "$(sha256sum "$W/spruce-d6-r53-early-actual-root-crest-screen/source-proof.json"|cut -d' ' -f1)" = caa5f50fd5200cfa29f4ca1afdf4b27159a2d92829c8711815d98d1bb4b49e29
test "$(sha256sum "$P/verify_fresh_replayed_spruce_native_r54_core.py"|cut -d' ' -f1)" = cb31744b3e43ead3880c8fc3140b52162043fba731f6d93a3493e0e90abc7200
test "$(sha256sum "$W/spruce-d6-r51-first-flush-recheck/source-proof.json"|cut -d' ' -f1)" = 154823a1dc943dc0d23607f65b416fe43f080e757814e454b3babfb60576fef5
test "$(sha256sum "$W/spruce-d6-r51-first-flush-recheck/new-cambium-first-flush-needle-sites.json"|cut -d' ' -f1)" = 2c6c25eb595d6a6cd8f3fd33af6851ad77f793b73fbf02abcb1d2c3e58c36174
test "$(sha256sum "$W/spruce-d6-juvenile-cambium-r53-source/derived-only-proof.json"|cut -d' ' -f1)" = 2b096c324d5b3908c87614195fcea97e637052d270abd2abea11645801a28cec
test "$(sha256sum "$P/d6-r52-root-only-needle-preservation-source-proof.json"|cut -d' ' -f1)" = e4d16e4d9fbec31abb21c02d693b26be87513e705bee4974ee141ba7d127b823
test "$(sha256sum "$P/verify_native_spruce_r21_authoritative_needle_source.py"|cut -d' ' -f1)" = c60b6f7b546b03b36262e78c54b1e094a4057b8223f12992c4e461af1bb8f106
test "$(sha256sum "$D/spruce-native-needle-field-diagnostic-v1/result/receipt.json"|cut -d' ' -f1)" = c564b1e167e3fc88603d2e9802c6b8f5d78915cd832787250ea488d8a838a0d3
test "$(sha256sum "$D/spruce-native-needle-field-diagnostic-v1/result/actual-native-original-needle-rows.json"|cut -d' ' -f1)" = c295b4ede32d4e9fb5150617ccd237279d5357fb98925e42523e697a57075dbd
test "$(sha256sum "$W/spruce-d6-interwhorl-r2-source/source-proof.json"|cut -d' ' -f1)" = f3cefcaa546aa43f8d311495d3e5d9c7104cb1253a4dd41f2e7f4b0e76181ecd
test "$(sha256sum "$W/spruce-d6-interwhorl-r2-source/actual-interwhorl-shoot-meshes.json"|cut -d' ' -f1)" = 8461e1a92d7532392b5aaa75b2eb3a627789bc6b186c467f85adb824e7bc471c
test "$(sha256sum "$P/native_install_spruce_r54_packed_cambium_age_field.py"|cut -d' ' -f1)" = f79f90c7b76be8e0aeea3ef5a9dbfd8a78478abce4d852073e272662324bd06c
test "$(sha256sum "$P/d6-r54-packed-exact-cambium-age-field-source-proof.json"|cut -d' ' -f1)" = 01065f3fccb6b4b33659efcf18e69fa3ba522a5fa5f57da8f928746d9b7b61b6
if [ "$species" = eucalyptus ]; then test "$(sha256sum "$E/native_age_specific_strata_from_exact_fields_v31.py"|cut -d' ' -f1)" = bd0703ff746ae4eba003e4f6d366c4f516d6886885d696196e5cc481e985569f; fi
python3 -I -B - "$R" <<'PY'
import hashlib,json,sys
from pathlib import Path
r=Path(sys.argv[1]);m=r/'eucalyptus-github-reconstruction-r1/fresh-replay-source-closure-manifest-r1.json'
for row in json.loads(m.read_bytes())['files']:
    p=r/row['path'];assert p.is_file() and not p.is_symlink() and p.stat().st_size==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
PY
case "$mode" in
 static|date)
 test "$#" -ge 1; hash="$1"; shift
 O="$D/$species-author-r54"; master="$O/fresh-source-native.blend"; test -f "$master" && test ! -L "$master"; test "$(sha256sum "$master"|cut -d' ' -f1)" = "$hash";test "$hash" = 52cc02874ba546351337dfc3567746f6701c71ff2915363e141987d3e1567465
 if [ "$mode" = date ]; then test "$#" -eq 1; [[ "$1" =~ ^[0-9]+$ ]]; frame="$1"; suffix="-$frame"; f=(--frame "$frame"); else test "$#" -eq 0; suffix=""; f=(); fi
 work="$D/$species-stock-$mode$suffix-r541"; test ! -e "$work"; mkdir -m 700 "$work"; receipt="$work/stock.json"
 cmd=(--background "$master" --threads 2 --python-exit-code 17 -P "$S" -- "$master" "$hash" "${sdirs[@]}" "$mode" "$receipt" "${f[@]}" --permit "$sp"); time=180s ;;
 *) exit 29;;
esac
mkdir -m 700 "$work"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s "$time" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp" BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup "${cmd[@]}"
) 9>/tmp/anuxeve-native.lock >"$work/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$work/native.log"
if [ "$mode" = author ]; then test -s "$master"; sha256sum "$master"; else test -s "$receipt"; test "$(sha256sum "$master"|cut -d' ' -f1)" = "$hash"; sha256sum "$receipt"; fi
