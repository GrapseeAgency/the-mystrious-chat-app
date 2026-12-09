import unittest

from build_updates_blind_review import COHORTS, digest, encode
from updates_blind_review_prereg import assess, create_plan, sign_p


def examples(*, shrink=False, cohort_condition=False, controls_fail=False, natural_agreement=False, diagnostic=False):
    mapping = {}
    for cohort in sorted(COHORTS):
        for i in range(12):
            item = f"{cohort}-{i}"
            mapping[item] = {"evaluation_unit": f"{cohort}-{i if not shrink else 0}", "cohort": cohort,
                             "matched_control": False, "identical_order": natural_agreement and i == 0, "A": "baseline", "B": "candidate"}
    for i in range(5):
        mapping[f"control-{i}"] = {"cohort": "new-reader", "matched_control": True, "identical_order": True,
                                   "A": "baseline", "B": "candidate"}
    if diagnostic:
        next(iter(mapping.values()))["fixture_only"] = True
    packet = encode({"schema": "updates-blind-review-v1", "cases": [{"case": case} for case in mapping]})
    key = encode({"schema": "updates-blind-review-key-v1", "packet_sha256": digest(packet),
                  "control_protocol": "predesignated-v1", "versions": ["rule", "candidate"], "cases": mapping})
    roster = ["editor-a", "editor-b", "editor-c"]
    responses = [encode({"packet_sha256": digest(packet), "reviewer_code": who,
                         "choices": {case: ("A" if controls_fail else "tie") if info["matched_control"]
                                     else ("A" if cohort_condition and info["cohort"] == "topic-led" else "B")
                                     for case, info in mapping.items()}}) for who in roster]
    return packet, key, roster, responses


class TestBlindPlan(unittest.TestCase):
    def check_batch(self, **kw):
        packet, key, roster, responses = examples(**kw)
        plan = encode(create_plan(packet, key, roster, digest(key)))
        return assess(packet, key, plan, responses, digest(plan))

    def test_complete_unit_based_report_never_enables(self):
        result = self.check_batch()
        self.assertTrue(result["eligible_for_manual_acceptance_review"])
        self.assertTrue(result["do_not_enable_rollout"])
        self.assertEqual(result["unit_outcomes"], {"candidate": 60})
        self.assertEqual(sign_p(0, 0), 1.0)
        self.assertAlmostEqual(sign_p(3, 0), 0.125)

    def test_fails_control_and_cohort_despite_overall_preference(self):
        result = self.check_batch(cohort_condition=True, controls_fail=True)
        self.assertFalse(result["eligible_for_manual_acceptance_review"])
        self.assertIn("cohort_prefers_baseline:topic-led", result["blocks"])
        self.assertIn("inconsistent_identical_order_controls", result["blocks"])

    def test_natural_agreement_stays_in_denominator(self):
        result = self.check_batch(natural_agreement=True)
        self.assertEqual(result["unit_outcomes"], {"candidate": 55, "no_clear_preference": 5})
        self.assertAlmostEqual(result["candidate_unit_win_share"], 55 / 60)

    def test_pipeline_fixtures_cannot_be_used_for_acceptance(self):
        packet, key, roster, _ = examples(diagnostic=True)
        with self.assertRaisesRegex(ValueError, "diagnostic lab fixtures"):
            create_plan(packet, key, roster, digest(key))

    def test_repeated_cases_cannot_fake_independence(self):
        packet, key, roster, _ = examples(shrink=True)
        with self.assertRaises(ValueError):
            create_plan(packet, key, roster, digest(key))

    def test_cannot_choose_responders_or_modify_plan_afterwards(self):
        packet, key, roster, responses = examples()
        plan = encode(create_plan(packet, key, roster, digest(key)))
        with self.assertRaises(ValueError):
            assess(packet, key, plan, responses[:-1], digest(plan))
        with self.assertRaises(ValueError):
            assess(packet, key, plan+b" ", responses, digest(plan))


if __name__ == "__main__":
    unittest.main()
