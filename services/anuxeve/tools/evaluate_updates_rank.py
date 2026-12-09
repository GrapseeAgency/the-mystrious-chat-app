#!/usr/bin/env python3
"""Compare two measured Updates rankings on one frozen set. No fabricated labels."""
import argparse
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
import json
from updates_rank_gate import METRICS, LANGUAGE, OPAQUE, assess, paired, load_policy, read_json, verify_evidence
from math import isfinite, log2
from statistics import mean

MAX_ROWS = 50_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def ids(record, key):
    value = record.get(key)
    require(isinstance(value, list) and len(value) <= (1200 if key == "candidates" else 300), f"invalid {key}")
    require(all(isinstance(x, str) and 0 < len(x) <= 128 for x in value), f"invalid IDs in {key}")
    require(len(set(value)) == len(value), f"duplicate IDs in {key}")
    return value


RETRIEVAL_SOURCES = ("following", "topic", "newAuthor", "recentPublic", "lexical", "graph", "semantic")


def validate_origins(masks, candidates):
    require(isinstance(masks, dict) and set(masks) == set(candidates)
            and all(type(mask) is int and 0 < mask < 1 << len(RETRIEVAL_SOURCES) for mask in masks.values()),
            "retrieval origin masks must cover exactly the eligible candidates")
    return masks


def retrieval_diagnostic(row, judgments):
    pool = ids(row["baseline"], "candidates")
    require(pool == ids(row["candidate"], "candidates"), "source attribution requires shared retrieval order")
    masks = validate_origins(row["origin_masks"], pool)
    relevant = {post for post, grade in judgments.items() if grade >= 2}
    found = relevant & masks.keys()
    baseline = set(ids(row["baseline"], "ranking")[:10])
    candidate = set(ids(row["candidate"], "ranking")[:10])
    totals = Counter(requests=1, judged_relevant=len(relevant), missed_in_retrieval=len(relevant - found),
                     retrieved_relevant=len(found), retrieved_but_not_baseline_top10=len(found - baseline),
                     retrieved_but_not_candidate_top10=len(found - candidate))
    sources = {}
    for offset, source in enumerate(RETRIEVAL_SOURCES):
        bit = 1 << offset
        available = {post for post, mask in masks.items() if mask & bit}
        helpful = available & relevant
        sources[source] = Counter(eligible=len(available), relevant=len(helpful),
                                  exclusive_relevant=sum(masks[post] == bit for post in helpful),
                                  baseline_top10_relevant=len(helpful & baseline),
                                  candidate_top10_relevant=len(helpful & candidate))
    return totals, sources


def dcg(values):
    return sum((2**v - 1) / log2(i + 2) for i, v in enumerate(values))


def bpref(ranking, judgments, relevant):
    nonrelevant = set(judgments) - relevant
    if not relevant or not nonrelevant:
        return None
    denominator = min(len(nonrelevant), len(relevant))
    skipped = 0
    credit = 0.0
    for post in ranking:
        if post in nonrelevant:
            skipped += 1
        elif post in relevant:
            credit += 1.0 - min(skipped, denominator) / denominator
    return credit / len(relevant)


