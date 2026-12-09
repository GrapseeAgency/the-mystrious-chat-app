#!/usr/bin/env python3
"""Pre-register and assess a complete blind-review batch without enabling a model."""
import argparse
from collections import Counter, defaultdict
from math import comb
import os
from pathlib import Path
import sys

from build_updates_blind_review import COHORTS, bounded, digest, encode, opaque, score_review
from updates_rank_gate import read_json, require

MIN_UNITS = 60
MIN_COHORT_UNITS = 8
MIN_CONTROL_CASES = 5
MIN_REVIEWERS = 3
MAX_REVIEWERS = 9
MIN_CANDIDATE_SHARE = 0.60
MAX_CONTROL_DISAGREEMENT = 0.20
MAX_SIGN_P_VALUE = 0.05


def decoded(raw, schema):
    out = read_json(raw.decode())
    require(isinstance(out, dict) and out.get("schema") == schema, "unexpected review schema")
    return out


def create_plan(packet_raw, key_raw, reviewer_codes, expected_key_digest):
    require(digest(key_raw) == expected_key_digest, "custodian key digest mismatch")
    packet = decoded(packet_raw, "updates-blind-review-v1")
    key = decoded(key_raw, "updates-blind-review-key-v1")
    require(key["packet_sha256"] == digest(packet_raw), "packet digest mismatch")
    require(key.get("control_protocol") == "predesignated-v1", "rebuild packet with predesignated controls")
    require(isinstance(reviewer_codes, list) and MIN_REVIEWERS <= len(reviewer_codes) <= MAX_REVIEWERS
            and all(opaque(code) for code in reviewer_codes) and len(set(reviewer_codes)) == len(reviewer_codes),
            "use a fixed roster of distinct assigned reviewer codes")
    case_ids = [case["case"] for case in packet["cases"]]
    require(len(case_ids) == len(set(case_ids)) and set(case_ids) == set(key["cases"]), "case mapping mismatch")
    cohorts, units = defaultdict(set), {}
    controls = 0
    for case, entry in key["cases"].items():
        require(not entry.get("fixture_only", False), "diagnostic lab fixtures cannot enter acceptance review")
        require(type(entry.get("matched_control")) is bool and type(entry.get("identical_order")) is bool
                and (not entry["matched_control"] or entry["identical_order"]), "invalid control metadata")
        if entry["matched_control"]:
            controls += 1
            continue
        unit = entry.get("evaluation_unit")
        cohort = entry["cohort"]
        require(opaque(unit) and cohort in COHORTS, "every measured case requires an assigned independent unit")
        require(unit not in units or units[unit] == cohort, "a case unit may not cross cohorts")
        units[unit] = cohort
        cohorts[cohort].add(unit)
    require(len(units) >= MIN_UNITS and controls >= MIN_CONTROL_CASES
            and all(len(cohorts[cohort]) >= MIN_COHORT_UNITS for cohort in COHORTS),
            "insufficient independent units, cohort coverage, or identical-order controls")
    return {"schema": "updates-blind-review-plan-v1", "packet_sha256": digest(packet_raw),
            "key_sha256": expected_key_digest, "reviewer_codes": sorted(reviewer_codes),
            "cases": len(case_ids), "evaluation_units": len(units),
            "cohort_units": {cohort: len(cohorts[cohort]) for cohort in sorted(COHORTS)},
            "controls": controls, "criteria": {"min_candidate_unit_win_share": MIN_CANDIDATE_SHARE,
            "max_control_disagreement": MAX_CONTROL_DISAGREEMENT, "max_one_sided_sign_p": MAX_SIGN_P_VALUE}}


def sign_p(wins, losses):
    total = wins + losses
    if not total:
        return 1.0
    return sum(comb(total, weight) for weight in range(wins, total + 1)) / 2**total


