#!/bin/bash
# Reproduce an observation packet, using the official Blender 4.3.2 build with OIDN.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
here="$(cd "$(dirname "$0")/.." && pwd)"
root="${1:?path to Living Forks archive}"
out="${2:?fresh scratch directory}"
mode="${3:-all}"
cd "$here"; mkdir -p "$out"/{Proof/{Before,Studio,Portrait,Portrait-Before},work}
BL="${BLENDER:-blender}"
base="$root/Yoshino-Living-Forks"
studio=Yoshino-Opening-Canopy.blend
portrait=Yoshino-Opening-Canopy-Profile.blend
run() { "$BL" -b "$1" --disable-autoexec -t 4 --python-exit-code 7 -P Source/"$2" -- "${@:3}"; }
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 MALLOC_ARENA_MAX=1 OIDN_NUM_THREADS=4
if [[ $mode = all || $mode = still ]]; then
 run "$base.blend" views.py "$out"/Proof/Before pair
 run "$base-Profile.blend" views.py "$out"/Proof/Portrait-Before profile-pair
 run "$studio" views.py "$out"/Proof/Studio still
 run "$portrait" views.py "$out"/Proof/Portrait portrait
 python3 Source/portable_png.py "$out"/Proof
fi
if [[ $mode = all || $mode = motion ]]; then
 run "$studio" views.py "$out"/work/motion motion
 run "$studio" views.py "$out"/work/motion-stem motion-stem
 python3 Source/encode.py "$out"/Proof "$out"/work
fi
