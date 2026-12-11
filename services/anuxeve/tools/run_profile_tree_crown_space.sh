#!/usr/bin/env bash
# Offline source only. Replicates the improved leafy distribution, prospective bud state,
# untouched wide reference and comparative holdouts without invoking any deployed service.
set -euo pipefail
umask 077
[[ $# -eq 1 && -d "$1" ]] || { echo "Usage: $0 EXISTING_PARENT" >&2; exit 2; }
parent=$(cd "$1" && pwd -P)
w=$(mktemp -d "$parent/anuxeve-crown-space.XXXXXXXX")
mkdir "$w/cache" "$w/tmp"
export GOWORK=off GO111MODULE=off GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOTELEMETRY=off CGO_ENABLED=0 GOFLAGS='' TMPDIR="$w/tmp" GOCACHE="$w/cache"
export ANUXEVE_PRIVATE_BUD_STUDY_OUT="$w/maple-bud-cycle-720-v2.json"
export ANUXEVE_PRIVATE_BUD_WIDE_OUT="$w/maple-bud-wide-720-v2.json"
export ANUXEVE_PRIVATE_RAMIFIED_OUT="$w/maple-bud-ramified-720-v1.json"
export ANUXEVE_PRIVATE_CROWN_HOLDOUT="$w/maple-crown-space-holdout-v1.json"
export ANUXEVE_TREE_LOCAL_BUD_STUDY="$w/maple-wide-local-buds-v1.json"
export ANUXEVE_TREE_RAMIFIED_LOCAL_BUD_STUDY="$w/maple-ramified-local-buds-v1.json"
cd "$(dirname "$0")/.."
go_bin=${TREE_BUD_GO:-go};node_bin=${TREE_BUD_NODE:-node}
"$go_bin" test -count=1 -v -run '^TestPrivate(SameBudStudy|WiderBudStudy|LocalBudActivation|MapleRamifiedOutput|MapleDistributedHoldout|RamifiedBudActivation)$' \
 profile_tree_model.go profile_tree_phenology.go profile_tree_wood_evidence.go profile_tree_wilt.go profile_tree_growth_study_test.go \
 profile_tree_bud_study_test.go profile_tree_bud_trajectory_test.go profile_tree_crown_space_test.go profile_tree_bud_local_state_test.go | tee "$w/replay.log"
(cd "$w" && sha256sum --check - <<'HASHES'
27e16f8b515962133b4390ac10ffe39e2ab6bae16439f8ee3d77006fbdcc939c  maple-bud-cycle-720-v2.json
f2873f35ced89fdff63afda45bccb7067db7f5c769d44cf69b6c10b5ceddd759  maple-bud-wide-720-v2.json
6e044b41a9483319b2dc3e45644405c0bc73a65882ad8f621fa797c90fc5f844  maple-bud-ramified-720-v1.json
9089d316d7f73d95403fc4b66e79671276b9f82d50f649054c278acc42a1e855  maple-wide-local-buds-v1.json
e2f670b92b2a2b06331591e4d0ba0cca611153a4500c6f5648cb0cf0d5755c41  maple-ramified-local-buds-v1.json
HASHES
)
"$node_bin" tools/audit_profile_tree_buds.mjs "$ANUXEVE_PRIVATE_BUD_STUDY_OUT" "$ANUXEVE_PRIVATE_BUD_WIDE_OUT" "$ANUXEVE_PRIVATE_RAMIFIED_OUT" > "$w/fractional-and-radius.json"
"$node_bin" tools/audit_profile_tree_bud_activation.mjs "$ANUXEVE_PRIVATE_BUD_WIDE_OUT" "$ANUXEVE_TREE_LOCAL_BUD_STUDY" > "$w/wide-activation.json"
"$node_bin" tools/audit_profile_tree_bud_activation.mjs "$ANUXEVE_PRIVATE_RAMIFIED_OUT" "$ANUXEVE_TREE_RAMIFIED_LOCAL_BUD_STUDY" > "$w/ramified-activation.json"
echo "Verified offline evidence: $w"
