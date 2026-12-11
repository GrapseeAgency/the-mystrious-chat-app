#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ ($# -eq 1 || $# -eq 2) && -d "$1" ]] || { echo "Usage: $0 EXISTING_PARENT [LOCAL_PUBLISHED_USDA_ZIP]" >&2;exit 2; }
parent=$(cd "$1" && pwd -P);field='';if [[ $# -eq 2 ]];then field=$(realpath "$2");fi
w=$(mktemp -d "$parent/anuxeve-maple-horizon.XXXXXXXX");mkdir "$w/cache" "$w/tmp"
go_bin=${TREE_BUD_GO:-go};node_bin=${TREE_BUD_NODE:-node}
export GOWORK=off GO111MODULE=off GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOTELEMETRY=off CGO_ENABLED=0 GOFLAGS='' TMPDIR="$w/tmp" GOCACHE="$w/cache"
export ANUXEVE_PRIVATE_RAMIFIED_OUT="$w/maple-bud-ramified-720-v1.json" ANUXEVE_PRIVATE_MAPLE_NODES="$w/maple-ramified-node-growth-v1.json" ANUXEVE_PRIVATE_MAPLE_ARCHIVE="$w/maple-node-continuation-1800-v1.json"
cd "$(dirname "$0")/.."
"$go_bin" test -count=1 -v -run '^TestPrivate(MapleRamifiedOutput|MapleMetamers|MapleReachHorizon|MapleArchivedContinuation)$' \
 profile_tree_model.go profile_tree_phenology.go profile_tree_wood_evidence.go profile_tree_wilt.go profile_tree_growth_study_test.go profile_tree_bud_study_test.go profile_tree_bud_trajectory_test.go profile_tree_bud_local_state_test.go profile_tree_crown_space_test.go profile_tree_maple_nodes_test.go profile_tree_longitudinal_reach_test.go profile_tree_maple_archive_test.go | tee "$w/source.log"
(cd "$w";sha256sum -c - <<'HASHES'
6e044b41a9483319b2dc3e45644405c0bc73a65882ad8f621fa797c90fc5f844  maple-bud-ramified-720-v1.json
3792f7bc713a8327a152ca89629def5e548d6d9b9a40ed5cefc46cf1aa940a97  maple-ramified-node-growth-v1.json
67494b4aaaa97ce3999d018217a94b9c0334f7aac74c22cf086117debc3d9116  maple-node-continuation-1800-v1.json
HASHES
)
"$node_bin" tools/audit_profile_tree_maple_horizon.mjs "$ANUXEVE_PRIVATE_RAMIFIED_OUT" "$ANUXEVE_PRIVATE_MAPLE_NODES" "$ANUXEVE_PRIVATE_MAPLE_ARCHIVE" > "$w/long-positions.json"
if [[ -n "$field" ]];then python3 tools/audit_profile_tree_horizon_field.py "$field" "$w/long-positions.json" > "$w/field-neighbourhood.json";fi
printf 'Verified offline evidence: %s\n' "$w"
