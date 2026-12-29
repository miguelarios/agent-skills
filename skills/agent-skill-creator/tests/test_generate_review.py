import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


def run_dir(ws: Path, *parts: str) -> Path:
    outputs = ws.joinpath(*parts, "outputs")
    outputs.mkdir(parents=True)
    return outputs


class ViewerTests(unittest.TestCase):
    def build(self, ws: Path) -> str:
        page = ws.parent / "review.html"
        r = subprocess.run([sys.executable, str(ROOT / "eval-viewer" / "generate_review.py"), str(ws),
                            "--static", str(page)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return next(line for line in page.read_text(encoding="utf-8").splitlines() if "EMBEDDED_DATA = " in line)

    def test_script_tag_nested_file_and_prompt_above_run_folder(self):
        with tempfile.TemporaryDirectory() as d:
            ws = Path(d) / "ws"
            out = run_dir(ws, "eval-a", "with_skill", "run-1")
            (out / "page.md").write_text("<script>1</script>")
            (out / "sub").mkdir()
            (out / "sub" / "deep.txt").write_text("hi")
            (ws / "eval-a" / "eval_metadata.json").write_text(json.dumps({"eval_id": 1, "prompt": "do the thing"}))
            data = self.build(ws)
            self.assertNotIn("</script>", data)
            self.assertIn("sub/deep.txt", data)
            self.assertIn("do the thing", data)

    def test_named_and_missing_eval_ids_sort_together(self):
        with tempfile.TemporaryDirectory() as d:
            ws = Path(d) / "ws"
            for name, meta in (("a", {"eval_id": "alpha"}), ("b", {"eval_id": 2}), ("c", {})):
                (run_dir(ws, name, "with_skill") / "x.txt").write_text("x")
                (ws / name / "eval_metadata.json").write_text(json.dumps({"prompt": "p", **meta}))
            self.build(ws)


class TokenTests(unittest.TestCase):
    def test_character_count_is_not_reported_as_tokens(self):
        with tempfile.TemporaryDirectory() as d:
            run = Path(d) / "eval-a" / "with_skill"
            run.mkdir(parents=True)
            (run / "grading.json").write_text(json.dumps(
                {"summary": {"pass_rate": 1.0, "passed": 1, "failed": 0, "total": 1},
                 "expectations": [], "execution_metrics": {"output_chars": 9999}}))
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "aggregate_benchmark.py"), d],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            bench = json.loads((Path(d) / "benchmark.json").read_text())
            self.assertIsNone(bench["runs"][0]["result"]["tokens"])


if __name__ == "__main__":
    unittest.main()
