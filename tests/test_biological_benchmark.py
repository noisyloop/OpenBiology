import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from biological_benchmark import validate_manifest


class BiologicalBenchmarkTests(unittest.TestCase):
    def test_split_and_leakage(self):
        rows = [dict(sample_id=str(i), group_id=str(i), label=str(i % 2),
                     split="train" if i < 2 else "test") for i in range(4)]
        self.assertEqual(validate_manifest(rows, ["0", "1", "2", "3"]),
                         ([0, 1], [2, 3], [0, 1, 0, 1]))
        rows[2]["group_id"] = "0"
        with self.assertRaisesRegex(ValueError, "leakage"):
            validate_manifest(rows, ["0", "1", "2", "3"])
    def test_missing_class(self):
        rows = [dict(sample_id=str(i), group_id=str(i), label="0",
                     split="train" if i < 2 else "test") for i in range(4)]
        with self.assertRaisesRegex(ValueError, "Both classes"):
            validate_manifest(rows, ["0", "1", "2", "3"])
