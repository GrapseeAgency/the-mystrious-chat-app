#!/usr/bin/env bash
# Verifier-only independent reopen of existing untouched D author master; no author operation and no render available.
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25; species="$base/colorado-blue-spruce"; V="$species/linked-reopen-verifier-v2"; D="$species/revision-d"; G="$base/no_network_native_exec.py"
M="$species/native-author-guarded-d/Colorado-Blue-Spruce-Native-D.blend"
[ -n "${RARE_NATIVE_SLOT:-}" ]&&[ "${1-}" = spruce ] || exit 29
for p in "$M" "$V/checks/stored-identity-inspection.json" "$D/checks/wood-genome-final.json" "$V/Source/reopen_native.py" "$V/Source/crown_modules.py" "$G" /usr/bin/blender; do [ -f "$p" ]&&[ ! -L "$p" ];done
printf '%s  %s\n' feff54289f784a6aad9a31d7935b8d87fbb4dcf5f5db7a784a5360408a2f38e5 "$M" b6def5335952d79b6b70731983b54d8608a672c52039d9d218f0eaeecdfb9b17 "$D/checks/source-checkpoint.json" 1f478cc4baf9336574edf81c4ddf8d3cd2b63359be22fd4779ff4ebd4dd883ec "$V/source-checkpoint.json" 2598a22507c6caba65811210866b9c63cbbcb9af3ae215894a3bd5abc0ae341c "$D/checks/wood-genome-final.json" 4d2a091fc7cba18055987e0b9bd5e166484c592b5898f76d96e284de1b23e827 "$V/Source/reopen_native.py" 36d5b275e19472d3f967622fbc037621898295ac797c266174e6e0549e736cbb "$V/Source/crown_modules.py" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$G" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
python3 -B - "$V" <<'PY'
import hashlib,json,sys
from pathlib import Path
r=Path(sys.argv[1]);M=json.loads((r/'source-checkpoint.json').read_text());assert len(M['paths'])==4
for q in M['paths']:
 p=r/q['path'];assert p.is_file()and not p.is_symlink();z=p.read_bytes();assert len(z)==q['bytes']and hashlib.sha256(z).hexdigest()==q['sha256']
PY
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]
W="$species/native-linked-reopen-verifier-v2";[ ! -e "$W" ];mkdir -m700 "$W";mkdir -m700 "$W"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+existing exact native readback-only slot %FT%TZ'
 /usr/bin/timeout --kill-after=9s 75s /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$W/home" TMPDIR="$W/tmp" BLENDER_USER_CONFIG="$W/config" XDG_CACHE_HOME="$W/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$G" /usr/bin/blender --disable-autoexec --factory-startup --background "$M" --threads 2 --python-exit-code 17 -P "$V/Source/reopen_native.py" -- spruce "$D/checks/wood-genome-final.json" "$W/native-reopen.json"
) 9>/tmp/anuxeve-native.lock >"$W/reopen.log" 2>&1
! grep -q -Ei 'Error in PyDriver|BPY_driver_exec: restricted|Traceback|Error:|Out of memory' "$W/reopen.log" || exit 87
printf '%s  %s\n' feff54289f784a6aad9a31d7935b8d87fbb4dcf5f5db7a784a5360408a2f38e5 "$M" | sha256sum -c -
python3 -B - "$W/native-reopen.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1]));assert r['verified'] and r['sha256']=='feff54289f784a6aad9a31d7935b8d87fbb4dcf5f5db7a784a5360408a2f38e5' and r['shared_distal_mesh_datablocks']==2 and r['linked_distal_shoot_objects']==5488
PY
sha256sum "$W/native-reopen.json" "$M" "$V/source-checkpoint.json" >"$W/EXACT_OUTPUTS.sha256";cat "$W/EXACT_OUTPUTS.sha256"
