import json
from pathlib import Path
import tempfile
import unittest

from build_updates_blind_review import digest, encode, make_offline_ballot, make_review, score_review, write_bundle


def fixture(*, controls=False, identical=False, diagnostic=False):
    items = ["private_post_one", "private_post_two", "unused_post"]
    material = encode({"request_id": "private_request", "cohort": "new-reader",
                       "intent": "Find book posts with a clear practical takeaway.",
                       "source_class": "fictional-review", "is_control": controls, "fixture_only": diagnostic,
                       "cards": {i: {"text": text, "attribution": "Fictional lab material"}
                                 for i, text in zip(items, ["Book idea", "Review notes", "Unused"])}})
    def arm(name, ranking):
        return {"rankVersion": name, "candidates": items, "ranking": ranking}
    capture = encode({"request_id": "private_request", "pair": {"schema": "updates-cue-review-pair-v1",
                       "baseline": arm("hybrid-v5", items[:2]),
                       "candidate": arm("experimental-secret", (items[:2] if controls or identical else items[:2][::-1]))}})
    return material, capture


class BlindReviewTest(unittest.TestCase):
    def test_packet_blinding_and_balanced_key(self):
        packet, key, template = make_review(*fixture())
        content = json.loads(packet)["cases"][0]
        for value in (b"private_request", b"private_post", b"unused_post", b"experimental-secret", b"hybrid-v5", b"Unused"):
            self.assertNotIn(value, packet)
        self.assertEqual(set(content["A"]), set(content["B"]))
        self.assertNotEqual(content["A"], content["B"])
        self.assertEqual(set(key["cases"][content["case"]][side] for side in ("A", "B")), {"baseline", "candidate"})
        self.assertEqual(template["choices"], {content["case"]: None})

    def test_replay_source_is_consistent_and_private(self):
        material, capture = fixture()
        pinned = json.loads(capture)
        revision = "a"*40
        pinned["pair"]["sourceCommit"] = revision
        packet, key, _ = make_review(material, encode(pinned))
        self.assertEqual(key["source_commit"], revision)
        self.assertNotIn(revision.encode(), packet)
        other_material = dict(json.loads(material), request_id="second")
        other_capture = dict(json.loads(capture), request_id="second")
        for variant in (None, "b"*40, "invalid"):
            with self.subTest(variant=variant), self.assertRaises(ValueError):
                other_capture["pair"].pop("sourceCommit", None)
                if variant is not None:
                    other_capture["pair"]["sourceCommit"] = variant
                make_review(material + encode(other_material), encode(pinned) + encode(other_capture))

    def test_candidate_side_balanced_over_changed_pairs_by_cohort_and_total(self):
        material, captures = [], []
        cohorts = ("new-reader", "topic-led", "mixed-interests", "following-heavy", "sparse-topic")
        for index, (cohort, count) in enumerate(zip(cohorts, (15, 13, 11, 10, 11))):
            for number in range(count):
                req = f"case-{index}-{number}"
                m, c = fixture()
                material.append(encode(dict(json.loads(m), request_id=req, cohort=cohort)))
                captures.append(encode(dict(json.loads(c), request_id=req)))
        packet, key, _ = make_review(b"".join(material), b"".join(captures))
        sides = [sum(row["A"] == "candidate" for row in key["cases"].values() if row["cohort"] == cohort)
                 for cohort in cohorts]
        for position, count in zip(sides, (15, 13, 11, 10, 11)):
            self.assertLessEqual(abs(position - (count - position)), 1)
        self.assertEqual(sum(sides), 30)
        self.assertNotIn(b"cohort", packet)

    def test_fixture_only_label_stays_in_custodian_key(self):
        packet, key, _ = make_review(*fixture(diagnostic=True))
        self.assertNotIn(b"fixture_only", packet)
        self.assertTrue(next(iter(key["cases"].values()))["fixture_only"])

    def test_scoring(self):
        for control in (False, True):
            packet, key, template = make_review(*fixture(controls=control))
            case, sides = next(iter(key["cases"].items()))
            selected = next(side for side in ("A", "B") if sides[side] == "candidate")
            row = encode(dict(template, reviewer_code="assigned_editor", choices={case: selected}))
            raw_key = encode(key)
            report = score_review(packet, raw_key, digest(raw_key), [row])
            self.assertTrue(report["diagnostic_only"])
            if control:
                self.assertEqual(report["votes"], {})
                self.assertEqual(report["control_disagreements"], 1)
            else:
                self.assertEqual(report["votes"], {"candidate": 1})
                self.assertEqual(report["case_leads_excluding_controls"], {"candidate": 1})
            with self.assertRaises(ValueError):
                score_review(packet, raw_key, digest(raw_key), [row, row])
            with self.assertRaises(ValueError):
                score_review(packet + b" ", raw_key, digest(raw_key), [row])
            with self.assertRaises(ValueError):
                score_review(packet, raw_key + b" ", digest(raw_key), [row])
            with self.assertRaises(ValueError):
                score_review(packet, raw_key, digest(raw_key), [encode(dict(template, reviewer_code="assigned_editor"))])

    def test_natural_agreement_is_neutral_not_control(self):
        packet, key, template = make_review(*fixture(identical=True))
        case = next(iter(key["cases"]))
        raw_key = encode(key)
        report = score_review(packet, raw_key, digest(raw_key), [
            encode(dict(template, reviewer_code="assigned_editor", choices={case: "A"}))])
        self.assertEqual(report["identical_order_controls"], 0)
        self.assertEqual(report["votes"], {"tie": 1})
        self.assertEqual(report["case_leads_excluding_controls"], {"no_clear_preference": 1})

    def test_offline_ballot_does_not_embed_answer_key_or_interpret_post_markup(self):
        packet, key, _ = make_review(*fixture())
        decoded = json.loads(packet)
        next(iter(decoded["cases"][0]["cards"].values()))["text"] = "</script><img src=x onerror=alert(1)>"
        packet = encode(decoded)
        html = make_offline_ballot(packet)
        self.assertNotIn(b"<img src", html)
        payload = html.split(b'id="review-data">', 1)[1].split(b"</script>", 1)[0]
        self.assertEqual(json.loads(payload), {"packet": decoded, "packet_sha256": digest(packet)})
        self.assertNotIn(b"experimental-secret", html)
        self.assertNotIn(key["capture_sha256"].encode(), html)
        self.assertIn(b"default-src 'none'", html)

    def test_output_restricts_key_and_refuses_overwrite(self):
        packet, key, template = make_review(*fixture())
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "bundle"
            write_bundle(root, packet, key, template)
            self.assertEqual((root / "custodian/key.json").stat().st_mode & 0o777, 0o600)
            self.assertEqual((root / "reviewer/packet.json").read_bytes(), packet)
            self.assertFalse((root / "reviewer/key.json").exists())
            self.assertEqual((root / "reviewer/open-ballot.html").read_bytes(), make_offline_ballot(packet))
            self.assertEqual((root / "reviewer/open-ballot.html").stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                write_bundle(root, packet, key, template)


if __name__ == "__main__":
    unittest.main()
