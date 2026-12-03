import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plan_cohort import choose_pilot, link, summarize


def sample(sid, sample_type, tissue):
    return {"submitter_id": sid, "sample_type": sample_type, "tissue_type": tissue}


def hit(fid, case, samples, workflow, size):
    # Shape follows GDC files API hits (Data Release 46.0, TCGA-PAAD).
    return {"file_id": fid, "file_name": fid + ".dat", "file_size": size,
            "analysis": {"workflow_type": workflow},
            "cases": [{"case_id": case + "-uuid", "submitter_id": case, "samples": samples}],
            "associated_entities": [{"entity_type": "aliquot", "entity_submitter_id": s["submitter_id"] + "-01D",
                                     "entity_id": s["submitter_id"] + "-uuid"} for s in samples]}


def expression(fid, sid, sample_type="Primary Tumor", tissue="Tumor", workflow="STAR - Counts"):
    return hit(fid, sid[:12], [sample(sid, sample_type, tissue)], workflow, 4_000_000)


def mutation(fid, sid, normal="Blood Derived Normal", sample_type="Primary Tumor"):
    # Real masked somatic mutation files list both tumor and matched normal samples.
    samples = [sample(sid[:12] + "-10A", normal, "Normal"), sample(sid, sample_type, "Tumor")]
    return hit(fid, sid[:12], samples, "Aliquot Ensemble Somatic Variant Merging and Masking", 20_000)


def write(root, expressions, mutations):
    for name, hits in (("expression", expressions), ("mutation", mutations)):
        (root / (name + ".json")).write_text(json.dumps({"data": {"hits": hits}}))


class PlanTests(unittest.TestCase):
    def run_link(self, expressions, mutations):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root, expressions, mutations)
            files, links, excluded = link(root)
            return files, {r["tumor_sample"]: r for r in links}, excluded, summarize(links, excluded, root / "none")

    def test_tumor_normal_mutation_files_match_by_tumor_sample(self):
        # Regression for runs 47179092038/47179432440: two-sample MAFs were discarded.
        _, links, excluded, _ = self.run_link([expression("e1", "TCGA-AA-0001-01A")],
                                              [mutation("m1", "TCGA-AA-0001-01A")])
        self.assertEqual(links["TCGA-AA-0001-01A"]["status"], "matched")
        self.assertEqual(links["TCGA-AA-0001-01A"]["normal_sample_type"], "Blood Derived Normal")
        self.assertEqual(excluded, [])
        self.assertEqual(choose_pilot(list(links.values()))["tumor_sample"], "TCGA-AA-0001-01A")

    def test_unmatched_normal_and_ambiguous(self):
        files, links, excluded, summary = self.run_link(
            [expression("e1", "TCGA-AA-0001-01A"), expression("e2", "TCGA-AA-0002-01A"),
             expression("e3", "TCGA-AA-0002-01A"), expression("e4", "TCGA-AA-0003-11A", "Solid Tissue Normal", "Normal"),
             expression("e5", "TCGA-AA-0004-01A", workflow="Other")],
            [mutation("m2", "TCGA-AA-0002-01A"), mutation("m5", "TCGA-AA-0005-01A")])
        self.assertEqual(links["TCGA-AA-0001-01A"]["status"], "expression_only")
        self.assertEqual(links["TCGA-AA-0002-01A"]["status"], "ambiguous_multiple_files")
        self.assertEqual(links["TCGA-AA-0005-01A"]["status"], "mutation_only")
        self.assertEqual({r["file_id"] for r in excluded}, {"e4", "e5"})
        self.assertEqual(len(files), 7)
        self.assertEqual(summary["status_counts"]["matched"], 0)
        self.assertIsNone(choose_pilot(list(links.values())))

    def test_different_tumor_samples_in_case_are_not_linked(self):
        _, links, _, summary = self.run_link([expression("e1", "TCGA-AA-0001-01A")],
                                             [mutation("m1", "TCGA-AA-0001-06A", sample_type="Metastatic")])
        self.assertEqual(links["TCGA-AA-0001-01A"]["status"], "expression_only")
        self.assertEqual(links["TCGA-AA-0001-06A"]["status"], "mutation_only")
        self.assertEqual(links["TCGA-AA-0001-01A"]["other_tumor_samples_in_case"], "TCGA-AA-0001-06A")
        self.assertEqual(summary["cases_with_multiple_tumor_samples"], ["TCGA-AA-0001"])

    def test_pilot_requires_primary_tumor_and_budget(self):
        _, links, _, _ = self.run_link(
            [expression("e1", "TCGA-AA-0001-06A", "Metastatic"), expression("e2", "TCGA-AA-0002-01A")],
            [mutation("m1", "TCGA-AA-0001-06A", sample_type="Metastatic"), mutation("m2", "TCGA-AA-0002-01A")])
        rows = list(links.values())
        self.assertEqual(choose_pilot(rows)["tumor_sample"], "TCGA-AA-0002-01A")
        self.assertIsNone(choose_pilot(rows, budget=1_000_000))

    def test_missing_sample_type_fails_clearly(self):
        row = expression("e1", "TCGA-AA-0001-01A")
        del row["cases"][0]["samples"][0]["sample_type"]
        with self.assertRaisesRegex(ValueError, "rerun acquire_cohort"):
            self.run_link([row], [])
