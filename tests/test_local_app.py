import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from fastapi.testclient import TestClient
from local_app import app


class AppTests(unittest.TestCase):
    def test_health_and_dashboard(self):
        with TestClient(app) as client:
            self.assertEqual(client.get("/health").json()["research_only"], True)
            self.assertIn("OpenBiology", client.get("/").text)
            self.assertEqual(client.post("/embed", json={"log1p_tpm": [1]}).status_code, 422)
