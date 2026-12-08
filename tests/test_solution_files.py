import json
import tempfile
import unittest
from pathlib import Path
from src.loader import load_instance
from src.solutions import check_file, instance_info, save_solution


class ReplayTests(unittest.TestCase):
    def test_round_trip_and_tampering(self):
        inst = load_instance("data/example.txt")
        info = instance_info("data/example.txt")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "solution.json"
            save_solution(path, inst, info, [1, 5, 3, 2, 6], 62, method="ils", seed=0, seconds=1)
            self.assertEqual(check_file(inst, info, path), 62)
            original = json.loads(path.read_text(encoding="utf-8"))
            for change in ({"cost": 61}, {"sha256": "wrong"}, {"nodes": []}, {"arc_ids": [-1]}):
                with self.subTest(change=change):
                    path.write_text(json.dumps({**original, **change}), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        check_file(inst, info, path)
