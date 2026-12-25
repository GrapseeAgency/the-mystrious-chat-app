#!/usr/bin/env bash
# One root-assigned actual D8 native f43 root-surface forensic scope only.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || exit 29
[ "$#" = 0 ] || exit 30
here="$(cd "$(dirname "$0")" && pwd)";P="$here/spruce_d8_actual_root_rays.py"
master="$base/colorado-blue-spruce/native-author-guarded-d8/Colorado-Blue-Spruce-Native-D8.blend"
prior="$base/colorado-blue-spruce/native-reopen-guarded-d8-import-fixed"
opt="$base/colorado-blue-spruce/native-structural-scout-d8-ancestry-fixed/young-anatomy-matched-d8-f43"
g="$base/no_network_official_blender_432_exec.py";rt=/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64
for f in "$P" "$master" "$prior/native-reopen-base.json" "$prior/juvenile-native-proof.json" "$prior/continuity-receipt.json" "$opt/native-exposures.jsonl" "$opt/young-anatomy-matched-d8-f43-f0043.png" "$opt/safe-archive/archive-receipt.json" "$g" "$rt/blender";do test -f "$f"&&test ! -L "$f";done
printf '%s %s\n' \
 d43da5b648b5095f5740557c0460ed7b261e33973ab2cd46d89755db7e9aecdf "$P" \
 75f98ee20ca77059cf927524cdb1fe6c7e065d4104df4fcb3895260a5b9443af "$master" \
 90e25df770fbc4c04dc12cdd4cfe4ec02faa858c1f2e656705ffbc891d5e14f3 "$prior/native-reopen-base.json" \
 2b096d6ada50b6a0dbebdf31a86bcd3001de4be9ae543daf29e0b2f3de228c35 "$prior/juvenile-native-proof.json" \
 21c7c64120931203a4575d4b6a7b93b1a23a6649e97ea90287cc42d3e73407d8 "$prior/continuity-receipt.json" \
 29f6457f3fc6b017af58c9d0db550722ee5b44a68db4999491df0aab4d0d4242 "$opt/native-exposures.jsonl" \
 3914d97380e84e87f7b43ad2ecd263c7de01a5ef854747b8a39d59c96d31bc76 "$opt/young-anatomy-matched-d8-f43-f0043.png" \
 7fb387ac7a6e240ba9f5527474bbe3b0453ea279396726d74b1e7f06df9cb7e1 "$opt/safe-archive/archive-receipt.json" \
 63a47b3e4177b3790ebed15aed50dd4e16261a8cab73e306babc71fe57c5affd "$g" \
 23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4 "$rt/blender" | sha256sum -c -
python3 -B - "$P" "$opt/young-anatomy-matched-d8-f43-f0043.png" <<'PY'
import ast,hashlib,sys
from pathlib import Path
from PIL import Image
t=ast.parse(Path(sys.argv[1]).read_text());p=next(ast.literal_eval(x.value)for x in t.body if isinstance(x,ast.Assign)and any(isinstance(y,ast.Name)and y.id=='PIX'for y in x.targets))
m=Image.open(sys.argv[2]).convert('RGB');assert m.size==(432,832)and hashlib.sha256(m.tobytes()).hexdigest()=='17671d77b31b5fb0ea664235cb39bce33253629296f7678a068f31ff2199fce0' and all(m.getpixel((x,y))==rgb for x,y,rgb in p) and len(p)==19
PY
test "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000
w="$base/colorado-blue-spruce/native-d8-f43-root-ray-diagnostic";test ! -e "$w"&&test ! -L "$w"
mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 printf '%s %s\n' d43da5b648b5095f5740557c0460ed7b261e33973ab2cd46d89755db7e9aecdf "$P" 75f98ee20ca77059cf927524cdb1fe6c7e065d4104df4fcb3895260a5b9443af "$master"|sha256sum -c -
 date -u '+Spruce D8 actual evaluated source f43 root face/ray diagnosis %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$g" "$rt/blender" --disable-autoexec --factory-startup --background "$master" --threads 2 --python-exit-code 17 -P "$P" -- "$base" "$w/ray-proof.json"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -qEi 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Out of memory' "$w/native.log"||exit 87
test -s "$w/ray-proof.json"
printf '%s %s\n' 75f98ee20ca77059cf927524cdb1fe6c7e065d4104df4fcb3895260a5b9443af "$master"|sha256sum -c -
sha256sum "$w/ray-proof.json"
