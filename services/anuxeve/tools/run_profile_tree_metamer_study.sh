#!/usr/bin/env bash
# Regenerates the anonymous ramified source and its distinct single-use-node treatment.
# Does not call, build, or write any Anuxeve service, database, or native application.
set -euo pipefail
umask 077
[[ $# -eq 1 && -d "$1" ]] || { echo "Usage: $0 EXISTING_PARENT" >&2; exit 2; }
parent=$(cd "$1" && pwd -P)
work=$(mktemp -d "$parent/anuxeve-paired-nodes.XXXXXXXX")
mkdir "$work/cache" "$work/tmp"
export GOWORK=off GO111MODULE=off GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOTELEMETRY=off CGO_ENABLED=0 GOFLAGS='' TMPDIR="$work/tmp" GOCACHE="$work/cache"
export ANUXEVE_PRIVATE_RAMIFIED_OUT="$work/maple-bud-ramified-720-v1.json"
export ANUXEVE_PRIVATE_MAPLE_NODES="$work/maple-ramified-node-growth-v1.json"
go_bin=${TREE_BUD_GO:-go};node_bin=${TREE_BUD_NODE:-node}
cd "$(dirname "$0")/.."
"$go_bin" test -count=1 -v -run '^TestPrivate(MapleRamifiedOutput|MapleMetamers|MapleMetamerHoldouts)$' \
  profile_tree_model.go profile_tree_phenology.go profile_tree_wood_evidence.go profile_tree_wilt.go \
  profile_tree_growth_study_test.go profile_tree_bud_study_test.go profile_tree_bud_trajectory_test.go \
  profile_tree_bud_local_state_test.go profile_tree_crown_space_test.go profile_tree_maple_nodes_test.go | tee "$work/replay.log"
(cd "$work" && sha256sum --check - <<'HASHES'
6e044b41a9483319b2dc3e45644405c0bc73a65882ad8f621fa797c90fc5f844  maple-bud-ramified-720-v1.json
3792f7bc713a8327a152ca89629def5e548d6d9b9a40ed5cefc46cf1aa940a97  maple-ramified-node-growth-v1.json
HASHES
)
"$node_bin" tools/audit_profile_tree_maple_nodes.mjs "$ANUXEVE_PRIVATE_RAMIFIED_OUT" "$ANUXEVE_PRIVATE_MAPLE_NODES" > "$work/paired-node-audit.json"
echo "Verified offline evidence: $work"
