#!/usr/bin/env bash
# Run the two scorers against a pinned, approved, non-live candidate manifest.
# Usage: run_updates_cue_review_replay.sh MANIFEST SHA256 PRIVATE_OUTPUT
set -euo pipefail
umask 077
if [[ $# != 3 || ! $2 =~ ^[a-f0-9]{64}$ || ! -f "$1" || -e "$3" || -L "$3" ]]; then
  echo "Use a local approved manifest, its pinned SHA-256 and a new private output path." >&2
  exit 2
fi
manifest="$(cd -- "$(dirname -- "$1")" && pwd -P)/$(basename -- "$1")"
output="$(cd -- "$(dirname -- "$3")" && pwd -P)/$(basename -- "$3")"
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
staging=$(mktemp -d)
trap 'rm -rf -- "$staging"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
ANUXEVE_CUE_REPLAY_MANIFEST="$manifest" ANUXEVE_CUE_REPLAY_SHA256="$2" ANUXEVE_CUE_REPLAY_OUTPUT="$staging/input" \
  "${ANUXEVE_GO_BIN:-go}" test -mod=readonly -count=1 -timeout=30s -run '^TestUpdatesCueReviewReplay$' .
python3 tools/build_updates_blind_review.py make "$staging/input/material.jsonl" "$staging/input/captures.jsonl" "$output"
