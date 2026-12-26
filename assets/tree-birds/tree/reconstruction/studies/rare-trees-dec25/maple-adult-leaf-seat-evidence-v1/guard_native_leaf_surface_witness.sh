#!/usr/bin/env bash
# One actual read-only Maple GN petiole/wood surface diagnostic. Existing
# stock native no-network, same 75s, 7GiB/two-thread/resource guard. Fresh
# result only, no source save/render, no hidden-state exception.
set -euo pipefail
umask 077
b=/workspace/shared/rare-trees-dec25;here="$b/maple-adult-leaf-seat-evidence-v1";src="$here/native_leaf_surface_witness.py";g="$b/no_network_native_exec.py";old="$b/japanese-maple/native-author-guarded-structural-v11";m0="$old/Japanese-Maple-Structural-V11.blend";s0="$old/reopen-proof.json";cache="$b/japanese-maple/adult-leaf-source-seat-evidence-verified-v1";root="$b/japanese-maple/native-adult-leaf-seat-witness-v1"
test -n "${RARE_NATIVE_SLOT:-}"||exit 29
[ "$#" = 5 ]||exit 30;mode="$1";mp="$2";rp="$3";sp="$4";pp="$5"
[[ "$mp" =~ ^[a-f0-9]{64}$ ]]&&[[ "$rp" =~ ^[a-f0-9]{64}$ ]]||exit 30
for p in "$src" "$g" /usr/bin/blender "$m0" "$s0" "$cache/source-proof.json" "$cache/all-source-seat-distance-records.json" "$b/japanese-maple/v12-adult-phenology-source-proof.json";do test -f "$p"&&test ! -L "$p";done
printf '%s  %s\n' c9e56a899745447dc4825939c01a7ff554a84f49963d5129b827d9cf4025d1bc "$src" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54 "$m0" b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20 "$s0" 32180123ce81470958adbe442de90957b90e15e79e56a93280c9bb5f172287e8 "$cache/source-proof.json" 86982f20978521c62ba4484b7898bc12abc962c82361852333440665b3ce607b "$cache/all-source-seat-distance-records.json" c714f385d76b10d0dde1c8fe58ffbd1eef3bbb7f609f0360911f4ec47dea730b "$b/japanese-maple/v12-adult-phenology-source-proof.json"|sha256sum --strict -c -
if [ "$mode" = old ];then
 [ "$mp" = e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54 ]&&[ "$rp" = b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20 ]&&[ "$sp" = - ]&&[ "$pp" = - ]||exit 30;master="$m0";receipt="$s0"
elif [ "$mode" = new ];then
 [[ "$sp" =~ ^[a-f0-9]{64}$ ]]&&[[ "$pp" =~ ^[a-f0-9]{64}$ ]]||exit 30;d="$b/japanese-maple/native-author-guarded-adult-year-v12";master="$d/Japanese-Maple-Adult-Year-V12.blend";receipt="$d/author-proof.json";prior="$d/verify-source/proof.json";phase="$d/verify-year-810-880/proof.json"
 for p in "$master" "$receipt" "$prior" "$phase";do test -f "$p"&&test ! -L "$p";done
 printf '%s  %s\n' "$sp" "$prior" "$pp" "$phase"|sha256sum --strict -c -
else exit 30;fi
printf '%s  %s\n' "$mp" "$master" "$rp" "$receipt"|sha256sum --strict -c -
[ "$(df -B1 --output=avail "$b"|tail -1)" -gt 2000000000 ]||exit 86
w="$root/$mode";out="$w/proof.json"
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 if [ ! -e "$root" ];then mkdir -m700 "$root";fi
 test -d "$root"&&test ! -L "$root"&&test ! -e "$w"&&test ! -L "$w";mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
 date -u '+actual native Maple petiole attachment witness %FT%TZ' >"$w/native.log"
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$src" -- "$mode" "$mp" "$rp" "$out" >>"$w/native.log" 2>&1
 ! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
 test -s "$out";printf '%s  %s\n' "$mp" "$master" "$rp" "$receipt"|sha256sum --strict -c -
 python3 -B - "$out" "$mode" "$mp" "$rp" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['diagnostic_complete']and q['actual_native_model_restored_unchanged']and q['mode']==sys.argv[2]and q['native_sha256']==sys.argv[3]and q['source_receipt_sha256']==sys.argv[4]and len(q['all_actual_point_geometry_rows'])==3304
PY
 sha256sum "$out"
) 9>/tmp/anuxeve-native.lock
