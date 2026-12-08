"""Conservative, offline eligibility report. Not a serving or rollout control."""
from collections import defaultdict
import json
from math import sqrt
import re
from statistics import mean, NormalDist

METRICS = ("ndcg10", "recall100", "recall_pool", "bpref", "judged_coverage10", "unique_authors10", "slot_fill10")
LANGUAGE = re.compile(r"mixed|[a-z]{2,3}(?:-[a-z0-9]{2,8}){0,3}")
OPAQUE = re.compile(r"[A-Za-z0-9_-]{1,128}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def distinct_json(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "duplicate JSON field")
        out[key] = value
    return out


def reject_number(_):
    raise ValueError("non-finite JSON number")


def read_json(raw):
    return json.loads(raw, object_pairs_hook=distinct_json, parse_constant=reject_number)


def paired(sides, z=1.959963984540054):
    # Every independent unit has equal weight, regardless of request count.
    groups = {name: defaultdict(lambda: [0.0, 0]) for name in METRICS}
    for a, b in zip(sides["baseline"], sides["candidate"]):
        for name in METRICS:
            if a[name] is not None and b[name] is not None:
                total = groups[name][a["unit"]]
                total[0] += b[name] - a[name]
                total[1] += 1
    result = {}
    for name in METRICS:
        values = [s / n for s, n in groups[name].values()]
        count = len(values)
        avg = mean(values) if values else None
        lo, hi = None, None
        if count >= 30:
            half = z * sqrt(sum((x - avg) ** 2 for x in values) / (count * (count - 1)))
            lo, hi = avg - half, avg + half
        result[name] = {"units": count, "mean": avg, "lower": lo, "upper": hi}
    return result


def load_policy(path):
    with open(path, encoding="utf-8") as f:
        raw = f.read(20_001)
    require(len(raw) <= 20_000, "promotion policy is oversized")
    p = read_json(raw)
    numeric = {"min_units": (30, 50_000), "min_latency_samples": (30, 50_000), "min_privacy_fixture_units": (1, 50_000),
               "min_judgment_coverage": (0.5, 1), "max_p95_ms": (1, 30_000),
               "max_p95_delta_ms": (0, 10_000), "overall_ndcg_gain": (0, 1)}
    require(isinstance(p, dict) and set(p) == set(numeric) | {"languages", "allowed_drops"},
            "unexpected promotion policy fields")
    langs = p["languages"]
    require(isinstance(langs, list) and 1 <= len(langs) <= 40
            and all(isinstance(x, str) and LANGUAGE.fullmatch(x) for x in langs)
            and len(langs) == len(set(langs)), "invalid required language inventory")
    require(all(type(p[k]) is int for k in ("min_units", "min_latency_samples", "min_privacy_fixture_units")),
            "sample floors must be integers")
    for key, (low, high) in numeric.items():
        require(type(p[key]) in (int, float) and low <= p[key] <= high, f"invalid {key}")
    drops = p["allowed_drops"]
    require(isinstance(drops, dict) and set(drops) == set(METRICS), "every metric needs an explicit tolerance")
    require(all(type(v) in (int, float) and 0 <= v <= (10 if k == "unique_authors10" else 1)
                for k, v in drops.items()), "invalid allowed drop")
    return p


def assess(report, raw_cohorts, policy):
    tenures = ("new", "established")
    required = ["overall", *tenures]
    for lang in policy["languages"]:
        required.extend((lang, *(lang + "/" + tenure for tenure in tenures)))
    # Conservative simultaneous normal bounds, not exact finite-sample inference.
    z = NormalDist().inv_cdf(1 - 0.05 / (2 * len(required) * len(METRICS)))
    blocked = []
    for name in report:
        report[name]["paired"] = paired(raw_cohorts[name], z)
    for cohort in required:
        if cohort not in report:
            blocked.append({"cohort": cohort, "reason": "missing_cohort"})
            continue
        side = report[cohort]
        for name in ("baseline", "candidate"):
            current = side[name]
            for reason, fails in (
                ("judgment_coverage", current["judged_coverage10"] < policy["min_judgment_coverage"]),
                ("latency_sample_count", current["latency_samples"] < policy["min_latency_samples"]),
                ("latency_unit_count", current["latency_units"] < policy["min_units"]),
                ("latency_ceiling", current["p95_server_ms"] is None or current["p95_server_ms"] > policy["max_p95_ms"]),
            ):
                if fails:
                    blocked.append({"cohort": cohort, "side": name, "reason": reason})
        delta = side["delta"].get("p95_server_ms")
        if delta is None or delta > policy["max_p95_delta_ms"]:
            blocked.append({"cohort": cohort, "reason": "latency_regression"})
        for name, allowed in policy["allowed_drops"].items():
            measurement = side["paired"][name]
            floor = policy["overall_ndcg_gain"] if cohort == "overall" and name == "ndcg10" else -allowed
            if measurement["units"] < policy["min_units"] or measurement["lower"] is None:
                blocked.append({"cohort": cohort, "metric": name, "reason": "insufficient_paired_units"})
            elif measurement["lower"] < floor:
                blocked.append({"cohort": cohort, "metric": name, "reason": "quality_lower_bound"})
    if report["overall"]["candidate"]["privacy_fixture_units"] < policy["min_privacy_fixture_units"]:
        blocked.append({"cohort": "overall", "reason": "insufficient_privacy_fixtures"})
    for name in ("baseline", "candidate"):
        side = report["overall"][name]
        if side["forbidden_candidates"] or side["forbidden_ranked"]:
            blocked.append({"cohort": "overall", "side": name, "reason": "forbidden_exposure"})
    return {"status": "blocked" if blocked else "eligible_for_manual_review", "checks_failed": blocked,
            "required_cohorts": required, "comparison": "unit-weighted paired normal bounds with Bonferroni adjustment"}
