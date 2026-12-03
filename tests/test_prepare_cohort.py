import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from prepare_cohort import select_samples


class CohortTests(unittest.TestCase):
    def test_unknown_excluded(self):
        rows = [dict(sample_id=f"TCGA-AA-{i:04d}-01A", mutation_status="mutant" if i%2 else "wild_type",
                     coverage_reviewed="yes", histology_reviewed="yes", label_source="fixture",
                     split="train" if i<2 else "test") for i in range(5)]
        rows[4]["mutation_status"] = "unknown"
        selected, excluded = select_samples(rows)
        self.assertEqual(len(selected), 4)
        self.assertEqual(excluded, [rows[4]["sample_id"]])
        rows[2]["sample_id"] = "TCGA-AA-0000-01B"
        with self.assertRaisesRegex(ValueError, "leakage"):
            select_samples(rows)
