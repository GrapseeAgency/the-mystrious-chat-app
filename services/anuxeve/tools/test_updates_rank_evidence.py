"""Offline acceptance assertions; no credentials, serving changes, or network."""
import unittest

import evaluate_updates_rank as evaluator
from updates_rank_gate import METRICS, assess, paired, read_json


class EvidenceChecks(unittest.TestCase):
    def test_duplicate_json_and_nonfinite_input_are_rejected(self):
        for raw in ('{"a":1,"a":2}', '{"x":NaN}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                read_json(raw)

    def test_pool_recall_and_bpref_are_not_ranked_coverage(self):
        row = {"candidates": ["good", "unknown", "bad"], "ranking": ["unknown", "good", "bad"]}
        result = evaluator.metric(row, {"good": 4, "bad": 0}, set(), dict.fromkeys(row["candidates"], "author"))
        self.assertEqual(result["recall_pool"], 1)
        self.assertEqual(result["bpref"], 1)
        self.assertAlmostEqual(result["judged_coverage10"], 2 / 3)

    def test_repeated_requests_do_not_create_independent_units(self):
        left, right = [], []
        for unit, count, effect in (("repeat", 50, 1), ("single", 1, -1)):
            for _ in range(count):
                left.append(dict.fromkeys(METRICS, 0) | {"unit": unit})
                right.append(dict.fromkeys(METRICS, effect) | {"unit": unit})
        result = paired({"baseline": left, "candidate": right})["ndcg10"]
        self.assertEqual(result["units"], 2)
        self.assertEqual(result["mean"], 0)
        self.assertIsNone(result["lower"])

    def test_missing_cohorts_and_absent_privacy_cases_block(self):
        number = {"judged_coverage10": 1, "latency_samples": 30, "latency_units": 30,
                  "p95_server_ms": 25, "privacy_fixture_units": 0,
                  "forbidden_candidates": 0, "forbidden_ranked": 0}
        report = {"overall": {"baseline": number, "candidate": number, "delta": {"p95_server_ms": 0}}}
        policy = {"languages": ["bn"], "min_units": 30, "min_judgment_coverage": 0.9,
                  "min_latency_samples": 30, "min_privacy_fixture_units": 5, "max_p95_ms": 100,
                  "max_p95_delta_ms": 10, "overall_ndcg_gain": 0.01, "allowed_drops": dict.fromkeys(METRICS, 0)}
        result = assess(report, {"overall": {"baseline": [], "candidate": []}}, policy)
        self.assertEqual(result["status"], "blocked")
        self.assertIn({"cohort": "overall", "reason": "insufficient_privacy_fixtures"}, result["checks_failed"])
        self.assertIn({"cohort": "bn/new", "reason": "missing_cohort"}, result["checks_failed"])


if __name__ == "__main__":
    unittest.main()
