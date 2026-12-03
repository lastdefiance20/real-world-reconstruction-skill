"""Exercise the camera checker with independently recorded panorama parameters."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "skills/real-world-reconstruction"


class ReferenceCameraTest(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOT / "assets/capture-example.json").read_text())
        self.row = self.rows[0]
        self.row["reference"] = {
            "xz_m": [4, 8], "eye_above_surface_m": 2,
            "heading_deg": 0, "pitch_deg": math.degrees(math.atan(.1)),
            "horizontal_fov_deg": math.degrees(2 * math.atan(1.6 * math.tan(math.radians(55) / 2))),
            "viewport_px": [640, 400],
        }

    def run_check(self, expected):
        with tempfile.TemporaryDirectory() as tmp:
            filename = Path(tmp) / "captures.json"
            filename.write_text(json.dumps(self.rows))
            proc = subprocess.run([sys.executable, str(ROOT / "scripts/check_captures.py"), str(filename)],
                                  capture_output=True, text=True)
        self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
        return proc.stderr

    def test_same_reference_after_grade_change(self):
        self.run_check(0)

    def test_two_cameras_pointing_the_same_wrong_way(self):
        for frame in ["before", "after"]:
            self.row[frame]["look_at_m"][2] = 18
        result = self.run_check(1)
        self.assertIn("before vs reference", result)
        self.assertIn("after vs reference", result)

    def test_east_heading_and_wraparound(self):
        for frame in ["before", "after"]:
            self.row[frame]["look_at_m"][0] = 14
            self.row[frame]["look_at_m"][2] = 8
        self.row["reference"]["heading_deg"] = -270
        self.run_check(0)

    def test_mismatched_crop_and_height(self):
        self.row["reference"].update(viewport_px=[400, 400], eye_above_surface_m=3)
        result = self.run_check(1)
        self.assertIn("aspect", result)
        self.assertIn("height", result)

    def test_matching_pair_with_wrong_horizontal_fov_or_origin(self):
        self.row["reference"].update(horizontal_fov_deg=55, xz_m=[4.5, 8])
        result = self.run_check(1)
        self.assertIn("vertical FOV", result)
        self.assertIn("horizontal metres", result)

    def test_legacy_ledger(self):
        del self.row["reference"]
        self.run_check(0)
