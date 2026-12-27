#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25;W=/workspace/scratch/95c7f6fd97aa;D="$R/fresh-replay-native-root-lane-v1";P="$R/japanese-maple-independent-reconstruction-r1"
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender
N="$R/no_network_official_blender_432_exec.py"
test "$#" -eq 1;test "$1" = ROOT_COORDINATED_MAPLE_V178_DIRECT_SOURCE_PATCH_NATIVE_LANE_ONLY
check(){ test -f "$1" && test ! -L "$1" && test "$(sha256sum "$1"|cut -d' ' -f1)" = "$2"; }
test "$(df -B1 --output=avail "$D"|tail -1)" -gt 4000000000
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 5500000
check "$N" 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
check "$P/native_patch_maple_v178_actual_first_leaf_and_coherent_loam.py" 88f7c4f9a7eb2406c6c37109b3b61ab60b99cffcd55014e2bcb470eee970296f
check "$P/native_install_maple_v176_two_real_veined_leaves.py" 14432897d8b2f26fc22d3ef538c77879df8bdfb454fad776398c87e4df57b260
check "$P/native_install_maple_v177_coherent_existing_seedling_loam.py" f899237c5d0c038fc71030349f58dbea94ffef3fc2782f04eeedab2cafc59aa8
check "$P/native_maple_v173_physical_palmate_leaf_fields.py" 658589fc73b7cb5fb28770054631aa88c855542336b3e4834b5ec86d88f2839d
check "$P/native_maple_v14_leaf_fields.py" b7927963aed7731fc70dd28f32cbbb0bbd1119fc1c93d9ae2eaf876beec96cc5
check "$W/japanese-maple-v176-first-two-physical-vein-relief-source/source-proof.json" 936f00c758d684238bd84bfa3158b5d58d98a9756c718477527dfc0ee41e6bdb
check "$W/japanese-maple-v176-first-two-physical-vein-relief-source/actual-first-two-physical-palmate-venation-source.json" 8d9299d321b3435e44f37e4165ec289cbef9e8785925ceb731f77831eaf32bb8
check "$W/japanese-maple-v176-first-two-physical-vein-relief-source/independent-physical-vein-proof.json" fd75bcc2a657028e9cc44d2f3518bcbc60282466df238c11a57ff12bdf6eb367
check "$W/japanese-maple-v1752-continuous-native-source-microhabitat/source-proof.json" 9dc1045ac85f14055050354d962a21689026feaac53bd1d08bd8e174440010ca
check "$W/japanese-maple-v1752-continuous-native-source-microhabitat/actual-seedling-microhabitat-source.json" b517488e3c27a340941f70aa69fe17358b3c917204de40898d69875d8ed0f511
check "$W/japanese-maple-v177-actual-coherent-seedling-loam-source/source-proof.json" c04f1d127604e225afe2ba2a5319f167999b3527cf2ae7dad6c575b595323548
check "$W/japanese-maple-v177-actual-coherent-seedling-loam-source/actual-existing-actor-coherent-loam-material-source.json" bc6aa0a3ccd139b9546e175b76a7d42e4cdab5f616dd08bf24d39506f1b6f319
check "$W/japanese-maple-v177-actual-coherent-seedling-loam-source/actual-source-local-coherent-loam-field.raw" a6fce2e0dd883057911ea8577b261ac2173cb1ab15e11a50c92169e3d979b9a2
check "$D/independent-maple-author-v1752/fresh-source-native.blend" bc78c6a11e570484d96579e93e829c3fad9cd5678916bb0a58e7ff0e6d39e3ef
check "$D/independent-maple-stock-static-v17522/stock.json" dd9166585c8f36652030cbcefa6784bd7c6fbfb16fc1637f78951c7d6e7fc203
check "$D/independent-maple-stock-date-43-v17522/stock.json" 694b5c47af3ee8544ae27268c959e3889fea2ebaa51c68582319925df0aec218
check "$D/independent-maple-v17522-actual-f43-basal/receipt.json" 1e6f6002381bd45ad1c4c3d5adb8b5bffe664245f0bc2d052a3c7e6ef0701283
master="$D/independent-maple-author-v1752/fresh-source-native.blend";st="$D/independent-maple-stock-static-v17522/stock.json";dt="$D/independent-maple-stock-date-43-v17522/stock.json";op="$D/independent-maple-v17522-actual-f43-basal/receipt.json"
leaf="$W/japanese-maple-v176-first-two-physical-vein-relief-source";oldhab="$W/japanese-maple-v1752-continuous-native-source-microhabitat";loam="$W/japanese-maple-v177-actual-coherent-seedling-loam-source";A="$P/native_patch_maple_v178_actual_first_leaf_and_coherent_loam.py"
O="$D/independent-maple-author-v178";test ! -e "$O";mkdir -m700 "$O";mkdir -m700 "$O"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s 300s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$O/home" TMPDIR="$O/tmp" BLENDER_USER_CONFIG="$O/config" XDG_CACHE_HOME="$O/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$A" -- "$master" "$st" "$dt" "$op" "$leaf" "$oldhab" "$loam" "$O/fresh-source-native.blend" --permit ROOT_COORDINATED_MAPLE_V178_DIRECT_SOURCE_PATCH_ONLY
) 9>/tmp/anuxeve-native.lock >"$O/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$O/native.log"
test -s "$O/fresh-source-native.blend";check "$master" bc78c6a11e570484d96579e93e829c3fad9cd5678916bb0a58e7ff0e6d39e3ef;sha256sum "$O/fresh-source-native.blend"
