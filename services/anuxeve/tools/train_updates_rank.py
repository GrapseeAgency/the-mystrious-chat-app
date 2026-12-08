#!/usr/bin/env python3
"""Fit two small, deterministic logistic heads from a real curated training split."""
import argparse
from datetime import datetime
import hashlib
import json
from math import exp, isfinite, sqrt
from pathlib import Path
from updates_rank_gate import OPAQUE, read_json

DIM = 7
SCHEMA = "updates-features-v1"


def rows(path, cutoff):
    seen = set()
    with path.open(encoding="utf-8") as stream:
        for num, line in enumerate(iter(lambda: stream.readline(30_001), ""), 1):
            if num > 100_000 or len(line) > 30_000:
                raise ValueError("training input exceeds workload limit")
            row = read_json(line)
            stamp = datetime.fromisoformat(row["timestamp"])
            key = (row["request_id"], row["post_id"])
            x = row["features"]
            if (not all(isinstance(item, str) and OPAQUE.fullmatch(item) for item in key)
                    or not stamp.tzinfo or stamp >= cutoff or key in seen or row["featureVersion"] != SCHEMA
                    or not isinstance(x, list) or len(x) != DIM or any(type(a) not in (float, int) or not isfinite(a) or not 0 <= a <= 1 for a in x)
                    or row["source"] not in ("human-judgment", "opted-in-impression")
                    or (row["source"] == "opted-in-impression" and row.get("actually_seen") is not True)
                    or any(type(row[k]) is not bool for k in ("beneficial", "unwanted"))):
                raise ValueError(f"invalid, ineligible, or post-cutoff training record at line {num}")
            seen.add(key)
            yield [1.0] + list(map(float, x)), row["beneficial"], row["unwanted"]


def fit(examples, label):
    pos = sum(row[label] for row in examples)
    neg = len(examples) - pos
    if min(pos, neg) < 25 or len(examples) < 250:
        raise ValueError("each head needs at least 25 positive and negative examples and 250 rows")
    w = [0.0] * (DIM + 1)
    # Fit observed frequencies, not artificially balanced label probabilities.
    for step in range(150):
        grad = [0.0] * len(w)
        for row in examples:
            x = row[0]
            z = sum(wi * xi for wi, xi in zip(w, x))
            error = 1.0 / (1.0 + exp(-max(-35.0, min(35.0, z)))) - row[label]
            for i, v in enumerate(x):
                grad[i] += error * v
        rate = 0.9 / sqrt(1 + step / 20)
        for i in range(len(w)):
            w[i] -= rate * (grad[i] / len(examples) + (0.025 * w[i] if i else 0))
    return [round(x, 9) for x in w]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("training_jsonl", type=Path)
    ap.add_argument("artifact", type=Path)
    ap.add_argument("--holdout-start", required=True)
    args = ap.parse_args()
    try:
        cutoff = datetime.fromisoformat(args.holdout_start)
        if cutoff.tzinfo is None:
            raise ValueError("use a timezone-aware cutoff")
        samples = list(rows(args.training_jsonl, cutoff))
        model = {"schema": SCHEMA, "beneficial": fit(samples, 1), "unwanted": fit(samples, 2)}
        raw = (json.dumps(model, separators=(",", ":"), sort_keys=True, allow_nan=False) + "\n").encode()
        with args.artifact.open("xb") as output:
            output.write(raw)
        print(json.dumps({"sha256": hashlib.sha256(raw).hexdigest(), "examples": len(samples),
                          "status": "candidate-only", "holdout_start": cutoff.isoformat()}))
    except (KeyError, TypeError, ValueError, OSError) as exc:
        ap.exit(2, f"Unable to train: {exc}\n")


if __name__ == "__main__":
    main()
