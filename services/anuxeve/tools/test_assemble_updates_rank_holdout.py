"""Source-level assertions for the private comparison package."""
import unittest

from assemble_updates_rank_holdout import make_row


class PairedCaptureChecks(unittest.TestCase):
    def setUp(self):
        self.case = {"request_id": "case", "evaluation_unit": "unit", "timestamp": "2026-12-01T00:00:00Z",
                     "language": "bn", "tenure": "new", "judgments": {"a": 4, "b": 0}, "forbidden": []}
        self.pair = {"schema": "updates-reranker-pair-v2", "featureVersion": "updates-features-v1",
                     "authors": {"a": "alice", "b": "betty"}, "candidateArtifactSHA256": "a" * 64,
                     "baseline": {"rankVersion": "hybrid-v4", "candidates": ["a", "b"], "ranking": ["b", "a"]},
                     "candidate": {"rankVersion": "learned-v4-" + "a" * 16, "candidates": ["a", "b"], "ranking": ["a", "b"]}}

    def test_preserves_labels_and_ignores_missing_latency(self):
        output, _ = make_row(self.case, self.pair)
        self.assertEqual(output["judgments"], self.case["judgments"])
        self.assertNotIn("server_ms", output["baseline"])
        self.assertEqual(output["baseline"]["candidates"], output["candidate"]["candidates"])

    def test_reordered_retrieval_is_not_a_paired_reranker_comparison(self):
        self.pair["candidate"]["candidates"] = ["b", "a"]
        with self.assertRaises(ValueError):
            make_row(self.case, self.pair)

    def test_capture_cannot_smuggle_extra_features_or_body(self):
        self.pair["features"] = {"a": [1]}
        with self.assertRaises(ValueError):
            make_row(self.case, self.pair)

    def test_full_digest_must_agree_with_candidate_version(self):
        self.pair["candidateArtifactSHA256"] = "b" * 64
        with self.assertRaises(ValueError):
            make_row(self.case, self.pair)
