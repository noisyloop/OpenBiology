import gzip
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from inspect_payload import STAR_COLUMNS, check_maf, read_maf, read_star, write_tpm

# Layout mirrors a real GDC STAR augmented counts file (GENCODE v36), values synthetic.
STAR = ["# gene-model: GENCODE v36", "\t".join(STAR_COLUMNS),
        "N_unmapped\t\t\t1\t1\t1\t\t\t", "N_multimapping\t\t\t1\t1\t1\t\t\t",
        "N_noFeature\t\t\t1\t1\t1\t\t\t", "N_ambiguous\t\t\t1\t1\t1\t\t\t",
        "ENSG00000000003.15\tTSPAN6\tprotein_coding\t10\t5\t5\t600000.0\t1\t1",
        "ENSG00000002586.20\tCD99\tprotein_coding\t10\t5\t5\t400000.0\t1\t1",
        "ENSG00000002586.20_PAR_Y\tCD99\tprotein_coding\t0\t0\t0\t0.0000\t0\t0"]
MAF_COLUMNS = ["Hugo_Symbol", "Chromosome", "Start_Position", "Variant_Classification", "Tumor_Sample_Barcode",
               "Matched_Norm_Sample_Barcode", "Tumor_Sample_UUID", "Matched_Norm_Sample_UUID", "HGVSp_Short",
               "t_depth", "t_alt_count", "n_depth"]
MAF_ROW = ["GENE1", "chr1", "100", "Missense_Mutation", "TCGA-AA-0001-01A-11D-X-08", "TCGA-AA-0001-10A-01D-X-08",
           "tumor-uuid", "normal-uuid", "p.X1Y", "50", "10", "40"]
ENTITIES = {"associated_entities": [
    {"entity_type": "aliquot", "entity_id": "tumor-uuid", "entity_submitter_id": "TCGA-AA-0001-01A-11D-X-08"},
    {"entity_type": "aliquot", "entity_id": "normal-uuid", "entity_submitter_id": "TCGA-AA-0001-10A-01D-X-08"}]}


class PayloadTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def star(self, lines):
        path = self.root / "star.tsv"
        path.write_text("\n".join(lines) + "\n")
        return path

    def maf(self, rows, tumor="tumor-uuid"):
        path = self.root / "x.maf.gz"
        with gzip.open(path, "wt") as f:
            f.write(f"#version gdc-1.0.0\n#normal.aliquot normal-uuid\n#tumor.aliquot {tumor}\n")
            f.write("\t".join(MAF_COLUMNS) + "\n")
            for row in rows:
                f.write("\t".join(row) + "\n")
        return path

    def test_star_excludes_summary_and_par_y(self):
        report, tpm = read_star(self.star(STAR))
        self.assertEqual(tpm, {"ENSG00000000003": 600000.0, "ENSG00000002586": 400000.0})
        self.assertEqual(report["par_y_rows_excluded"], 1)
        self.assertEqual(report["gene_model"], "GENCODE v36")
        self.assertEqual(report["tpm_sum"], 1_000_000)

    def test_star_rejects_bad_inputs(self):
        for lines in (STAR[1:], STAR[:2] + STAR[3:], STAR + [STAR[6].replace("600000.0", "-1")],
                      STAR + [STAR[6]], STAR + [STAR[6].replace("ENSG00000000003.15", "chr1:1")]):
            with self.assertRaises(ValueError):
                read_star(self.star(lines))

    def test_maf_consistent_with_metadata(self):
        report = read_maf(self.maf([MAF_ROW, MAF_ROW]))
        self.assertEqual(report["records"], 2)
        self.assertEqual(check_maf(report, ENTITIES), [])
        self.assertIn("not wild type", report["mutation_labels"])

    def test_empty_maf_is_not_labelled(self):
        report = read_maf(self.maf([]))
        self.assertEqual(report["records"], 0)
        self.assertEqual(check_maf(report, ENTITIES), [])

    def test_maf_aliquot_mismatch_detected(self):
        self.assertTrue(check_maf(read_maf(self.maf([MAF_ROW], tumor="other")), ENTITIES))
        other = MAF_ROW[:4] + ["TCGA-AA-0002-01A-11D-X-08"] + MAF_ROW[5:]
        self.assertTrue(check_maf(read_maf(self.maf([MAF_ROW, other])), ENTITIES))

    def test_maf_missing_columns(self):
        path = self.root / "bad.maf.gz"
        with gzip.open(path, "wt") as f:
            f.write("#version gdc-1.0.0\nHugo_Symbol\tChromosome\n")
        with self.assertRaisesRegex(ValueError, "lacks columns"):
            read_maf(path)

    def test_tpm_export_shared_genes(self):
        out = self.root / "tpm.tsv"
        result = write_tpm({"S2": {"G1": 1.0, "G2": 2.0}, "S1": {"G1": 3.0}}, out)
        self.assertEqual(out.read_text(), "gene_id\tS1\tS2\nG1\t3.0\t1.0\n")
        self.assertEqual(result["genes"], 1)
