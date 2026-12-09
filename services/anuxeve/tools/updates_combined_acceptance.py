#!/usr/bin/env python3
"""Offline manual-review gate for combined For You. Never creates a live permit."""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import re
import sys
from pathlib import Path

from build_updates_blind_review import COHORTS, bounded, digest, encode
from updates_blind_review_prereg import MAX_REVIEWERS, assess, decoded
from updates_rank_gate import is_digest, read_bounded, require

CANDIDATE = "combined-guarded-v1"
BASELINE = "hybrid-v5"
MIN_WINDOWS = 3
MIN_CELL_ATTEMPTS = 100
MIN_WINDOW_MINUTES = 20
MAX_REPORT_AGE = timedelta(days=14)
MAX_ARTIFACT_BYTES = 128 * 1024 * 1024
P95_SHADOW_MS = 75
MAX_UNFINISHED_RATE = 0.01
MAX_BASELINE_P95_REGRESSION_MS = 10
ISO_UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
REVISION = re.compile(r"[0-9a-f]{40}")
ENVIRONMENT = re.compile(r"[a-z0-9][a-z0-9-]{2,47}")


def require_keys(value, keys, name):
    require(isinstance(value, dict) and value.keys() == keys, f"unexpected {name} fields")


def pin(raw, expected, label):
    require(is_digest(expected) and hmac.compare_digest(digest(raw), expected), f"{label} digest mismatch")


def utc(value):
    require(isinstance(value, str) and ISO_UTC.fullmatch(value), "expected a UTC second timestamp")
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def hash_artifact(path):
    h, count = hashlib.sha256(), 0
    with path.open("rb") as fd:
        while block := fd.read(1024 * 1024):
            count += len(block)
            require(count <= MAX_ARTIFACT_BYTES, "artifact exceeds the size bound")
            h.update(block)
    require(count > 0, "empty artifact")
    return h.hexdigest()


def checked_stage(stage, binding, now, *, diagnostic_only=False):
    require_keys(stage, {"schema", "origin", "environment", "source_commit", "artifact_sha256",
                         "baseline", "candidate", "windows", "rollback"}, "staging report")
    expected_origin = "disposable-sandbox" if diagnostic_only else "approved-staging"
    require(stage["origin"] == expected_origin and all(
        stage[k] == binding[k] for k in ("environment", "source_commit", "artifact_sha256", "baseline", "candidate")),
        "staging report does not describe the approved staging artifact")
    rollback = stage["rollback"]
    required_rollback = {"disabled_candidate", "baseline_stayed_served", "existing_pages_stayed_baseline",
                         "opt_out_rejected_comparison"}
    require_keys(rollback, required_rollback, "rollback")
    require(all(type(x) is bool for x in rollback.values()), "rollback checks must be boolean")
    blocked = [f"rollback:{name}" for name in sorted(required_rollback) if not rollback[name]]
    windows = stage["windows"]
    require(isinstance(windows, list) and MIN_WINDOWS <= len(windows) <= 20, "insufficient or oversized staging windows")
    last = None
    attempts = 0
    window_fields = {"start", "end", "cohorts"}
    cell_fields = {"attempts", "unfinished", "shadow_p95_ms", "baseline_p95_ms", "sampled_baseline_p95_ms",
                   "forbidden_candidates", "candidate_writes", "served_order_changes"}
    for n, window in enumerate(windows, start=1):
        require_keys(window, window_fields, "window")
        start, end = utc(window["start"]), utc(window["end"])
        require(end - start >= timedelta(minutes=MIN_WINDOW_MINUTES) and end <= now
                and start >= now - MAX_REPORT_AGE and (last is None or start >= last),
                "staging windows must be fresh, distinct and non-overlapping")
        last = end
        cohorts = window["cohorts"]
        require_keys(cohorts, COHORTS, "staging cohort")
        for code in sorted(COHORTS):
            cell = cohorts[code]
            require_keys(cell, cell_fields, "cohort measurement")
            for field in ("attempts", "unfinished", "forbidden_candidates", "candidate_writes", "served_order_changes"):
                require(type(cell[field]) is int and 0 <= cell[field] <= 10_000_000, "invalid count")
            require(cell["unfinished"] <= cell["attempts"], "unfinished exceeds attempts")
            for field in ("shadow_p95_ms", "baseline_p95_ms", "sampled_baseline_p95_ms"):
                require(type(cell[field]) in (int, float) and 0 < cell[field] <= 120_000, "invalid latency")
            attempts += cell["attempts"]
            label = f"window-{n}:{code}:"
            if cell["attempts"] < MIN_CELL_ATTEMPTS:
                blocked.append(label+"insufficient_attempts")
            if cell["attempts"] == 0 or cell["unfinished"] / cell["attempts"] > MAX_UNFINISHED_RATE:
                blocked.append(label+"unfinished_rate")
            if cell["shadow_p95_ms"] > P95_SHADOW_MS:
                blocked.append(label+"shadow_latency")
            if cell["sampled_baseline_p95_ms"] - cell["baseline_p95_ms"] > MAX_BASELINE_P95_REGRESSION_MS:
                blocked.append(label+"baseline_latency_regression")
            for field in ("forbidden_candidates", "candidate_writes", "served_order_changes"):
                if cell[field]:
                    blocked.append(label+field)
    return blocked, len(windows), attempts


