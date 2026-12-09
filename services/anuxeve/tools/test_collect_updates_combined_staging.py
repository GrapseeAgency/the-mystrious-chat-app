"""Only synthetic controls; never staging evidence."""

import json
import tempfile
import subprocess
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

from build_updates_blind_review import digest, encode
from collect_updates_combined_staging import OUTCOMES, SAFETY, observations, percentile
from test_updates_combined_acceptance import ARTIFACT, NOW, inputs
from updates_combined_acceptance import checked_stage


def fixture(origin="approved-staging", now=NOW):
    _, report, *_ = inputs(now=now)
    report.update(schema="updates-combined-operations-observations-v1", origin=origin)
    report["rollback"] = {name: {"checked": 1, "violations": 0} for name in report["rollback"]}
    for w in report["windows"]:
        for name in w["cohorts"]:
            w["cohorts"][name] = {
                "selected": 120, "outcomes": dict.fromkeys(OUTCOMES, 0) | {"completed": 90, "no_change": 30},
                "shadow_us": {"60000": 120}, "control_us": {"75000": 120}, "sampled_us": {"79000": 120},
                "safety": {probe: {"checked": 120, "violations": 0} for probe in SAFETY},
            }
    return report


class TestCollector(unittest.TestCase):
    def check(self, data):
        raw = encode(data)
        return observations(raw, digest(raw), digest(ARTIFACT), NOW)

    def test_compatible_report(self):
        data = fixture()
        report, blocks = self.check(data)
        self.assertEqual(blocks, [])
        self.assertEqual(report, inputs()[1])

    def test_diagnostic_origin_never_passes_acceptance_reader(self):
        data = fixture("disposable-sandbox")
        report, blocks = self.check(data)
        self.assertFalse(blocks)
        self.assertEqual(report["origin"], "disposable-sandbox")
        with self.assertRaisesRegex(ValueError, "approved staging artifact"):
            checked_stage(report, data, NOW)

    def test_incomplete_accounting_fails_closed(self):
        for field, mutation, error in (
            ("outcomes", {"completed": 89}, "outcomes do not reconcile"),
            ("shadow_us", {"60000": 119}, "latency observations do not reconcile"),
            ("control_us", {"75000": 119}, "latency observations do not reconcile"),
            ("sampled_us", {"79000": 119}, "latency observations do not reconcile"),
            ("safety", {"candidate_writes": {"checked": 119, "violations": 0}}, "missing independent safety"),
        ):
            with self.subTest(field=field):
                data = fixture()
                data["windows"][0]["cohorts"]["new-reader"][field].update(mutation)
                with self.assertRaisesRegex(ValueError, error):
                    self.check(data)

    def test_retains_shed_timed_out_and_unsuccessful_attempts(self):
        data = fixture()
        cell = data["windows"][0]["cohorts"]["new-reader"]
        cell["outcomes"].update(completed=87, saturated=1, timed_out=1, failed=1)
        cell["shadow_us"]["60000"] = 117
        cell["safety"]["forbidden_candidates"]["violations"] = 1
        next(iter(data["rollback"].values()))["checked"] = 0
        report, blocks = self.check(data)
        self.assertEqual(report["windows"][0]["cohorts"]["new-reader"]["unfinished"], 3)
        self.assertIn("window-1:new-reader:unfinished_rate", blocks)
        self.assertIn("window-1:new-reader:forbidden_candidates", blocks)
        self.assertEqual(len(blocks), 3)

    def test_nearest_rank_and_strict_histogram(self):
        self.assertEqual(percentile({"75001": 5, "75000": 95}, 100), 75)
        self.assertEqual(percentile({"75001": 6, "75000": 94}, 100), 75.001)
        self.assertEqual(percentile({}, 0), 120000)
        for hist in ({"007": 1}, {"0": 1}, {"2": True}, {"2": -1}, {"2": 0}, {"120000001": 1}):
            with self.subTest(hist=hist), self.assertRaises(ValueError):
                percentile(hist, 1)

    def test_integrity_and_extra_fields(self):
        data = fixture()
        raw = encode(data)
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            observations(raw, "e"*64, digest(ARTIFACT), NOW)
        with self.assertRaisesRegex(ValueError, "actual binary"):
            observations(raw, digest(raw), "e"*64, NOW)
        data["windows"][0]["cohorts"]["new-reader"]["unexpected"] = 1
        with self.assertRaisesRegex(ValueError, "unexpected cohort"):
            self.check(data)

    def test_cli_leaves_diagnostic_labeled_and_errors_without_output(self):
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)
            source, binary = d/"observations", d/"binary"
            raw = encode(fixture("disposable-sandbox", datetime.now(timezone.utc)))
            source.write_bytes(raw)
            binary.write_bytes(ARTIFACT)
            tool = Path(__file__).with_name("collect_updates_combined_staging.py")
            command = [sys.executable, str(tool), "--observations-sha256", digest(raw), str(source), str(binary)]
            first = subprocess.run(command, capture_output=True)
            self.assertEqual(first.returncode, 1, first.stderr)
            self.assertEqual(json.loads(first.stdout)["origin"], "disposable-sandbox")
            binary.write_bytes(b"mismatch")
            second = subprocess.run(command, capture_output=True)
            self.assertEqual(second.returncode, 2)
            self.assertFalse(second.stdout)


if __name__ == "__main__":
    unittest.main()