def metric(entry, judgments, forbidden, authors):
    candidates = ids(entry, "candidates")
    ranking = ids(entry, "ranking")
    require(set(ranking) <= set(candidates), "ranking contains a post not in its candidate set")
    relevant = {p for p, v in judgments.items() if v >= 2}
    ideal = dcg(sorted(judgments.values(), reverse=True)[:10])
    top = ranking[:10]
    require(all(i in authors for i in top), "missing author ID for a top-ranked item")
    shown_authors = {authors[i] for i in top}
    p95_input = entry.get("server_ms")
    if p95_input is not None:
        require(isinstance(p95_input, (int, float)) and not isinstance(p95_input, bool)
                and isfinite(p95_input) and p95_input >= 0, "invalid server_ms")
    return {
        "recall100": len(set(candidates[:100]) & relevant) / len(relevant) if relevant else None,
        "recall_pool": len(set(candidates) & relevant) / len(relevant) if relevant else None,
        "bpref": bpref(ranking, judgments, relevant),
        "slot_fill10": len(top) / 10,
        "ndcg10": dcg([judgments.get(i, 0) for i in top]) / ideal if ideal else None,
        "judged_coverage10": sum(i in judgments for i in top) / len(top) if top else 0.0,
        "unique_authors10": len(shown_authors),
        "missing_slots10": 10 - len(top),
        "privacy_fixture": bool(forbidden),
        "forbidden_candidates": len(set(candidates) & forbidden),
        "forbidden_ranked": len(set(ranking) & forbidden),
        "server_ms": p95_input,
    }


