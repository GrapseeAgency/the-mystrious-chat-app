#!/usr/bin/env python3
"""Compare two measured Updates rankings on one frozen set. No fabricated labels."""
import argparse
from collections import defaultdict
from datetime import datetime
import json
import re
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


def dcg(values):
    return sum((2**v - 1) / log2(i + 2) for i, v in enumerate(values))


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
        "ndcg10": dcg([judgments.get(i, 0) for i in top]) / ideal if ideal else None,
        "judged_coverage10": sum(i in judgments for i in top) / len(top) if top else 0.0,
        "unique_authors10": len(shown_authors),
        "missing_slots10": 10 - len(top),
        "forbidden_candidates": len(set(candidates) & forbidden),
        "forbidden_ranked": len(set(ranking) & forbidden),
        "server_ms": p95_input,
    }


def aggregate(values):
    out = {"requests": len(values)}
    for k in ("recall100", "ndcg10", "judged_coverage10", "unique_authors10", "missing_slots10"):
        series = [x[k] for x in values if x[k] is not None]
        out[k] = round(mean(series), 6) if series else None
        if k in ("recall100", "ndcg10"):
            out[k + "_eligible_requests"] = len(series)
    for k in ("forbidden_candidates", "forbidden_ranked"):
        out[k] = sum(x[k] for x in values)
    times = sorted(x["server_ms"] for x in values if x["server_ms"] is not None)
    out["p95_server_ms"] = times[((95 * len(times) + 99) // 100) - 1] if times else None
    out["latency_samples"] = len(times)
    return out


def evaluate(path, holdout_start):
    seen = set()
    cohorts = defaultdict(lambda: {"baseline": [], "candidate": []})
    with open(path, encoding="utf-8") as f:
        for line_index, line in enumerate(f, 1):
            require(line_index <= MAX_ROWS, "too many rows for a single bounded evaluation")
            require(len(line) <= 500_000, f"row {line_index} too large")
            row = json.loads(line)
            request = row["request_id"]
            stamp = datetime.fromisoformat(row["timestamp"])
            require(isinstance(request, str) and request and request not in seen, f"invalid request in row {line_index}")
            require(stamp.tzinfo and stamp >= holdout_start, f"row {line_index} predates frozen holdout")
            seen.add(request)
            judgments, authors = row["judgments"], row["authors"]
            require(isinstance(judgments, dict) and all(type(v) is int and 0 <= v <= 4 for v in judgments.values()),
                    f"invalid judgments in row {line_index}")
            require(isinstance(authors, dict) and all(isinstance(x, str) and x for x in authors.values()),
                    f"invalid authors in row {line_index}")
            forbidden = set(ids(row, "forbidden"))
            require(not forbidden & {p for p, v in judgments.items() if v >= 2},
                    "forbidden items cannot be positively judged")
            language = row["language"]
            tenure = row["tenure"]
            require(isinstance(language,str) and (language=="mixed" or re.fullmatch(r"[a-z]{2,3}(?:-[a-z0-9]{2,8}){0,3}",language)) and tenure in ("new", "established"),
                    "a real language and account-tenure cohort is required")
            for name in ("baseline", "candidate"):
                result = metric(row[name], judgments, forbidden, authors)
                for cohort in ("overall", language, tenure, language + "/" + tenure):
                    cohorts[cohort][name].append(result)
    require(bool(seen), "an actual labeled holdout is required")
    report = {key: {name: aggregate(rows) for name, rows in sides.items()}
              for key, sides in sorted(cohorts.items())}
    for sides in report.values():
        baseline, candidate = sides["baseline"], sides["candidate"]
        sides["delta"] = {
            k: round(candidate[k] - baseline[k], 6)
            for k in ("ndcg10", "recall100", "judged_coverage10", "unique_authors10",
                      "missing_slots10", "p95_server_ms")
            if candidate[k] is not None and baseline[k] is not None
        }
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input_jsonl", help="Human-judged frozen comparisons; no user message content in this file.")
    ap.add_argument("--holdout-start", required=True, help="ISO-8601 UTC training cutoff; inclusive")
    args = ap.parse_args()
    try:
        cutoff = datetime.fromisoformat(args.holdout_start)
        require(cutoff.tzinfo is not None, "a timezone-aware cutoff is required")
        report = evaluate(args.input_jsonl, cutoff)
    except (ValueError, TypeError, KeyError, OSError) as exc:
        ap.exit(2, f"Invalid evaluation input: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    overall = report["overall"]["candidate"]
    # Fail closed only on a known privacy violation. Model promotion needs
    # adequate judgments, confidence bounds, and an explicit release decision.
    return 1 if overall["forbidden_candidates"] or overall["forbidden_ranked"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
