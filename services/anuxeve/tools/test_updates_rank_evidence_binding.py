"""Assertions for rejecting mismatched review artifacts."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from updates_rank_gate import load_policy, verify_evidence


class ReviewArtifactChecks(unittest.TestCase):
    def test_receipt_must_match_exact_model_and_holdout_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            artifact = path / "model.json"
            original = json.dumps({"schema": "updates-features-v1", "beneficial": [0] * 8, "unwanted": [0] * 8}).encode()
            artifact.write_bytes(original)
            model_digest = hashlib.sha256(original).hexdigest()
            receipt = path / "receipt.json"
            receipt.write_text(json.dumps({"schema": "updates-holdout-receipt-v2", "cases": 3,
                                           "holdout_sha256": "a" * 64, "feature_version": "updates-features-v1",
                                           "baseline_version": "hybrid-v4", "candidate_version": "learned-v4-" + model_digest[:16],
                                           "candidate_artifact_sha256": model_digest}), encoding="utf-8")
            start = datetime(2026, 11, 1, tzinfo=timezone.utc)
            end = datetime(2026, 12, 1, tzinfo=timezone.utc)
            result = verify_evidence(receipt, artifact, "a" * 64, 3, "b" * 64, start, end)
            self.assertEqual(result["candidate_artifact_sha256"], model_digest)
            with self.assertRaisesRegex(ValueError, "holdout does not match"):
                verify_evidence(receipt, artifact, "c" * 64, 3, "b" * 64, start, end)
            artifact.write_bytes(original + b"\n")
            with self.assertRaisesRegex(ValueError, "candidate artifact does not match"):
                verify_evidence(receipt, artifact, "a" * 64, 3, "b" * 64, start, end)

    def test_policy_digest_is_checked_before_using_thresholds(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "policy.json"
            path.write_bytes(b'{"min_units":30}')
            with self.assertRaisesRegex(ValueError, "reviewed digest"):
                load_policy(path, "a" * 64)
