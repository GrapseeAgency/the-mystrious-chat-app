#!/usr/bin/env python3
"""Join private frozen judgments to real paired reranker captures without inventing labels."""
import argparse
from datetime import datetime
import hashlib
import json
from math import isfinite
import os
from pathlib import Path
import sys
import tempfile

from evaluate_updates_rank import ids, metric, validate_origins
from updates_rank_gate import LANGUAGE, OPAQUE, is_digest, matching_artifact_version, read_json, require

MAX_ROWS = 50_000
MAX_LINE_BYTES = 500_000


def records(path):
    with path.open("rb") as source:
        for n, line in enumerate(iter(lambda: source.readline(MAX_LINE_BYTES + 1), b""), 1):
            require(n <= MAX_ROWS and len(line) <= MAX_LINE_BYTES, "holdout input exceeds workload limit")
            value = read_json(line.decode("utf-8"))
            require(isinstance(value, dict), "expected a JSON object per line")
            yield value


def identifier(value):
    return isinstance(value, str) and OPAQUE.fullmatch(value) is not None


def load_cases(path):
    cases = {}
    for row in records(path):
        require(set(row) - {"latency_ms"} == {
            "request_id", "evaluation_unit", "timestamp", "language", "tenure", "judgments", "forbidden"
        }, "unexpected judgment fields")
        request = row["request_id"]
        require(identifier(request) and request not in cases and identifier(row["evaluation_unit"]),
                "missing or duplicate judgment case")
        stamp = datetime.fromisoformat(row["timestamp"])
        require(stamp.tzinfo is not None, "case timestamp requires a timezone")
        language = row["language"]
        require(isinstance(language, str) and LANGUAGE.fullmatch(language)
                and row["tenure"] in ("new", "established"), "invalid cohort")
        judgments = row["judgments"]
        require(isinstance(judgments, dict) and bool(judgments)
                and all(identifier(k) and type(v) is int and 0 <= v <= 4 for k, v in judgments.items()),
                "invalid human judgments")
        forbidden = ids(row, "forbidden")
        require(all(identifier(k) for k in forbidden) and not set(forbidden) & set(judgments),
                "invalid privacy fixtures or forbidden judgments")
        if "latency_ms" in row:
            require(isinstance(row["latency_ms"], dict) and set(row["latency_ms"]) == {"baseline", "candidate"}
                    and all(type(v) in (int, float) and isfinite(v) and v >= 0 for v in row["latency_ms"].values()),
                    "provide both independently measured latencies or neither")
        cases[request] = row
    require(bool(cases), "real judged cases are required")
    return cases


def make_row(case, pair):
    fields = {"schema", "featureVersion", "authors", "baseline", "candidate", "candidateArtifactSHA256"}
    require(isinstance(pair, dict), "invalid paired-capture format")
    schema = pair.get("schema")
    require((schema == "updates-reranker-pair-v2" and set(pair) == fields
             or schema == "updates-reranker-pair-v3" and set(pair) == fields | {"originMasks"})
            and identifier(pair["featureVersion"]) and is_digest(pair["candidateArtifactSHA256"]),
            "invalid paired-capture format")
    authors = pair["authors"]
    require(isinstance(authors, dict) and all(identifier(k) and identifier(v) for k, v in authors.items()),
            "capture must use opaque post and author IDs")
    output = {key: value for key, value in case.items() if key != "latency_ms"}
    output["authors"] = authors
    versions = []
    for side in ("baseline", "candidate"):
        arm = pair[side]
        require(isinstance(arm, dict) and set(arm) == {"rankVersion", "candidates", "ranking"}
                and identifier(arm["rankVersion"]), "invalid ranking arm")
        require(set(ids(arm, "candidates")) == set(authors), "capture author map must match its candidates")
        entry = {"candidates": arm["candidates"], "ranking": arm["ranking"]}
        if "latency_ms" in case:
            entry["server_ms"] = case["latency_ms"][side]
        metric(entry, case["judgments"], set(case["forbidden"]), authors)
        output[side] = entry
        versions.append(arm["rankVersion"])
    require(output["baseline"]["candidates"] == output["candidate"]["candidates"],
            "reranker comparisons must preserve retrieval order")
    require(versions[0] != versions[1], "no candidate ranker was applied")
    if schema == "updates-reranker-pair-v3":
        output["origin_masks"] = validate_origins(pair["originMasks"], output["baseline"]["candidates"])
    model_digest = pair["candidateArtifactSHA256"]
    require(matching_artifact_version(versions[0], versions[1], model_digest), "candidate version does not match its ranker and digest")
    return output, (pair["featureVersion"], *versions, model_digest)


def assemble(judgments, captures, destination):
    pending = load_cases(judgments)
    digest = hashlib.sha256()
    count = 0
    versions = None
    temporary = None
    try:
        # Write privately and publish only after every case has matched.
        with tempfile.NamedTemporaryFile(mode="wb", prefix=".updates-holdout-", dir=destination.parent,
                                         delete=False) as out:
            temporary = out.name
            for wrapper in records(captures):
                require(set(wrapper) == {"request_id", "pair"}, "invalid capture wrapper")
                request = wrapper["request_id"]
                require(identifier(request) and request in pending, "unknown or duplicate capture")
                row, current = make_row(pending.pop(request), wrapper["pair"])
                require(versions is None or versions == current, "capture versions changed inside the frozen set")
                versions = current
                encoded = (json.dumps(row, separators=(",", ":"), sort_keys=True, allow_nan=False) + "\n").encode()
                require(len(encoded) <= MAX_LINE_BYTES, "assembled row exceeds evaluator input limit")
                out.write(encoded)
                digest.update(encoded)
                count += 1
            require(not pending, "one or more judged cases have no capture")
        os.link(temporary, destination)  # atomic no-overwrite in the same directory
    finally:
        if temporary is not None:
            os.unlink(temporary)
    feature, baseline, candidate, model_digest = versions
    return {"schema": "updates-holdout-receipt-v2", "cases": count, "holdout_sha256": digest.hexdigest(),
            "feature_version": feature, "baseline_version": baseline, "candidate_version": candidate,
            "candidate_artifact_sha256": model_digest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("judgments", type=Path)
    parser.add_argument("captures", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        result = assemble(args.judgments, args.captures, args.destination)
    except (OSError, TypeError, ValueError, KeyError, OverflowError) as exc:
        # Detailed JSON and OS errors could reproduce private input or paths.
        sys.stderr.write(f"Holdout not written ({type(exc).__name__}). Check schema, pairing, and output permissions.\n")
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
