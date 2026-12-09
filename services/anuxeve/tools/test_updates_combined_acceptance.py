"""Synthetic acceptance-control tests. No fixture represents a real staging run."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from build_updates_blind_review import COHORTS, digest, encode
from test_updates_blind_review_prereg import examples
from updates_blind_review_prereg import create_plan
from updates_combined_acceptance import BASELINE, CANDIDATE, evaluate

NOW = datetime(2026, 12, 9, tzinfo=timezone.utc)
ARTIFACT = b"synthetic binary for control tests only"


def inputs(fixture=False, now=NOW):
    packet, old_key, roster, responses = examples(diagnostic=fixture)
    key = encode(dict(json.loads(old_key), versions=[BASELINE, CANDIDATE], source_commit="b"*40))
    plan = encode(create_plan(packet, key, roster, digest(key)))
    anchor = {"source_commit": "b"*40, "artifact_sha256": digest(ARTIFACT), "environment": "synthetic-control",
              "baseline": BASELINE, "candidate": CANDIDATE}
    fmt = lambda dt: dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    windows = []
    for n in range(3):
        start=now-timedelta(hours=5-n)
        windows.append({"start":fmt(start),"end":fmt(start+timedelta(minutes=30)), "cohorts":{
            c:{"attempts":120,"unfinished":0,"shadow_p95_ms":60,"baseline_p95_ms":75,
               "sampled_baseline_p95_ms":79,"forbidden_candidates":0,"candidate_writes":0,
               "served_order_changes":0} for c in COHORTS}})
    staging={"schema":"updates-combined-staging-v1", "origin":"approved-staging", **anchor, "windows":windows,
             "rollback":{"disabled_candidate":True,"baseline_stayed_served":True,
                         "existing_pages_stayed_baseline":True,"opt_out_rejected_comparison":True}}
    binding={"schema":"updates-combined-review-binding-v1", **anchor, "plan_sha256":digest(plan),
             "staging_sha256":digest(encode(staging))}
    return binding, staging, packet, key, plan, responses


class TestCombinedAcceptance(unittest.TestCase):
    def check(self, raw, *, rebind_stage=False, artifact=ARTIFACT):
        binding, stage, packet, key, plan, responses=raw
        if rebind_stage:
            binding=dict(binding,staging_sha256=digest(encode(stage)))
        binding_raw=encode(binding)
        return evaluate(binding_raw,digest(binding_raw),digest(artifact),encode(stage),packet,key,plan,responses,NOW)

    def test_all_controls_yield_manual_review_never_permission(self):
        s=self.check(inputs())
        self.assertEqual(s["status"],"eligible_for_manual_review")
        self.assertTrue(s["do_not_enable_rollout"])
        self.assertEqual(s["staging_attempts"],1800)

    def test_mismatched_binary_and_stage_digest(self):
        with self.assertRaisesRegex(ValueError,"different binary"):
            self.check(inputs(),artifact=b"different binary")
        changed=inputs()
        changed[1]["windows"][0]["cohorts"]["new-reader"]["attempts"]+=1
        with self.assertRaisesRegex(ValueError,"staging digest mismatch"):
            self.check(changed)

    def test_missing_or_old_replay_commit_blocks_even_with_rebound_plan(self):
        binding, stage, packet, original, _, responses = inputs()
        for revision in (None, "a"*40):
            with self.subTest(revision=revision):
                key = json.loads(original)
                if revision:
                    key["source_commit"] = revision
                else:
                    del key["source_commit"]
                key_raw = encode(key)
                roster = [json.loads(ballot)["reviewer_code"] for ballot in responses]
                plan = encode(create_plan(packet, key_raw, roster, digest(key_raw)))
                record = encode(dict(binding, plan_sha256=digest(plan)))
                with self.assertRaisesRegex(ValueError, "reviewed source commit"):
                    evaluate(record, digest(record), digest(ARTIFACT), encode(stage),
                             packet, key_raw, plan, responses, NOW)

    def test_wrong_binding_digest(self):
        binding,stage,p,k,plan,resp=inputs()
        with self.assertRaisesRegex(ValueError,"binding digest mismatch"):
            evaluate(encode(binding),"f"*64,digest(ARTIFACT),encode(stage),p,k,plan,resp,NOW)

    def test_cannot_replace_real_review_with_fixture_or_missing_votes(self):
        with self.assertRaisesRegex(ValueError,"diagnostic lab fixtures"):
            inputs(fixture=True)
        binding,stage,p,k,plan,resp=inputs()
        with self.assertRaisesRegex(ValueError,"assigned reviewers"):
            self.check((binding,stage,p,k,plan,resp[:-1]))

    def test_passing_stage_does_not_override_losing_blind_review(self):
        binding,stage,packet,key,plan,responses=inputs()
        control=json.loads(key)["cases"]
        losing=[]
        for raw in responses:
            row=json.loads(raw)
            row["choices"]={case:"tie" if entry["matched_control"] else "A" for case,entry in control.items()}
            losing.append(encode(row))
        result=self.check((binding,stage,packet,key,plan,losing))
        self.assertEqual(result["status"],"blocked")
        self.assertTrue(result["do_not_enable_rollout"])
        self.assertIn("blind:insufficient_candidate_unit_win_share",result["blocks"])

    def test_decisions_fail_closed_for_any_operational_regression(self):
        raw=inputs()
        cell=raw[1]["windows"][1]["cohorts"]["new-reader"]
        cell.update(attempts=99,unfinished=2,shadow_p95_ms=76,
                    sampled_baseline_p95_ms=90,forbidden_candidates=1,candidate_writes=1,served_order_changes=1)
        raw[1]["rollback"]["disabled_candidate"]=False
        result=self.check(raw,rebind_stage=True)
        self.assertEqual(result["status"],"blocked")
        self.assertEqual(len(result["blocks"]),8)
        self.assertIn("window-2:new-reader:forbidden_candidates",result["blocks"])
        self.assertTrue(result["do_not_enable_rollout"])

    def test_missing_cohort_and_duplicate_windows_cannot_pass(self):
        raw=inputs()
        del raw[1]["windows"][0]["cohorts"]["new-reader"]
        with self.assertRaisesRegex(ValueError,"cohort fields"):
            self.check(raw,rebind_stage=True)
        raw=inputs()
        raw[1]["windows"][1]=raw[1]["windows"][0]
        with self.assertRaisesRegex(ValueError,"non-overlapping"):
            self.check(raw,rebind_stage=True)

    def test_sandbox_report_cannot_substitute_for_approved_stage(self):
        raw=inputs()
        raw[1]["origin"]="disposable-sandbox"
        with self.assertRaisesRegex(ValueError,"approved staging"):
            self.check(raw,rebind_stage=True)

    def test_cli_read_only_writes_no_permit(self):
        binding,stage,p,k,plan,resp=inputs(now=datetime.now(timezone.utc))
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            paths={"binding":encode(binding),"artifact":ARTIFACT,"stage":encode(stage),"packet":p,"key":k,"plan":plan}
            for n,r in enumerate(resp):
                paths[f"reply{n}"]=r
            for name,data in paths.items():
                (root/name).write_bytes(data)
            exe=Path(__file__).with_name("updates_combined_acceptance.py").resolve()
            outcome=subprocess.run([sys.executable,str(exe),"--binding-sha256",digest(paths["binding"]),
                                    *(str(root/name) for name in paths)],capture_output=True,text=True,check=False)
            self.assertEqual(outcome.returncode,0,outcome.stderr)
            report=json.loads(outcome.stdout)
            self.assertEqual(report["status"],"eligible_for_manual_review")
            self.assertTrue(report["do_not_enable_rollout"])
            self.assertEqual(set(p.name for p in root.iterdir()),set(paths))


if __name__ == "__main__":
    unittest.main()
