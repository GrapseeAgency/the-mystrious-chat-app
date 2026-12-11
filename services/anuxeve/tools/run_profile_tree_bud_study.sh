#!/usr/bin/env bash
# An isolated in-memory demo of biological ordering, not a profile or database entry point.
set -euo pipefail
umask 077
[[ $# -eq 1 && -d "$1" ]] || { echo "Usage: $0 EXISTING_OUTPUT_PARENT" >&2; exit 2; }
parent=$(cd "$1" && pwd -P)
work=$(mktemp -d "$parent/anuxeve-synthetic-buds.XXXXXXXX")
mkdir "$work/tmp" "$work/gocache"
src=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$src"
export GOTOOLCHAIN=local GO111MODULE=off GOPROXY=off GOSUMDB=off GOTELEMETRY=off CGO_ENABLED=0 GOWORK=off GOFLAGS='' TMPDIR="$work/tmp" GOCACHE="$work/gocache"
export ANUXEVE_PRIVATE_BUD_STUDY_OUT="$work/maple-bud-cycle-720-v2.json"
export ANUXEVE_PRIVATE_BUD_WIDE_OUT="$work/maple-bud-wide-720-v2.json"
export ANUXEVE_PRIVATE_BUD_AUDIT_OUT="$work/maple-bud-holdout-v1.json"
export ANUXEVE_SYNTHETIC_MOTION_OUT="$work/juvenile-cycle-156-v1.json"
go_bin=${TREE_BUD_GO:-go};node_bin=${TREE_BUD_NODE:-node}
"$go_bin" test -count=1 -v -run '^Test(PrivateSameBudStudy|PrivateWiderBudStudy|PrivateBudAllocationHoldout|PrivateBudNoFutureBirth|ProfileTreeGrowthMotionStudy)$' \
 profile_tree_model.go profile_tree_phenology.go profile_tree_wood_evidence.go profile_tree_wilt.go profile_tree_growth_study_test.go \
 profile_tree_bud_study_test.go profile_tree_bud_trajectory_test.go profile_tree_bud_audit_test.go | tee "$work/candidate.log"
(
 cd "$work"
 sha256sum --check - <<'HASHES'
a99a3d06ee53ee39f75d61fc494ff7693323d7b2d505837edc1ac777531c78f2  juvenile-cycle-156-v1.json
27e16f8b515962133b4390ac10ffe39e2ab6bae16439f8ee3d77006fbdcc939c  maple-bud-cycle-720-v2.json
f2873f35ced89fdff63afda45bccb7067db7f5c769d44cf69b6c10b5ceddd759  maple-bud-wide-720-v2.json
3b3e3ffa391d7037914dba1b758c2306c9e54f3450c5bccc503e2be7a523c2bc  maple-bud-holdout-v1.json
HASHES
)
"$node_bin" tools/audit_profile_tree_buds.mjs "$ANUXEVE_PRIVATE_BUD_STUDY_OUT" "$ANUXEVE_PRIVATE_BUD_WIDE_OUT" > "$work/source-geometry-audit.json"
echo "Synthetic geometry and audit only: $work"
