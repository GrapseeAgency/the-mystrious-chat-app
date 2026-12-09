#!/usr/bin/env python3
"""Prepare a small rank-only proxy from published CQADupStack test qrels."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from html import unescape
import io
import json
from pathlib import Path
import re

import pyarrow.parquet as pq

DOMAINS = ("english", "gaming", "programmers")
WORDS = re.compile(r"[a-z][a-z0-9]{3,31}")
STOP = set("this that what where when which with were been will would could should have from about using used does doing into want make know much more most need please help some same your there their them only then than they http https html code issue problem question answer example between".split())


def verified_input(root, manifest, domain, role):
    meta = manifest["sources"][domain][role]
    file = root / meta["filename"]
    if file.parent != root or file.stat().st_size != meta["size"] or meta["size"] > 100_000_000:
        raise ValueError("Invalid benchmark source size or path")
    with file.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != meta["sha256"]:
        raise ValueError("Benchmark source digest mismatch")
    return file


def read_parquet(file):
    for batch in pq.ParquetFile(file).iter_batches(batch_size=2048):
        yield from batch.to_pylist()


def clean(text):
    return " ".join(unescape(re.sub(r"<[^>]{0,600}>", " ", text)).replace("\x00", "").split())


def tokens(text):
    return set(WORDS.findall(text.lower())) - STOP


def hash_order(*parts):
    return hashlib.sha256("\0".join(parts).encode()).digest()


def domain_cases(root, manifest, domain, case_count, skip_usable, retrieval_probe):
    query_file = verified_input(root, manifest, domain, "queries")
    qrels_file = verified_input(root, manifest, domain, "qrels")
    corpus_file = verified_input(root, manifest, domain, "corpus")
    queries = {str(row["_id"]): row["text"] for row in read_parquet(query_file)}
    judgments = defaultdict(set)
    qrels = qrels_file.read_bytes()
    for relation in csv.DictReader(io.StringIO(qrels.decode()), delimiter="\t"):
        if int(relation["score"]) > 0:
            judgments[relation["query-id"]].add(relation["corpus-id"])
    candidates = {}
    counts = Counter()
    for row in read_parquet(corpus_file):
        post = clean(row.get("title", "") + " " + row.get("text", ""))[:1500]
        if not post:
            continue
        terms = tokens(post)
        counts.update(terms)
        candidates[str(row["_id"])] = post, terms
    keys = sorted(judgments, key=lambda key: hash_order("anuxeve-public-probe-v1", domain, key))
    results = []
    usable = 0
    for key in keys:
        if key not in queries or len(judgments[key]) > 12 or not judgments[key] <= candidates.keys():
            continue
        cue_terms = tokens(clean(queries[key]))
        aliases = sorted((term for term in cue_terms if counts[term] >= 2), key=lambda t: (counts[t], t))[:3]
        if not aliases:
            continue
        if usable < skip_usable:
            usable += 1
            continue
        relevant = judgments[key]
        available = set(candidates) - relevant - {key}
        # Half deliberately difficult topical distractors, half fixed same-domain
        # distractors. Unjudged documents are never declared irrelevant.
        hard_count, random_count = (64, 216) if retrieval_probe else (32, 32)
        hard = sorted(available, key=lambda cid: (-len(candidates[cid][1] & cue_terms), hash_order(key, cid)))[:hard_count]
        rest = sorted(available - set(hard), key=lambda cid: hash_order("random", key, cid))[:random_count]
        ordered = sorted(set(hard) | set(rest) | relevant, key=lambda cid: hash_order("order", key, cid))
        row = {"domain": domain, "aliases": aliases, "items": [
            {"text": candidates[cid][0], "matched": cid in relevant} for cid in ordered
        ]}
        if retrieval_probe:
            row["retrievalProbe"] = True
            if skip_usable == 38:
                row["equalCueProbe"] = True
        elif skip_usable:
            row["queryTerms"] = sorted(cue_terms, key=lambda t: (counts[t], t))[:16]
        results.append(row)
        if len(results) == case_count:
            break
    if len(results) != case_count:
        raise ValueError("Insufficient usable held-out query groups")
    return results, hashlib.sha256(qrels).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--cases-per-domain", type=int, default=12, choices=range(1, 25))
    parser.add_argument("--skip-usable", type=int, default=0, choices=(0, 12, 28, 38),
                        help="Use disjoint query groups after the fixed first experiment")
    parser.add_argument("--retrieval-probe", action="store_true")
    args = parser.parse_args()
    if args.retrieval_probe and (args.skip_usable not in (28, 38) or args.cases_per_domain > 12):
        parser.error("the retrieval probe needs its frozen disjoint slice and at most 12 groups per domain")
    manifest_bytes = (args.inputs / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    data, provenance = [], {}
    for domain in DOMAINS:
        cases, qrel_sha = domain_cases(args.inputs, manifest, domain, args.cases_per_domain, args.skip_usable, args.retrieval_probe)
        data.extend(cases)
        provenance[domain] = qrel_sha
    payload = (json.dumps(data, separators=(",", ":"), ensure_ascii=True) + "\n").encode()
    if len(payload) >= (12 if args.retrieval_probe else 4) << 20:
        raise ValueError("Preparation would exceed the Go harness limit")
    with args.destination.open("xb") as f:
        f.write(payload)
    print(json.dumps({"manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(), "cases_sha256": hashlib.sha256(payload).hexdigest(),
                      "cases": len(data), "qrels_sha256": provenance}, sort_keys=True))


if __name__ == "__main__":
    main()
