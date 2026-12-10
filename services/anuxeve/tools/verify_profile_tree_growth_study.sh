#!/usr/bin/env bash
# A fixed in-memory geometry study. No address, account, database, real data, or third-party module.
set -euo pipefail
umask 077
[[ $# -eq 1 && -d "$1" ]] || { echo "Usage: verify_profile_tree_growth_study.sh EXISTING_OUTPUT_DIRECTORY" >&2; exit 2; }
out=$(cd -- "$1" && pwd -P)
tool=$(cd -- "$(dirname -- "$0")" && pwd -P)
svc=$(cd "$tool/.." && pwd -P)
name=juvenile-cycle-156-v1.json
[[ ! -e "$out/$name" && ! -L "$out/$name" ]] || { echo "Refusing to replace an existing fixture." >&2; exit 2; }
scratch=$(mktemp -d "$out/.tree-motion.XXXXXXXX")
trap 'if [[ -d "$scratch" && ! -L "$scratch" && "$scratch" == "$out"/.tree-motion.* ]]; then rm -rf -- "$scratch"; fi' EXIT
mkdir "$scratch/work" "$scratch/tmp"
go_tool=${TREE_MOTION_GO:-go}
node_tool=${TREE_MOTION_NODE:-node}
cd "$svc"
export GOTOOLCHAIN=local GO111MODULE=off GOPROXY=off GOSUMDB=off GOTELEMETRY=off CGO_ENABLED=0 GOWORK=off GOFLAGS=''
export GOCACHE=${TREE_MOTION_GO_CACHE:-$scratch/work} TMPDIR="$scratch/tmp" ANUXEVE_SYNTHETIC_MOTION_OUT="$scratch/$name"
"$go_tool" test -count=1 -v -run '^TestProfileTreeGrowthMotionStudy$' profile_tree_model.go profile_tree_wood_evidence.go profile_tree_phenology.go profile_tree_wilt.go profile_tree_growth_study_test.go
"$node_tool" "$tool/verify_profile_tree_motion.mjs" "$scratch/$name"
ln -- "$scratch/$name" "$out/$name" # same filesystem, no overwrite/follow if another writer won
