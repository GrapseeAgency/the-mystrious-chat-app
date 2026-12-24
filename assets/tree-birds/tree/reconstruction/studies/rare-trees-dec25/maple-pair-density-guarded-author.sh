#!/usr/bin/env bash
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
test -n "${RARE_NATIVE_SLOT:-}" || { echo 'Root must assign a shared author-only slot first.' >&2;exit 29; }
case "${1-}" in
 spruce) slug=colorado-blue-spruce;name=Colorado-Blue-Spruce;rev=c;count=8;expected=9243667ef4de539d5a9eabaa8311fd16cd0e1bbae96868345e61bf93ef5bd436 ;;
 eucalyptus) slug=rainbow-eucalyptus;name=Rainbow-Eucalyptus;rev=d;count=10;expected=7ab71563297730685eea71cb7ab799a18dc016ddb1393dc3fbcc1cd5de16d0f4 ;;
 *) exit 30;;
esac
src="$base/$slug/revision-$rev"; guard="$base/no_network_native_exec.py"
test -f "$guard" && test ! -L "$guard"; test -f /usr/bin/blender && test ! -L /usr/bin/blender
printf '%s  %s\n' 38a32aebad48767218a133aafd859b96cdc347146a5b20219614880c48000e02 "$guard" | sha256sum -c -
test "$(df -B1 --output=avail "$base" | tail -1)" -gt 2000000000
python3 - "$src" "$expected" "$count" <<'PY'
from pathlib import Path
import hashlib,sys,json
r=Path(sys.argv[1]);m=r/'checks/source-checkpoint.json';assert not m.is_symlink()
assert hashlib.sha256(m.read_bytes()).hexdigest()==sys.argv[2]
f=json.loads(m.read_text())
assert len(f['paths'])==int(sys.argv[3])
for q in f['paths']:
 p=r/q['path'];assert p.is_file() and not p.is_symlink()
 z=p.read_bytes();assert len(z)==q['bytes'] and hashlib.sha256(z).hexdigest()==q['sha256']
PY
work="$base/$slug/native-author-guarded-$rev"
test ! -e "$work"
mkdir -m700 "$work"; mkdir -m700 "$work"/{home,tmp,config,cache}
bl="$work/$name-Native-${rev^^}.blend"
runner() {
 [ "$(awk '/MemAvailable:/{print $2}' /proc/meminfo)" -ge 4900000 ] || return 86
 lim=$1; shift
 /usr/bin/timeout --kill-after=9s "$lim" /usr/bin/nice -n8 /usr/bin/env -i      PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$work/home" TMPDIR="$work/tmp"      BLENDER_USER_CONFIG="$work/config" XDG_CACHE_HOME="$work/cache"      OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy      /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
(
 flock -w 260 9
 date -u '+native author-only slot %FT%TZ'
 runner 120s --background --threads 2 --python-exit-code 17 -P "$src/Source/build_tree.py" -- "$1" "$bl"
) 9>/tmp/anuxeve-native.lock >"$work/author.log" 2>&1
test -s "$bl"
! grep -q -E "Error in PyDriver|BPY_driver_exec: restricted" "$work/author.log" || { echo "Restricted native driver rejection; stop" >&2; exit 87; }
(
 flock -w 260 9
 date -u '+independent reopen-only slot %FT%TZ'
 runner 75s --background "$bl" --threads 2 --python-exit-code 17 -P "$src/Source/reopen_native.py" -- "$1" "$src/checks/wood-genome-final.json" "$work/native-reopen.json"
) 9>/tmp/anuxeve-native.lock >"$work/reopen.log" 2>&1
test -s "$work/native-reopen.json"
! grep -q -E "Error in PyDriver|BPY_driver_exec: restricted" "$work/reopen.log" || { echo "Restricted native driver rejection; stop" >&2; exit 87; }
sha256sum "$bl" "$work/native-reopen.json" "$src/checks/source-checkpoint.json" >"$work/EXACT_OUTPUTS.sha256"
cat "$work/EXACT_OUTPUTS.sha256"
