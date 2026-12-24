#!/usr/bin/env bash
# Private serial runner; source tooling only until root assigns one bounded slot.
set -euo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)"; base="$(cd "$here/.." && pwd)"
key="${1-}"; mode="${2-}"; lo="${3-0}"; hi="${4-0}"
[ -n "${RARE_NATIVE_SLOT:-}" ] || { echo 'Root must grant one exact species/mode/range slot first.' >&2; exit 29; }
case "$mode" in reopen|pilot) ;; *) exit 30;; esac
[ "$key" = spruce ] || exit 30
slug=colorado-blue-spruce;name=Colorado-Blue-Spruce-Native-D2.blend;cf=clean-derivative-d2;rev=revision-d2;expected=0c02dab1268b74f6357539c4386ab360b25f5194085118c8324c29fb0d87a683;reopen=40611be7f93873ddf349c763adc8d867cc76cfc4854521428bf8645fff7ce2dc;wood=2598a22507c6caba65811210866b9c63cbbcb9af3ae215894a3bd5abc0ae341c
src="$base/$slug/$cf/$name"; rsrc="$base/$slug/$rev/Source/reopen_native.py"; genome="$base/$slug/$rev/checks/wood-genome-final.json"; guard="$base/no_network_native_exec.py"; crown="$base/$slug/$rev/Source/crown_modules.py"
for p in "$here/film-plan.json" "$here/render_slice.py" "$src" "$rsrc" "$genome" "$crown" "$guard" /usr/bin/blender; do [ -f "$p" ] && [ ! -L "$p" ]; done
printf '%s  %s\n' e88aede70a7589e73facbcbf5f4a03cbf78777729c2b744c819f20a26237fc45 "$here/film-plan.json" 0947d0963ac34d2c7c79e3afffc2a731602123d2eafceb6fa215b74ada29fcf3 "$here/render_slice.py" "$expected" "$src" "$reopen" "$rsrc" "$wood" "$genome" 36d5b275e19472d3f967622fbc037621898295ac797c266174e6e0549e736cbb "$crown" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4 /usr/bin/blender | sha256sum -c -
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]
[[ "$lo" =~ ^[0-9]{1,3}$ && "$hi" =~ ^[0-9]{1,3}$ ]] || exit 30
root="$base/$slug/native-corrected-d2-pilot-v1"
if [ ! -e "$root" ]; then mkdir -m700 "$root"; fi
[ -d "$root" ] && [ ! -L "$root" ]
if [ "$mode" = reopen ]; then
 [ "$lo" = 0 ]&&[ "$hi" = 0 ]
 w="$root/reopen-clean"; args=(--python "$rsrc" -- "$key" "$genome" "$w/reopen-clean.json"); wall=75s
else
 python3 - "$here/film-plan.json" "$mode" "$lo" "$hi" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));m=sys.argv[2];lo,hi=map(int,sys.argv[3:]);assert m=='pilot' and (lo,hi)==(6,7) and q['plans'][m]['frames'][lo]['source_frame']==423
PY
 # Reopen the sanitized exact master independently before any optical work.
 [ -f "$root/reopen-clean/reopen-clean.json" ] && [ -f "$root/reopen-clean/part.complete" ]
 printf -v w '%s/%s-%04d-%04d' "$root" "$mode" "$((10#$lo))" "$((10#$hi))"
 args=(--python "$here/render_slice.py" -- "$here/film-plan.json" "$key" "$mode" "$lo" "$hi" "$w");wall=120s
fi
[ ! -e "$w" ];mkdir -m700 "$w";mkdir -m700 "$w"/{home,tmp,config,cache}
(
 flock -w 260 9
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || exit 86
 date -u '+native readonly slot %FT%TZ'
 /usr/bin/timeout --kill-after=9s "$wall" /usr/bin/nice -n8 /usr/bin/env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$w/home" TMPDIR="$w/tmp" BLENDER_USER_CONFIG="$w/config" XDG_CACHE_HOME="$w/cache" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup --background "$src" --threads 2 --python-exit-code 17 "${args[@]}"
) 9>/tmp/anuxeve-native.lock >"$w/native.log" 2>&1
! grep -q -Ei "Error in PyDriver|BPY_driver_exec: restricted|Failed to |Traceback" "$w/native.log" || { echo 'Native error; leave scope intact, no success marker or retry.' >&2;exit 87; }
printf '%s  %s\n' "$expected" "$src" | sha256sum -c -
if [ "$mode" = reopen ]; then
 python3 - "$w/reopen-clean.json" "$expected" <<'PY'
import json,sys
x=json.load(open(sys.argv[1]));assert x['verified'] and x['sha256']==sys.argv[2]
PY
 sha256sum "$w/reopen-clean.json"|awk '{print $1}' >"$w/part.complete"
else
 python3 - "$w/native-exposures.jsonl" "$lo" "$hi" <<'PY'
import json,sys
rr=[json.loads(l)for l in open(sys.argv[1])];assert rr[-1]['kind']=='footer' and rr[-1]['complete'] and rr[-1]['source_unchanged'];assert rr[-1]['frame_count']==int(sys.argv[3])-int(sys.argv[2])
PY
 sha256sum "$w/native-exposures.jsonl"|awk '{print $1}' >"$w/part.complete"
fi
printf 'Verified native %s %s scope %s..%s\n' "$key" "$mode" "$lo" "$hi"
