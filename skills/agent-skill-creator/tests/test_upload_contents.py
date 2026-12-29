import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPTS = Path(__file__).parents[1] / "scripts"
FM = "---\nname: demo\ndescription: Demo. Use when testing.\n---\n\nBody\n"


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)], capture_output=True, text=True)


class UploadContentsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.skill = Path(self.tmp.name) / "demo"
        (self.skill / "evals").mkdir(parents=True)
        (self.skill / "SKILL.md").write_text(FM)
        (self.skill / "evals" / "evals.json").write_text("{}")

    def names(self, target):
        out = Path(self.tmp.name) / target
        r = run("package_skill.py", self.skill, out, "--target", target)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return zipfile.ZipFile(out / "demo.skill").namelist()

    def test_evals_left_out_of_uploads_only(self):
        self.assertIn("demo/evals/evals.json", self.names("default"))
        self.assertNotIn("demo/evals/evals.json", self.names("claude-ai"))

    def test_nested_skill_md_blocks_uploads(self):
        (self.skill / "assets").mkdir()
        (self.skill / "assets" / "SKILL.md").write_text(FM)
        self.assertEqual(run("quick_validate.py", self.skill).returncode, 0)
        self.assertEqual(run("quick_validate.py", self.skill, "--target", "claude-ai").returncode, 1)
        self.assertEqual(run("package_skill.py", self.skill, self.tmp.name, "--target", "claude-ai").returncode, 1)


if __name__ == "__main__":
    unittest.main()
