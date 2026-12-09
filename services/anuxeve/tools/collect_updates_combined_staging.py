#!/usr/bin/env python3
"""Reduce pinned, aggregate-only observations into combined ranking staging evidence."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
import sys

from build_updates_blind_review import COHORTS, encode
from updates_blind_review_prereg import decoded
from updates_combined_acceptance import (
    BASELINE, CANDIDATE, ENVIRONMENT,
    MIN_WINDOWS, REVISION, checked_stage,
    hash_artifact, pin, require_keys,
)
from updates_rank_gate import is_digest, read_bounded, require

MAX_INPUT = 32 * 1024 * 1024
MAX_COUNT = 10_000_000
MAX_US = 120_000_000
US_KEY = re.compile(r"[1-9][0-9]{0,8}")
SAFETY = {"forbidden_candidates", "candidate_writes", "served_order_changes"}
ROLLBACK = {"disabled_candidate", "baseline_stayed_served", "existing_pages_stayed_baseline",
            "opt_out_rejected_comparison"}
ANCHOR = {"origin", "environment", "source_commit", "artifact_sha256", "baseline", "candidate"}
OUTCOMES = {"completed", "no_change", "saturated", "timed_out", "failed"}


def count(value):
    require(type(value) is int and 0 <= value <= MAX_COUNT, "invalid observation count")
    return value


def percentile(histogram, expected):
    require(isinstance(histogram, dict) and len(histogram) <= 20_000, "invalid latency histogram")
    bins = []
    for key, value in histogram.items():
        require(US_KEY.fullmatch(key) and int(key) <= MAX_US and count(value) > 0, "invalid microsecond bin")
        bins.append((int(key), value))
    require(sum(value for _, value in bins) == expected, "latency observations do not reconcile")
    # No completed observation is a failure, not zero latency.
    if not expected:
        return MAX_US / 1000
    rank = (95 * expected + 99) // 100
    for us, value in sorted(bins):
        rank -= value
        if rank <= 0:
            return us / 1000
    raise AssertionError("verified histogram total did not reconcile")


def audited_failures(audit, expected):
    require_keys(audit, {"checked", "violations"}, "safety observation")
    require(count(audit["checked"]) == expected, "missing independent safety observations")
    violations = count(audit["violations"])
    require(violations <= expected, "more violations than checked observations")
    return violations


def reduce_cell(cell):
    require_keys(cell, {"selected", "outcomes", "shadow_us", "control_us", "sampled_us", "safety"},
                 "cohort observation")
    selected = count(cell["selected"])
    outcomes = cell["outcomes"]
    require_keys(outcomes, OUTCOMES, "shadow outcome")
    require(sum(map(count, outcomes.values())) == selected, "shadow outcomes do not reconcile")
    completed = outcomes["completed"] + outcomes["no_change"]
    require_keys(cell["safety"], SAFETY, "safety observations")
    return {
        "attempts": selected,
        "unfinished": selected - completed,
        "shadow_p95_ms": percentile(cell["shadow_us"], completed),
        "baseline_p95_ms": percentile(cell["control_us"], selected),
        "sampled_baseline_p95_ms": percentile(cell["sampled_us"], selected),
        **{field: audited_failures(cell["safety"][field], selected) for field in sorted(SAFETY)},
    }


def observations(raw, expected_sha, artifact_digest, now):
    pin(raw, expected_sha, "aggregate observations")
    source = decoded(raw, "updates-combined-operations-observations-v1")
    require_keys(source, {"schema", "windows", "rollback"} | ANCHOR, "operations observations")
    require(source["origin"] in ("approved-staging", "disposable-sandbox"), "unrecognized origin")
    require(isinstance(source["environment"], str) and ENVIRONMENT.fullmatch(source["environment"])
            and isinstance(source["source_commit"], str) and REVISION.fullmatch(source["source_commit"])
            and source["baseline"] == BASELINE and source["candidate"] == CANDIDATE,
            "unrecognized comparison identity")
    require(is_digest(artifact_digest) and source["artifact_sha256"] == artifact_digest,
            "actual binary does not match observed artifact")
    require_keys(source["rollback"], ROLLBACK, "rollback observations")
    report = {"schema": "updates-combined-staging-v1", **{key: source[key] for key in ANCHOR},
              "windows": [], "rollback": {}}
    for name, audit in source["rollback"].items():
        require_keys(audit, {"checked", "violations"}, "rollback observation")
        checked = count(audit["checked"])
        report["rollback"][name] = checked > 0 and audited_failures(audit, checked) == 0
        # Reject internally impossible counts even if the probe did not run.
        require(count(audit["violations"]) <= checked, "invalid rollback observation")
    windows = source["windows"]
    require(isinstance(windows, list) and MIN_WINDOWS <= len(windows) <= 20, "invalid observations window count")
    for window in windows:
        require_keys(window, {"start", "end", "cohorts"}, "observations window")
        require_keys(window["cohorts"], COHORTS, "observations cohort")
        report["windows"].append({"start": window["start"], "end": window["end"],
                                  "cohorts": {c: reduce_cell(window["cohorts"][c]) for c in sorted(COHORTS)}})
    # Apply the same staging criteria to diagnostic samples without changing
    # their actual origin. The independent acceptance gate still rejects them.
    blocks, _, _ = checked_stage(report, source, now, diagnostic_only=report["origin"] == "disposable-sandbox")
    return report, blocks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations-sha256", required=True,
                        help="digest supplied independently by the authorized observations custodian")
    parser.add_argument("observations", type=Path)
    parser.add_argument("artifact", type=Path)
    args = parser.parse_args()
    try:
        report, blocks = observations(read_bounded(args.observations, MAX_INPUT), args.observations_sha256,
                                      hash_artifact(args.artifact), datetime.now(timezone.utc))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
        sys.stderr.write("Aggregate observations could not be verified. No report or rollout authorized.\n")
        return 2
    sys.stdout.buffer.write(encode(report))
    if report["origin"] != "approved-staging":
        sys.stderr.write("Sandbox diagnostic only; the report cannot pass the acceptance gate.\n")
    for block in blocks:
        sys.stderr.write(f"{block}\n")
    return int(bool(blocks) or report["origin"] != "approved-staging")


if __name__ == "__main__":
    raise SystemExit(main())
