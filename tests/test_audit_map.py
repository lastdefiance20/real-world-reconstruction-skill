"""Exercise inventory coverage, evidence reuse and the edit/recheck loop through the CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/real-world-reconstruction/scripts/audit_map.py"


class MapAuditTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.items = [{"id": "a", "kind": "building", "revision": "v1", "views": ["front", "side"]}]
        self.history = []

    def audit(self, code=1, *options):
        (self.root / "map.json").write_text(json.dumps(self.items))
        (self.root / "review.jsonl").write_text("\n".join(map(json.dumps, self.history)))
        result = subprocess.run([sys.executable, str(SCRIPT), "map.json", "--reviews", "review.jsonl",
                                 *options], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout) if code != 2 else result.stderr

    def review(self, key="a", revision="v1", status="verified"):
        row = dict(id=key, revision=revision, status=status, sources=["field-notes.md"],
                   observation="Compared the canopy at the street corner.", views={})
        for view in ["front", "side"]:
            filename = f"{key}-{revision}-{view}.png"
            (self.root / filename).write_bytes(filename.encode())
            row["views"][view] = filename
        if status == "differs":
            row["next"] = "Move the canopy to the observed corner."
        self.history.append(row)
        return row

    def test_scope_and_unseen(self):
        self.items.append(dict(id="way/1", kind="road", revision="v1"))
        self.review()
        self.assertTrue(self.audit(0, "--scope", "buildings")["complete"])
        self.assertEqual(self.audit()["counts"], {"verified": 1, "unseen": 1})

    def test_edit_must_be_reobserved(self):
        self.review(status="differs")
        self.assertEqual(self.audit()["counts"], {"differs": 1})
        self.assertTrue(self.audit(0, "--mode", "review")["complete"])
        self.items[0]["revision"] = "v2"
        self.assertEqual(self.audit()["counts"], {"stale": 1})
        last = self.review(revision="v2")
        self.assertEqual(self.audit()["counts"], {"needs_recheck": 1})
        last.update(comparison_view="side", resolution="Moved canopy and crossed the court.")
        self.assertTrue(self.audit(0)["complete"])
        last["views"]["side"] = self.history[0]["views"]["side"]
        self.assertEqual(self.audit()["counts"], {"needs_recheck": 1})

    def test_copied_before_capture_cannot_verify_an_edit(self):
        old = self.review(status="differs")
        self.items[0]["revision"] = "v2"
        new = self.review(revision="v2")
        new.update(comparison_view="front", resolution="Recaptured the revised entrance.")
        (self.root / new["views"]["front"]).write_bytes((self.root / old["views"]["front"]).read_bytes())
        self.assertEqual(self.audit()["counts"], {"needs_recheck": 1})

    def test_missing_and_blocked(self):
        row = self.review()
        (self.root / row["views"]["side"]).unlink()
        self.assertEqual(self.audit()["counts"], {"missing_evidence": 1})
        row.update(status="blocked", next="Obtain side view after construction.")
        result = self.audit(1, "--mode", "review")
        self.assertEqual(result["counts"], {"blocked": 1})
        self.assertEqual(result["blocked_reasons"], {"unspecified": 1})
        row.update(blocked_reason="date_conflict")
        self.assertEqual(self.audit()["blocked_reasons"], {"date_conflict": 1})
        self.items[0]["revision"] = "v2"
        self.assertEqual(self.audit()["blocked_reasons"], {})

    def test_facade_coverage_is_independent_of_verdict_and_revisions(self):
        self.items.extend([
            dict(self.items[0], id="b", kind="annex"), dict(self.items[0], id="c", kind="passage"),
            dict(self.items[0], id="d"), dict(self.items[0], id="road", kind="road"),
        ])
        self.review()["facade_coverage"] = "principal"
        self.review("b", status="differs")["facade_coverage"] = "partial"
        self.history.append(dict(id="c", revision="v1", status="blocked", facade_coverage="aerial_only",
                                 observation="The adjacent hall hides the shed.", next="Find a ground view."))
        self.review("road")
        self.assertEqual(self.audit()["facade_coverage"],
                         dict(principal=1, partial=1, aerial_only=1, unreported=1))
        self.review("d")  # Older review format with no coverage assessment
        self.items[0]["revision"] = "v2"
        self.assertEqual(self.audit()["facade_coverage"], dict(partial=1, aerial_only=1, unreported=2))
        self.history[-1]["facade_coverage"] = "five_game_views"
        self.assertIn("facade_coverage", self.audit(2))

    def test_court_and_pond_require_ground_views(self):
        self.items = [dict(id=k, kind=k, revision="v1") for k in ("sports_ground", "waterbody")]
        self.assertEqual(self.audit()["counts"], {"unseen": 2})
        for row, names in zip(self.items, (("approach", "sideline", "top"), ("approach", "shore", "overview"))):
            review = self.review(key=row["id"])
            for name in names:
                filename = f"{row['id']}-{name}.png"
                (self.root / filename).write_bytes(filename.encode())
                review["views"][name] = filename
        self.assertTrue(self.audit(0)["complete"])
        del self.history[1]["views"]["shore"]
        self.assertEqual(self.audit()["counts"], {"verified": 1, "missing_evidence": 1})

    def test_two_buildings_cannot_borrow_the_same_capture_set(self):
        self.items.append(dict(self.items[0], id="b"))
        first, second = self.review(), self.review("b")
        for view, file in second["views"].items():
            (self.root / file).write_bytes((self.root / first["views"][view]).read_bytes())
        self.assertEqual(self.audit()["counts"], {"reused_views": 2})

    def test_inventory_mismatch(self):
        self.review("old-id")
        self.assertEqual(self.audit()["unmatched_ids"], ["old-id"])
        self.items.append(self.items[0])
        self.assertIn("duplicate inventory ID", self.audit(2))

    def test_geojson_does_not_discard_unclassified_features(self):
        props = {"@id": "way/100", "building": "yes"}
        self.items = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": props}]}
        self.assertEqual(self.audit(1, "--revision", "v1")["by_kind"], {"building": 1})
        props["building:part"] = "yes"
        self.assertIn("building:part", self.audit(2, "--revision", "v1"))
        props["kind"] = "annex"
        self.assertEqual(self.audit(1, "--revision", "v1")["queue"][0]["id"], "way/100")


if __name__ == "__main__":
    unittest.main()
