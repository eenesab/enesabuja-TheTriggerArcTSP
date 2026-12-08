import tempfile
import unittest
from pathlib import Path
from src.runfiles import new_run, require_instances, write_rows


class SafeOutputTests(unittest.TestCase):
    def test_missing_inputs_and_failed_runs_preserve_history(self):
        with tempfile.TemporaryDirectory() as directory:
            import os
            previous = os.getcwd()
            try:
                os.chdir(directory)
                archived = Path("results/experiments.csv")
                archived.parent.mkdir()
                archived.write_bytes(b"historical results")
                with self.assertRaises(SystemExit):
                    require_instances(["grf101"])
                with self.assertRaises(SystemExit):
                    with new_run("experiments") as outdir:
                        write_rows(outdir / "experiments.csv", [])
                self.assertEqual(archived.read_bytes(), b"historical results")
                self.assertEqual(list(Path("runs").iterdir()), [])
            finally:
                os.chdir(previous)
