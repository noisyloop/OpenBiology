import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from benchmarks import run_case


class Fixture:
    def disease_targets(self, disease):
        return {"data": {"data": {"disease": {"associatedTargets": {"rows": [
            {"target": {"approvedSymbol": "KRAS"}}]}}}}}
    def gene(self, symbol):
        return {"data": {"display_name": "KRAS", "species": "homo_sapiens"}}
    def protein(self, symbol):
        return {"data": {"results": [{"genes": [{"geneName": {"value": "KRAS"}}]}]}}
    def literature(self, query):
        return {"data": {"hitCount": 1, "resultList": {"result": [{"id": "fixture"}]}}}


class BenchmarkTests(unittest.TestCase):
    def test_positive_and_negative(self):
        case = {"id": "fixture", "disease_id": "fixture", "gene": "KRAS",
                "literature_query": "fixture", "expected_targets": ["KRAS"]}
        self.assertTrue(run_case(Fixture(), case)["passed"])
        case["expected_targets"] = ["NOT_PRESENT"]
        self.assertFalse(run_case(Fixture(), case)["passed"])
