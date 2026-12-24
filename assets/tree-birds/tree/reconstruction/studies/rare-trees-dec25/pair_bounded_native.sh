#!/bin/bash
# Exact syntax: bash pair_bounded_native.sh <species slug> <author-reopen|reopen-existing>
set -euo pipefail
umask 077
base=/workspace/shared/rare-trees-dec25
cd "$base"
case "${1-}" in persian-silk-tree|cerrado-jacaranda-study) sp="$1";; *) exit 2;; esac
case "${2-}" in author-reopen|reopen-existing) method="$2";; *) exit 2;; esac
spec="$base/$sp/specimen.json"
author="$base/author_native_tree.py"
review="$base/review_native_tree.py"
guard="$base/no_network_native_exec.py"
test -f "$spec" && test ! -L "$spec" && test -f "$author" && test ! -L "$author" && test -f "$review" && test ! -L "$review" && test -f "$guard" && test ! -L "$guard"
printf '7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837  %s\n' "$author" | sha256sum -c -
printf 'c1501ad45e09eb426bf9262efc7ec672da7360595538cccbb48467f7e353b55b  %s\n' "$review" | sha256sum -c -
case "$sp" in
 persian-silk-tree) expected=33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67;;
 cerrado-jacaranda-study) expected=03dfda00ed5fc1269b7255455e7bd1b78a3453370a2580f85f0e4a139c2620b3;;
esac
printf '%s  %s\n' "$expected" "$spec" | sha256sum -c -
d="$base/$sp/$method-guarded-v1"
test ! -e "$d"
test "$(df -B1 --output=avail "$base" | tail -1)" -ge 805306368
mkdir -m 700 "$d"
mkdir -m 700 "$d/home" "$d/tmp" "$d/config" "$d/cache"
runner() {
  TIMEFORMAT='Wall=%R s, user=%U s, system=%S s'
  time /usr/bin/timeout --kill-after=9s 155s /usr/bin/nice -n 8 /usr/bin/env -i     PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$d/home" TMPDIR="$d/tmp"     BLENDER_USER_CONFIG="$d/config" XDG_CACHE_HOME="$d/cache" OMP_NUM_THREADS=4     OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 SDL_AUDIODRIVER=dummy     /usr/bin/python3 "$guard" /usr/bin/blender --disable-autoexec --factory-startup "$@"
}
if [[ "$method" == author-reopen ]]; then
 blend="$d/$sp-native-guarded-v1.blend"
 (
  flock -w 600 9
  date -u '+stock native author slot %FT%TZ'
  runner --background --threads 4 --python-exit-code 17 --python "$author" -- "$spec" "$blend"
 ) 9>/tmp/anuxeve-native.lock >"$d/author.log" 2>&1
else
 blend="$base/$sp/$sp-native-v1.blend"
 test -f "$blend" && test ! -L "$blend"
fi
test -s "$blend"
(
 flock -w 600 9
 date -u '+stock native reopen slot %FT%TZ'
 runner --background "$blend" --threads 4 --python-exit-code 17 --python "$review" -- audit "$d/native-reopen.json"
) 9>/tmp/anuxeve-native.lock >"$d/reopen.log" 2>&1
test -s "$d/native-reopen.json"
sha256sum "$blend" "${blend%.blend}.author.json" "$d/native-reopen.json" > "$d/EXACT_OUTPUTS.sha256"
cat "$d/EXACT_OUTPUTS.sha256"
