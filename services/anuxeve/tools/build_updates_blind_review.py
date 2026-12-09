#!/usr/bin/env python3
"""Offline, blinded paired review; no production access or promotion."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import sys

from evaluate_updates_rank import ids
from updates_rank_gate import OPAQUE, require, read_json

REPLAY_COMMIT = re.compile(r"[0-9a-f]{40}")
MAX_ROWS = 80
MAX_LINE = 240_000
MAX_FILE = 30_000_000
CHOICES = {"A", "B", "tie", "neither"}
SOURCES = {"licensed-public", "fictional-review"}
COHORTS = {"new-reader", "following-heavy", "topic-led", "sparse-topic", "mixed-interests"}


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def bounded(path):
    with path.open("rb") as handle:
        raw = handle.read(MAX_FILE + 1)
    require(len(raw) <= MAX_FILE, "input exceeds review size limit")
    return raw


def opaque(value):
    return isinstance(value, str) and bool(OPAQUE.fullmatch(value))


def text_ok(value, limit):
    return isinstance(value, str) and 0 < len(value) <= limit and any(not c.isspace() for c in value) and all(
        c == "\n" or c == "\t" or 32 <= ord(c) < 127 or ord(c) >= 160 for c in value
    )


def rows(raw):
    lines = raw.splitlines()
    require(0 < len(lines) <= MAX_ROWS, "invalid review case count")
    for line in lines:
        require(0 < len(line) <= MAX_LINE, "invalid review row length")
        row = read_json(line.decode())
        require(isinstance(row, dict), "invalid review row")
        yield row


def load_material(raw):
    cases = {}
    for row in rows(raw):
        require(set(row) - {"evaluation_unit", "is_control", "fixture_only"} == {"request_id", "cohort", "intent", "source_class", "cards"}
                and opaque(row["request_id"]) and row["request_id"] not in cases,
                "invalid review material shape")
        require(row["cohort"] in COHORTS and row["source_class"] in SOURCES and text_ok(row["intent"], 600),
                "case must use approved non-live material and a supported cohort")
        require("evaluation_unit" not in row or opaque(row["evaluation_unit"]), "invalid evaluation unit")
        require("is_control" not in row or type(row["is_control"]) is bool, "invalid designated control flag")
        require("fixture_only" not in row or type(row["fixture_only"]) is bool, "invalid fixture-only flag")
        cards = row["cards"]
        require(isinstance(cards, dict) and 1 <= len(cards) <= 300, "invalid card inventory")
        for key, card in cards.items():
            require(opaque(key) and isinstance(card, dict) and set(card) == {"text", "attribution"}
                    and text_ok(card["text"], 1800) and text_ok(card["attribution"], 400),
                    "card needs bounded text and attribution")
        cases[row["request_id"]] = row
    return cases


def capture_arm(pair, name):
    value = pair[name]
    require(isinstance(value, dict) and opaque(value.get("rankVersion")), "missing arm version")
    candidates = ids(value, "candidates")
    ranking = ids(value, "ranking")
    require(bool(candidates) and bool(ranking) and set(ranking) <= set(candidates), "ranking escaped its pool")
    return value["rankVersion"], candidates, ranking[:10]


def make_review(material_raw, capture_raw):
    samples = load_material(material_raw)
    review, mapping = [], {}
    fixed_versions = None
    replay_commit = None
    paired = []
    for capture in rows(capture_raw):
        require(set(capture) == {"request_id", "pair"} and capture["request_id"] in samples, "unmatched or repeated capture")
        sample = samples.pop(capture["request_id"])
        pair = capture["pair"]
        require(isinstance(pair, dict) and pair.get("schema") in {
            "updates-reranker-pair-v2", "updates-reranker-pair-v3", "updates-cue-review-pair-v1"
        }, "unsupported paired capture")
        base_version, base_pool, baseline = capture_arm(pair, "baseline")
        cand_version, cand_pool, candidate = capture_arm(pair, "candidate")
        require(base_pool == cand_pool and base_version != cand_version,
                "this reviewer expects a changed scorer on an exact shared pool")
        versions = (base_version, cand_version)
        require(fixed_versions is None or fixed_versions == versions, "ranker versions changed inside the review")
        origin = pair.get("sourceCommit")
        require("sourceCommit" not in pair or (pair["schema"] == "updates-cue-review-pair-v1"
                and isinstance(origin, str) and REPLAY_COMMIT.fullmatch(origin)), "invalid replay source commit")
        require(fixed_versions is None or origin == replay_commit, "mixed or missing replay source commit")
        fixed_versions, replay_commit = versions, origin
        require((set(baseline) | set(candidate)) <= sample["cards"].keys(), "an eligible shown post has no approved card")

        # Only controls designated in the source material before replay may
        # be excluded. A real case on which the rankers agree is a neutral
        # result, not a reason to shrink the evaluation denominator.
        control = sample.get("is_control", False)
        identical = baseline == candidate
        require(not control or identical, "designated control must show identical orders")
        paired.append((sample, baseline, candidate, control, identical))
    require(not samples and bool(paired), "not every approved case has a capture")

    # Balance which side shows the candidate across measured, changed
    # pairings. Identical pairs cannot contribute to a side difference.
    group_indices = defaultdict(list)
    for i, (sample, _, _, _, identical) in enumerate(paired):
        if not identical:
            group_indices[sample["cohort"]].append(i)
    rng = secrets.SystemRandom()
    groups = list(group_indices.values())
    rng.shuffle(groups)
    odd_side = bool(secrets.randbelow(2))
    candidate_left = set()
    for group in groups:
        rng.shuffle(group)
        left_count = len(group) // 2
        if len(group) % 2:
            left_count += odd_side
            odd_side = not odd_side
        candidate_left.update(group[:left_count])

    for i, (sample, baseline, candidate, control, identical) in enumerate(paired):
        case_id = secrets.token_hex(12)
        shown = sorted(set(baseline) | set(candidate))
        card_ids = {item: secrets.token_hex(8) for item in shown}
        reverse = bool(secrets.randbelow(2)) if identical else i in candidate_left
        left, right = (candidate, baseline) if reverse else (baseline, candidate)
        # A card has a neutral alias; nothing in the review packet encodes an
        # account, snapshot, version, input ID, score or candidate origin.
        card_set = {card_ids[item]: sample["cards"][item] for item in shown}
        review.append({"case": case_id, "intent": sample["intent"], "cards": card_set,
                       "A": [card_ids[i] for i in left], "B": [card_ids[i] for i in right]})
        mapping[case_id] = {"A": "baseline" if left is baseline else "candidate",
                            "B": "baseline" if right is baseline else "candidate",
                            "cohort": sample["cohort"], "matched_control": control, "identical_order": identical}
        if sample.get("fixture_only", False):
            mapping[case_id]["fixture_only"] = True
        if "evaluation_unit" in sample:
            mapping[case_id]["evaluation_unit"] = sample["evaluation_unit"]
    rng.shuffle(review)
    packet = encode({"schema": "updates-blind-review-v1", "cases": review})
    key = {"schema": "updates-blind-review-key-v1", "packet_sha256": digest(packet),
           "control_protocol": "predesignated-v1", "material_sha256": digest(material_raw), "capture_sha256": digest(capture_raw),
           "versions": fixed_versions, "cases": mapping}
    if replay_commit is not None:
        key["source_commit"] = replay_commit
    template = {"packet_sha256": key["packet_sha256"], "reviewer_code": "",
                "choices": {case["case"]: None for case in review}}
    return packet, key, template


def make_offline_ballot(packet_raw):
    # Treat post text as data. A literal '</script>' must not terminate the
    # JSON element, and the HTML renderer only inserts text via textContent.
    body = encode({"packet": read_json(packet_raw.decode()), "packet_sha256": digest(packet_raw)})
    body = body.replace(b"<", b"\\u003c")
    source = Path(__file__).with_name("updates_blind_ballot.html").read_bytes()
    placeholder = b"__REVIEW_DATA__"
    require(source.count(placeholder) == 1, "invalid offline ballot template")
    return source.replace(placeholder, body, 1)


def write_bundle(root, packet, key, template):
    # No overwrites, no automatic sharing, restrictive local permissions.
    root.mkdir(mode=0o700)
    try:
        for directory in ("reviewer", "custodian"):
            (root / directory).mkdir(mode=0o700)
        for relative, raw in (("reviewer/packet.json", packet),
                              ("reviewer/response-template.json", encode(template)),
                              ("reviewer/open-ballot.html", make_offline_ballot(packet)),
                              ("custodian/key.json", encode(key))):
            target = root / relative
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as handle:
                handle.write(raw)
    except BaseException:
        shutil.rmtree(root)
        raise


def score_review(packet_raw, key_raw, expected_key_digest, replies):
    require(digest(key_raw) == expected_key_digest, "custodian key digest mismatch")
    packet = read_json(packet_raw.decode())
    key = read_json(key_raw.decode())
    require(packet.get("schema") == "updates-blind-review-v1" and key.get("schema") == "updates-blind-review-key-v1"
            and key.get("packet_sha256") == digest(packet_raw), "review packet does not match the custodian mapping")
    mapping = key["cases"]
    case_ids = [item["case"] for item in packet["cases"]]
    require(len(case_ids) == len(set(case_ids)) and mapping.keys() == set(case_ids), "case or mapping mismatch")
    counts = Counter()
    cohorts = defaultdict(Counter)
    case_votes = {case: Counter() for case in case_ids}
    control_disagreements = 0
    seen = set()
    for raw in replies:
        row = read_json(raw.decode())
        require(set(row) == {"packet_sha256", "reviewer_code", "choices"}
                and row["packet_sha256"] == key["packet_sha256"], "response belongs to a different review")
        reviewer = row["reviewer_code"]
        require(opaque(reviewer) and reviewer not in seen, "duplicate or invalid anonymous reviewer code")
        seen.add(reviewer)
        choices = row["choices"]
        require(isinstance(choices, dict) and choices.keys() == mapping.keys(), "complete every case")
        for case, response in choices.items():
            require(isinstance(response, str) and response in CHOICES, "invalid or missing case choice")
            entry = mapping[case]
            if entry["matched_control"]:
                control_disagreements += response in {"A", "B"}
                continue
            result = ("tie" if entry.get("identical_order") else
                      entry[response] if response in {"A", "B"} else response)
            counts[result] += 1
            cohorts[entry["cohort"]][result] += 1
            case_votes[case][result] += 1
    require(bool(seen), "at least one independent response is required")
    leads = Counter()
    for case, votes in case_votes.items():
        if mapping[case]["matched_control"]:
            continue
        a, b = votes["baseline"], votes["candidate"]
        leads["baseline" if a > b else "candidate" if b > a else "no_clear_preference"] += 1
    return {"schema": "updates-blind-review-result-v1", "packet_sha256": key["packet_sha256"],
            "rank_versions": key["versions"], "unique_reviewer_codes": len(seen),
            "cases": len(case_ids), "identical_order_controls": sum(x["matched_control"] for x in mapping.values()),
            "control_disagreements": control_disagreements, "votes": dict(counts),
            "by_cohort": dict(cohorts), "case_leads_excluding_controls": dict(leads),
            "diagnostic_only": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    make = actions.add_parser("make")
    for key in ("material", "captures", "output"):
        make.add_argument(key, type=Path)
    score = actions.add_parser("score")
    for key in ("packet", "key"):
        score.add_argument(key, type=Path)
    score.add_argument("responses", type=Path, nargs="+")
    score.add_argument("--key-sha256", required=True)
    args = parser.parse_args()
    try:
        if args.action == "make":
            packet, key, template = make_review(bounded(args.material), bounded(args.captures))
            write_bundle(args.output, packet, key, template)
            print(json.dumps({"cases": len(key["cases"]), "packet_sha256": key["packet_sha256"],
                              "key_sha256": digest(encode(key))}))
        else:
            require(len(args.responses) <= 24, "too many files for one review")
            print(json.dumps(score_review(bounded(args.packet), bounded(args.key), args.key_sha256,
                                          (bounded(path) for path in args.responses)), sort_keys=True))
    except (OSError, TypeError, ValueError, KeyError) as exc:
        sys.stderr.write(f"Review did not complete ({type(exc).__name__}). Check the private input format and digests.\n")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
