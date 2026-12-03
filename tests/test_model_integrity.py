import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import download_model as model


class IntegrityTests(unittest.TestCase):
    def test_valid_and_corrupted_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            entries = []
            for name in model.REQUIRED[:-1]:
                data = name.encode()
                (root / name).write_bytes(data)
                entries.append({"file": name, "bytes": len(data),
                                "sha256": hashlib.sha256(data).hexdigest()})
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"files": entries}))
            with patch.object(model, "MANIFEST_SHA256", model.digest(manifest)):
                self.assertEqual(model.verify_bundle(root), len(entries))
                (root / "model.pt").write_bytes(b"corrupted")
                with self.assertRaises(ValueError):
                    model.verify_bundle(root)
            with self.assertRaises(ValueError):
                model.verify_bundle(root)


if __name__ == "__main__":
    unittest.main()
