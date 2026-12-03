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


try:
    import bridgerna  # noqa: F401
    HAS_BRIDGERNA = True
except ImportError:
    HAS_BRIDGERNA = False


@unittest.skipUnless(HAS_BRIDGERNA, "requires pinned nasa-bridgerna package")
class AlignTests(unittest.TestCase):
    def frame(self, ids):
        import pandas as pd
        return pd.DataFrame({"TCGA-AA-0001-01A": [float(i + 1) for i in range(len(ids))]}, index=ids)

    def test_gencode_ids_map_to_nasa_vocabulary(self):
        import numpy as np
        from prepare_cohort import align_tpm
        # KRAS plus the two GENCODE v36 IDs that NASA's table maps to SNORA50A,
        # which is outside the vocabulary and previously blocked alignment.
        x, audit = align_tpm(self.frame(["ENSG00000133703.13", "ENSG00000206952.1", "ENSG00000281910.1"]))
        genes = audit["gene_ids"]
        self.assertEqual(x.shape, (1, 15165))
        self.assertAlmostEqual(float(x[0, genes.index("KRAS")]), float(np.log1p(1.0)), places=6)
        self.assertEqual(audit["matched_canonical_genes"], 1)
        self.assertEqual(audit["dropped_non_vocabulary_rows"], 2)

    def test_rejects_par_y_and_version_duplicates(self):
        from prepare_cohort import align_tpm
        with self.assertRaisesRegex(ValueError, "PAR_Y"):
            align_tpm(self.frame(["ENSG00000133703.13", "ENSG00000002586.20_PAR_Y"]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            align_tpm(self.frame(["ENSG00000133703.13", "ENSG00000133703.12"]))