def evaluate(binding_raw, expected_binding_digest, actual_artifact_digest, stage_raw,
             packet_raw, key_raw, plan_raw, responses, now):
    require(isinstance(now, datetime) and now.tzinfo is not None, "evaluation time must be timezone-aware")
    pin(binding_raw, expected_binding_digest, "independent review binding")
    binding = decoded(binding_raw, "updates-combined-review-binding-v1")
    require_keys(binding, {"schema", "baseline", "candidate", "source_commit", "artifact_sha256", "environment",
                           "plan_sha256", "staging_sha256"}, "binding")
    require(binding["candidate"] == CANDIDATE and binding["baseline"] == BASELINE
            and isinstance(binding["source_commit"], str) and REVISION.fullmatch(binding["source_commit"])
            and isinstance(binding["environment"], str) and ENVIRONMENT.fullmatch(binding["environment"]),
            "invalid combined review binding")
    require(is_digest(binding["artifact_sha256"]) and is_digest(actual_artifact_digest)
            and hmac.compare_digest(binding["artifact_sha256"],actual_artifact_digest), "different binary from review binding")
    pin(stage_raw, binding["staging_sha256"], "staging")
    pin(plan_raw, binding["plan_sha256"], "blind plan")
    key = decoded(key_raw, "updates-blind-review-key-v1")
    require(key["versions"] == [BASELINE, CANDIDATE], "blind packet uses a different comparison")
    require(key.get("source_commit") == binding["source_commit"],
            "blind replay did not use the reviewed source commit")
    result = assess(packet_raw, key_raw, plan_raw, responses, binding["plan_sha256"])
    stage = decoded(stage_raw,"updates-combined-staging-v1")
    blocked, windows, attempts = checked_stage(stage, binding, now)
    blocked = ["blind:" + entry for entry in result["blocks"]] + blocked
    return {"schema":"updates-combined-manual-review-v1",
            "status":"blocked" if blocked else "eligible_for_manual_review",
            "source_commit": binding["source_commit"], "artifact_sha256": actual_artifact_digest,
            "candidate": CANDIDATE, "binding_sha256":expected_binding_digest,
            "required_windows_checked":windows, "staging_attempts":attempts,
            "passes_blind_preference":result["eligible_for_manual_acceptance_review"],
            "blocks":blocked, "do_not_enable_rollout":True}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binding-sha256", required=True,
                        help="digest supplied independently by the authorized reviewer")
    for part in ("binding","artifact","staging","packet","key","plan"):
        parser.add_argument(part,type=Path)
    parser.add_argument("responses", nargs="+",type=Path)
    args=parser.parse_args()
    try:
        require(len(args.responses)<=MAX_REVIEWERS,"too many opinions")
        outcome=evaluate(read_bounded(args.binding,8000),args.binding_sha256,hash_artifact(args.artifact),
                         read_bounded(args.staging,200_000),bounded(args.packet),bounded(args.key),bounded(args.plan),
                         [bounded(p) for p in args.responses],datetime.now(timezone.utc))
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as exc:
        sys.stderr.write(f"Combined ranking evidence not accepted ({type(exc).__name__}). No rollout authorized.\n")
        return 2
    sys.stdout.buffer.write(encode(outcome))
    return 1 if outcome["blocks"] else 0


if __name__=="__main__":
    raise SystemExit(main())
