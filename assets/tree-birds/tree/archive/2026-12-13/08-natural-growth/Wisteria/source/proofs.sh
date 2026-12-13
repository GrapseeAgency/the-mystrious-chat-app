#!/usr/bin/env bash
set -eu
# Standalone proof commands. Allow interrupted runs to resume without overwriting.
cd "$(dirname "$0")/.."
export TARGET="${TARGET:-$PWD/Wisteria-Kasane.blend}"
threads="${THREADS:-2}"
proof() {
  local min=$1 compact=$2
  shift 2
  local nm spec todo=() tries=0
  for spec in "$@"; do
    nm="${spec##*:}"
    if [[ ! -s "$nm.png" ]]; then todo+=("$spec"); fi
  done
  if [[ ${#todo[@]} -eq 0 ]]; then return 0; fi
  if [[ -n "${WAIT_FOR_MEMORY:-}" ]]; then
   while [ "$(awk '$1=="MemAvailable:"{print $2}' /proc/meminfo)" -lt "$min" ]; do sleep 3; done
  fi
  COMPACT="$compact" blender -t "$threads" -b --disable-autoexec "$TARGET" --python-exit-code 1 -P source/still.py -- "${todo[@]}"
}
proof 3500000 0 25:1:12:100:Kasane-Cutting 25:96:10:80:Kasane-Young 25:155:8:75:Kasane-FirstWinter 25:215:8:75:Kasane-Regrowth 20:409:8:75:Kasane-Training
proof 3500000 0 26:1:8:75:Kasane-Wood-001 26:93:8:75:Kasane-Wood-093 26:219:8:75:Kasane-Wood-219 26:401:8:75:Kasane-Wood-401 26:527:8:75:Kasane-Wood-527
proof 4200000 1 20:726:10:100:Kasane-Bloom 22:726:10:100:Kasane-Small
proof 4200000 0 20:903:9:75:Kasane-Autumn
if [[ -n "${GROUND:-}" ]]; then
 proof 4900000 1 21:726:8:100:Kasane-Profile
fi
