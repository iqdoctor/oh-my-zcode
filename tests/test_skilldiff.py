import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "tools/skilldiff.py"


class SkillDiffSelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.a = self.root / "a"
        self.b = self.root / "b"
        for root in (self.a, self.b):
            (root / "skills" / "alpha").mkdir(parents=True)
            (root / "agents").mkdir()
        (self.a / "skills/alpha/SKILL.md").write_text("same\n", encoding="utf-8")
        (self.b / "skills/alpha/SKILL.md").write_text("same\n", encoding="utf-8")
        (self.a / "agents/one.md").write_text("before\n", encoding="utf-8")
        (self.b / "agents/one.md").write_text("after\n", encoding="utf-8")
        (self.a / "agents/two.md").write_text("left\n", encoding="utf-8")
        (self.b / "agents/two.md").write_text("right\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def run_diff(self, *args):
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), str(self.a), str(self.b), *args],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_repeated_include_selects_requested_files(self):
        result = self.run_diff("--include", "agents/one.md", "--include", "skills/alpha", "--json")
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["matched"], ["agents/one.md", "skills/alpha"])
        self.assertEqual(list(report["essential_diffs"]), ["agents/one.md"])

    def test_include_accepts_skill_file_path_alias(self):
        result = self.run_diff("--include", "skills/alpha/SKILL.md", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["matched"], ["skills/alpha"])

    def test_swapping_catalogs_swaps_diff_sides(self):
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), str(self.b), str(self.a),
             "--include", "agents/one.md", "--json"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        diff = json.loads(result.stdout)["essential_diffs"]["agents/one.md"]["shown"][0]
        self.assertIn("after", diff["a_excerpt"][0])
        self.assertIn("before", diff["b_excerpt"][0])

    def test_exclude_removes_matching_files_after_include(self):
        result = self.run_diff("--include", "agents/*", "--exclude", "agents/two.md", "--json")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout)["matched"], ["agents/one.md"])

    def test_unmatched_include_is_an_error(self):
        result = self.run_diff("--include", "missing.md")
        self.assertEqual(result.returncode, 2)
        self.assertIn("did not match", result.stderr)

    def test_filters_that_select_nothing_are_an_error(self):
        result = self.run_diff("--exclude", "agents/*", "--exclude", "skills/*")
        self.assertEqual(result.returncode, 2)
        self.assertIn("selected no Markdown files", result.stderr)


if __name__ == "__main__":
    unittest.main()