def assess(packet_raw, key_raw, plan_raw, replies, expected_plan_digest):
    require(digest(plan_raw) == expected_plan_digest, "pre-registered plan digest mismatch")
    plan = decoded(plan_raw, "updates-blind-review-plan-v1")
    expected = create_plan(packet_raw, key_raw, plan["reviewer_codes"], plan["key_sha256"])
    require(plan == expected, "pre-registered inputs or criteria changed")
    rows = [read_json(row.decode()) for row in replies]
    require(len(rows) == len(plan["reviewer_codes"]) and set(r["reviewer_code"] for r in rows) == set(plan["reviewer_codes"]),
            "all and only the pre-registered assigned reviewers must respond")
    diagnostic = score_review(packet_raw, key_raw, plan["key_sha256"], replies)
    key = decoded(key_raw, "updates-blind-review-key-v1")
    by_reviewer, cohorts = defaultdict(lambda: defaultdict(Counter)), {}
    for case, entry in key["cases"].items():
        if entry["matched_control"]:
            continue
        unit = entry["evaluation_unit"]
        cohorts[unit] = entry["cohort"]
        for response in rows:
            answer = response["choices"][case]
            answer = ("tie" if entry["identical_order"] else
                      entry[answer] if answer in ("A", "B") else answer)
            by_reviewer[unit][response["reviewer_code"]][answer] += 1
    summary, cohort_summary = Counter(), defaultdict(Counter)
    for unit, per_reviewer in by_reviewer.items():
        # Each reviewer gets at most one direction per unit regardless of
        # how often that reviewer picks a side on correlated requests.
        v = Counter()
        for tally in per_reviewer.values():
            a, b = tally["baseline"], tally["candidate"]
            v["baseline" if a > b else "candidate" if b > a else "neutral"] += 1
        # A repeated context still contributes one paired unit, not one unit
        # per request or per reviewer. Tie/neither remains in the denominator.
        a, b = v["baseline"], v["candidate"]
        leader = "candidate" if b > a else "baseline" if a > b else "no_clear_preference"
        summary[leader] += 1
        cohort_summary[cohorts[unit]][leader] += 1
    controls = plan["controls"] * len(rows)
    disagreement = diagnostic["control_disagreements"] / controls
    candidate_share = summary["candidate"] / len(by_reviewer)
    p_value = sign_p(summary["candidate"], summary["baseline"])
    blocks = []
    if candidate_share < MIN_CANDIDATE_SHARE:
        blocks.append("insufficient_candidate_unit_win_share")
    if disagreement > MAX_CONTROL_DISAGREEMENT:
        blocks.append("inconsistent_identical_order_controls")
    if p_value > MAX_SIGN_P_VALUE:
        blocks.append("paired_sign_evidence_below_threshold")
    for cohort in sorted(cohort_summary):
        counts = cohort_summary[cohort]
        if counts["candidate"] < counts["baseline"]:
            blocks.append("cohort_prefers_baseline:" + cohort)
    return {"schema": "updates-blind-review-assessment-v1", "plan_sha256": expected_plan_digest,
            "unit_outcomes": dict(summary), "cohort_unit_outcomes": dict(cohort_summary),
            "candidate_unit_win_share": candidate_share, "control_disagreement": disagreement,
            "one_sided_sign_p": p_value, "blocks": blocks,
            "eligible_for_manual_acceptance_review": not blocks,
            "do_not_enable_rollout": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    before = sub.add_parser("plan")
    for name in ("packet", "key", "roster", "output"):
        before.add_argument(name, type=Path)
    before.add_argument("--key-sha256", required=True)
    after = sub.add_parser("assess")
    for name in ("packet", "key", "plan"):
        after.add_argument(name, type=Path)
    after.add_argument("responses", type=Path, nargs="+")
    after.add_argument("--plan-sha256", required=True)
    args = parser.parse_args()
    try:
        packet, key = bounded(args.packet), bounded(args.key)
        if args.action == "plan":
            plan = create_plan(packet, key, read_json(bounded(args.roster).decode()), args.key_sha256)
            raw = encode(plan)
            with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as out:
                out.write(raw)
            sys.stdout.buffer.write(encode({"plan_sha256": digest(raw), "evaluation_units": plan["evaluation_units"],
                                          "cohort_units": plan["cohort_units"], "controls": plan["controls"]}))
        else:
            require(len(args.responses) <= MAX_REVIEWERS, "too many responses")
            report = assess(packet, key, bounded(args.plan), [bounded(path) for path in args.responses], args.plan_sha256)
            sys.stdout.buffer.write(encode(report))
    except (OSError, TypeError, ValueError, KeyError) as exc:
        sys.stderr.write(f"Blind review gate rejected its inputs ({type(exc).__name__}).\n")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
