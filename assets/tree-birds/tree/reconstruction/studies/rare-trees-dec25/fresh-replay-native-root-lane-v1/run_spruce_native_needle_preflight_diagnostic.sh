#!/usr/bin/env bash
set -euo pipefail
umask 077
R=/workspace/shared/rare-trees-dec25; D="$R/fresh-replay-native-root-lane-v1"; P="$R/spruce-github-reconstruction-r1"; W=/workspace/scratch/95c7f6fd97aa
B=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender;N="$R/no_network_official_blender_432_exec.py";S="$P/diagnose_spruce_d6_native_source_needle_fields.py"
test "$#" -eq 1; test "$1" = ROOT_COORDINATED_D6_NATIVE_EXACT_NON_DIRECTION_DIAGNOSTIC_ONLY
test "$(sha256sum "$N"|cut -d' ' -f1)" = 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd
test "$(sha256sum "$S"|cut -d' ' -f1)" = cac2d42cdaa426a1558bb5438f879e9e38b09ec6d3c26d1c6674e760fb1a2d6c
test "$(sha256sum "$P/native_rebuild_replayed_spruce_source_v41.py"|cut -d' ' -f1)" = ee41660617b5738bb75c22257993fc8612fdf7029be9464a4bb1ed4c878ddc6b
test "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000
O="$D/spruce-native-needle-field-diagnostic-v1";test ! -e "$O";mkdir -m 700 "$O";mkdir -m 700 "$O"/{home,tmp,config,cache}
(
 flock -n 9
 /usr/bin/timeout --kill-after=9s 60s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$O/home" TMPDIR="$O/tmp" BLENDER_USER_CONFIG="$O/config" XDG_CACHE_HOME="$O/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$N" "$B" --disable-autoexec --factory-startup --background --threads 2 --python-exit-code 17 -P "$S" -- "$W/spruce-d6-source-rebuild-r1" "$W/spruce-d6-juvenile-root-r1" "$W/spruce-d6-root-relative-key-proof" "$W/spruce-d6-juvenile-needle-r1" "$O/result" --permit "$1"
) 9>/tmp/anuxeve-native.lock >"$O/native.log" 2>&1
! grep -qE 'Error in PyDriver|BPY_driver_exec: restricted|Traceback \(most recent' "$O/native.log"
test -s "$O/result/receipt.json" && test -s "$O/result/actual-native-original-needle-rows.json";sha256sum "$O/result/"*.json
