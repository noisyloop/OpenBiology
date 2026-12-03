import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from download_cohort import select


class DownloadTests(unittest.TestCase):
    def test_budget_and_access(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            fid="12345678-1234-1234-1234-123456789abc"
            row={"file_id":fid,"access":"open","file_size":10,"md5sum":"a"*32}
            (root/"expression.json").write_text(json.dumps({"data":{"hits":[row]}}))
            (root/"mutation.json").write_text(json.dumps({"data":{"hits":[]}}))
            self.assertEqual(select(root,[fid],10),[row])
            with self.assertRaises(ValueError):
                select(root,[fid],9)
            with self.assertRaises(ValueError):
                select(root,[fid,fid],20)
            row["access"]="controlled"
            (root/"expression.json").write_text(json.dumps({"data":{"hits":[row]}}))
            with self.assertRaises(ValueError):
                select(root,[fid],10)