def aggregate(values):
    out = {"requests": len(values)}
    for k in (*METRICS, "missing_slots10"):
        series = [x[k] for x in values if x[k] is not None]
        out[k] = round(mean(series), 6) if series else None
        if k in ("recall100", "recall_pool", "ndcg10", "bpref"):
            out[k + "_eligible_requests"] = len(series)
    for k in ("forbidden_candidates", "forbidden_ranked"):
        out[k] = sum(x[k] for x in values)
    times = sorted(x["server_ms"] for x in values if x["server_ms"] is not None)
    out["p95_server_ms"] = times[((95 * len(times) + 99) // 100) - 1] if times else None
    out["latency_samples"] = len(times)
    out["latency_units"] = len({x["unit"] for x in values if x["server_ms"] is not None})
    out["privacy_fixture_units"] = len({x["unit"] for x in values if x["privacy_fixture"]})
    return out


def evaluate(path, holdout_start, holdout_end=None, policy=None, evidence_inputs=None):
    seen = set()
    cohorts = defaultdict(lambda: {"baseline": [], "candidate": []})
    diagnostic_counts = defaultdict(Counter)
    diagnostic_sources = defaultdict(lambda: defaultdict(Counter))
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for line_index, line in enumerate(iter(lambda: f.readline(500_001), b""), 1):
            require(line_index <= MAX_ROWS, "too many rows for a single bounded evaluation")
            require(len(line) <= 500_000, f"row {line_index} too large")
            digest.update(line)
            row = read_json(line.decode("utf-8"))
            request = row["request_id"]
            stamp = datetime.fromisoformat(row["timestamp"])
            require(isinstance(request, str) and OPAQUE.fullmatch(request) and request not in seen,
                    f"invalid request in row {line_index}")
            unit = row.get("evaluation_unit")
            require((unit is None and policy is None) or (isinstance(unit, str) and OPAQUE.fullmatch(unit)),
                    f"invalid evaluation unit in row {line_index}")
            require(stamp.tzinfo and stamp >= holdout_start, f"row {line_index} predates frozen holdout")
            require(holdout_end is None or stamp < holdout_end, f"row {line_index} follows frozen holdout")
            seen.add(request)
            judgments, authors = row["judgments"], row["authors"]
            require(isinstance(judgments, dict) and all(type(v) is int and 0 <= v <= 4 for v in judgments.values()),
                    f"invalid judgments in row {line_index}")
            require(isinstance(authors, dict) and all(isinstance(x, str) and x for x in authors.values()),
                    f"invalid authors in row {line_index}")
            forbidden = set(ids(row, "forbidden"))
            require(not forbidden & set(judgments), "forbidden items must not enter the judgment pool")
            language = row["language"]
            tenure = row["tenure"]
            require(isinstance(language, str) and LANGUAGE.fullmatch(language) and tenure in ("new", "established"),
                    "a real language and account-tenure cohort is required")
            results = {name: metric(row[name], judgments, forbidden, authors) for name in ("baseline", "candidate")}
            # Compare latency on the same requests, not on disjoint samples.
            if any(value["server_ms"] is None for value in results.values()):
                for value in results.values():
                    value["server_ms"] = None
            cohort_keys = ("overall", language, tenure, language + "/" + tenure)
            if "origin_masks" in row:
                totals, sources = retrieval_diagnostic(row, judgments)
                for cohort in cohort_keys:
                    diagnostic_counts[cohort].update(totals)
                    for source, values in sources.items():
                        diagnostic_sources[cohort][source].update(values)
            for name, result in results.items():
                result["unit"] = (unit is None, request if unit is None else unit)
                for cohort in cohort_keys:
                    cohorts[cohort][name].append(result)
    require(bool(seen), "an actual labeled holdout is required")
    report = {key: {name: aggregate(rows) for name, rows in sides.items()}
              for key, sides in sorted(cohorts.items())}
    for sides in report.values():
        baseline, candidate = sides["baseline"], sides["candidate"]
        sides["delta"] = {
            k: round(candidate[k] - baseline[k], 6)
            for k in (*METRICS, "missing_slots10", "p95_server_ms")
            if candidate[k] is not None and baseline[k] is not None
        }
    if policy is not None:
        require(evidence_inputs is not None and holdout_end is not None, "promotion requires full evidence binding")
        receipt, artifact, reviewed_policy_sha = evidence_inputs
        bound = verify_evidence(receipt, artifact, digest.hexdigest(), len(seen), reviewed_policy_sha,
                                holdout_start, holdout_end)
        report["promotion"] = assess(report, cohorts, policy)
        report["promotion"]["evidence"] = bound
    else:
        for name, sides in report.items():
            sides["paired"] = paired(cohorts[name])
    if diagnostic_counts:
        report["retrievalDiagnostics"] = {
            cohort: {"totals": dict(totals), "sources": dict(diagnostic_sources[cohort])}
            for cohort, totals in sorted(diagnostic_counts.items())
        }
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input_jsonl", help="Human-judged frozen comparisons; no user message content in this file.")
    ap.add_argument("--holdout-start", required=True, help="ISO-8601 UTC training cutoff; inclusive")
    ap.add_argument("--holdout-end", help="ISO-8601 exclusive end; required for promotion assessment")
    ap.add_argument("--promotion-policy", help="Explicit thresholds and required language inventory")
    ap.add_argument("--policy-sha256", help="SHA-256 previously recorded when the policy was reviewed")
    ap.add_argument("--holdout-receipt", help="Receipt from the private holdout assembler")
    ap.add_argument("--candidate-artifact", help="Exact candidate model used for the paired captures")
    args = ap.parse_args()
    try:
        cutoff = datetime.fromisoformat(args.holdout_start)
        require(cutoff.tzinfo is not None, "a timezone-aware cutoff is required")
        end = datetime.fromisoformat(args.holdout_end) if args.holdout_end else None
        require(end is None or (end.tzinfo is not None and end > cutoff), "invalid holdout end")
        require(not args.promotion_policy or end is not None, "promotion assessment requires a frozen end")
        evidence_args = (args.policy_sha256, args.holdout_receipt, args.candidate_artifact)
        if args.promotion_policy:
            require(all(evidence_args), "promotion requires a reviewed policy digest, holdout receipt, and candidate artifact")
            policy, policy_sha = load_policy(args.promotion_policy, args.policy_sha256)
            evidence = (args.holdout_receipt, args.candidate_artifact, policy_sha)
        else:
            require(not any(evidence_args), "evidence flags require a promotion policy")
            policy, evidence = None, None
        report = evaluate(args.input_jsonl, cutoff, end, policy, evidence)
    except (ValueError, TypeError, KeyError, OSError) as exc:
        ap.exit(2, f"Invalid evaluation input: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    if any(report["overall"][side][key] for side in ("baseline", "candidate")
           for key in ("forbidden_candidates", "forbidden_ranked")):
        return 1
    return 3 if report.get("promotion", {}).get("status") == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
