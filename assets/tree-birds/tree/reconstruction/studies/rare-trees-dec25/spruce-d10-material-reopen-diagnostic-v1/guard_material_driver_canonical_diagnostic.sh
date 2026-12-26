#!/usr/bin/env bash
# New distinct actual D10 read-only native diagnostic, same original stock/runtime/cap.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25;here="$base/spruce-d10-material-reopen-diagnostic-v1";g="$base/no_network_native_exec.py";old="$base/colorado-blue-spruce/native-author-guarded-d10-interwhorl-optimized-v1";master="$old/Colorado-Blue-Spruce-Native-D10.blend";author="$old/author-proof.json";root="$base/colorado-blue-spruce/native-d10-material-canonical-diagnostic-v1";out="$root/proof.json"
test -n "${RARE_NATIVE_SLOT:-}"&&[ "$#" = 0 ]||exit 30
cd "$base"
printf '%s  %s\n' 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$g" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender 54b2b07305759016d93dfff5b26039fcfe72c6c8d71d1682feabfc279c7e5400 "$base/spruce-d10-interwhorl-optimized-v1/NATIVE_INPUTS.sha256" 8b97dff73a6b78b50e665d4fcdfadb4962fcb50185b4626c79b5d1b03e182a66 "$master" 6d8fb9cf6c72b47887fc2716335d375ec3c784c37371835b51dd6b6e92372b4e "$author" 49ec12344e2c49d40b1b82d0432b74e0865a3a1ec32a1555532bedcf4ed0b7c1 "$old/verify-source/native.log" fb997766209479bddab3c33424a757bd60d0cb52e886ffff4aab33247c9eb5ff "$old/baseline-raw/proof.json" 80612e9ccf540b8d3dfafb6cc6d20263e198533a8b398c24ecdcef4c938db9cb "$here/material_driver_canonical_diagnostic.py"|sha256sum --strict -c -
sha256sum --strict -c "$base/spruce-d10-interwhorl-optimized-v1/NATIVE_INPUTS.sha256"
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]||exit 86
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ]||exit 86
 test ! -e "$root"&&test ! -L "$root";mkdir -m700 "$root";mkdir -m700 "$root"/{home,tmp,config,cache}
 date -u '+D10 existing native exact material canonical diagnostic %FT%TZ' >"$root/native.log"
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$root/home" TMPDIR="$root/tmp" BLENDER_USER_CONFIG="$root/config" XDG_CACHE_HOME="$root/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" /usr/bin/blender --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$here/material_driver_canonical_diagnostic.py" -- "$out" >>"$root/native.log" 2>&1
 ! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$root/native.log"||exit 87
 test -s "$out";printf '%s  %s\n' 8b97dff73a6b78b50e665d4fcdfadb4962fcb50185b4626c79b5d1b03e182a66 "$master" 6d8fb9cf6c72b47887fc2716335d375ec3c784c37371835b51dd6b6e92372b4e "$author"|sha256sum --strict -c -
 python3 -B - "$out" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert q['complete']and q['actual_original_native_source_unchanged']and len(q['actual_all_5_material_rows'])==5
PY
 sha256sum "$out" >"$root/EXACT_OUTPUTS.sha256";cat "$root/EXACT_OUTPUTS.sha256"
) 9>/tmp/anuxeve-native.lock
