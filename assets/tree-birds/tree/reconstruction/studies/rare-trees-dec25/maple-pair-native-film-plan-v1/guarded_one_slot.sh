#!/usr/bin/env bash
# Private serial runner; source tooling only until root assigns one bounded slot.
set -euo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)"; base="$(cd "$here/.." && pwd)"
key="${1-}"; mode="${2-}"; lo="${3-0}"; hi="${4-0}"
[ -n "${RARE_NATIVE_SLOT:-}" ] || { echo 'Root must grant one exact species/mode/range slot first.' >&2; exit 29; }
case "$mode" in reopen|pilot|full) ;; *) exit 30;; esac
[ "$mode" != full ] || [ -n "${RARE_FULL_VISUAL_APPROVAL:-}" ] || { echo 'Full render is gated on independent pilot review and root authorization.' >&2; exit 29; }
case "$key" in
 spruce) slug=colorado-blue-spruce;name=Colorado-Blue-Spruce-Native-B.blend;cf=clean-derivative-b;rev=revision-b; expected=87c320bf73be026e9f8f0e2ef68d13020a186b5a78de0599a4345ba7d9e49415; reopen=31c8ae073ce10d45e514829ba02d2b78a24c1a5234c4cf70d98d94250899091b; wood=2598a22507c6caba65811210866b9c63cbbcb9af3ae215894a3bd5abc0ae341c ;;
 eucalyptus) slug=rainbow-eucalyptus;name=Rainbow-Eucalyptus-Native-C.blend;cf=clean-derivative-c;rev=revision-c; expected=cb2d78413805c6b73294894d7101178db5d3e6d20c4b4ee683fdaecdbcc81854; reopen=8598de39dc73403bfb45ed1c3d8f636445b4e3931e4a39fbb060587b3ebc39a0; wood=20e5f8dd31cea229713ea3fe053c0c670e5c8bcd31fcba625f08189b597c63b1 ;;
 *) exit 30;;
esac
src="$base/$slug/$cf/$name"; rsrc="$base/$slug/$rev/Source/reopen_native.py"; genome="$base/$slug/$rev/checks/wood-genome-final.json"; guard="$base/no_network_native_exec.py"
for p in "$here/film-plan.json" "$here/render_slice.py" "$src" "$rsrc" "$genome" "$guard" /usr/bin/blender; do [ -f "$p" ] && [ ! -L "$p" ]; done
printf '%s  %s\n' ec40821bff8f3d210d34e9e1764be72d3989232a984b3002dc436dddcb6cbd80 "$here/film-plan.json" 0947d0963ac34d2c7c79e3afffc2a731602123d2eafceb6fa215b74ada29fcf3 "$here/render_slice.py" "$expected" "$src" "$reopen" "$rsrc" "$wood" "$genome" 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" | sha256sum -c -
[ "$(df -B1 --output=avail "$base"|tail -1)" -gt 2000000000 ]
[[ "$lo" =~ ^[0-9]{1,3}$ && "$hi" =~ ^[0-9]{1,3}$ ]] || exit 30
root="$base/$slug/native-film-parts-v1"
if [ ! -e "$root" ]; then mkdir -m700 "$root"; fi
[ -d "$root" ] && [ ! -L "$root" ]
if [ "$mode" = reopen ]; then
 [ "$lo" = 0 ]&&[ "$hi" = 0 ]
 w="$root/reopen-clean"; args=(--python "$rsrc" -- "$key" "$genome" "$w/reopen-clean.json"); wall=75s
else
 python3 - "$here/film-plan.json" "$mode" "$lo" "$hi" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));m=sys.argv[2];lo,hi=map(int,sys.argv[3:]);assert 0<=lo<hi<=len(q['plans'][m]['frames']) and hi-lo<=3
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
