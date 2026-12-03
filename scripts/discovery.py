"""Read-only public scientific data; no credentials or model-generated claims."""
import hashlib
import json
import sqlite3
import time
import urllib.parse
import urllib.request
from pathlib import Path
from threading import Lock

BASE = {
    "ensembl": "https://rest.ensembl.org",
    "uniprot": "https://rest.uniprot.org",
    "europe_pmc": "https://www.ebi.ac.uk/europepmc/webservices/rest",
    "open_targets": "https://api.platform.opentargets.org/api/v4/graphql",
}
LOCK = Lock()


class Discovery:
    def __init__(self, cache="data/discovery.sqlite", ttl=86400):
        self.cache = Path(cache)
        self.cache.parent.mkdir(parents=True, exist_ok=True)
        self.ttl = ttl

    def request(self, source, path="", params=None, payload=None):
        url = BASE[source] + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        body = json.dumps(payload, sort_keys=True).encode() if payload else None
        key = hashlib.sha256(url.encode() + (body or b"")).hexdigest()
        with LOCK, sqlite3.connect(self.cache) as db:
            db.execute("CREATE TABLE IF NOT EXISTS responses (key TEXT PRIMARY KEY, fetched REAL, body TEXT)")
            row = db.execute("SELECT fetched, body FROM responses WHERE key=?", (key,)).fetchone()
            cached = bool(row and time.time() - row[0] < self.ttl)
            if cached:
                fetched, raw = row
            else:
                req = urllib.request.Request(url, data=body, headers={
                    "Accept": "application/json", "Content-Type": "application/json",
                    "User-Agent": "OpenBiology/0.1 research client"})
                with urllib.request.urlopen(req, timeout=25) as response:
                    raw = response.read(5_000_001)
                if len(raw) > 5_000_000:
                    raise ValueError("Response exceeds size limit")
                raw = raw.decode()
                parsed = json.loads(raw)
                if isinstance(parsed, dict) and parsed.get("errors"):
                    raise ValueError("Source returned errors")
                fetched = time.time()
                db.execute("INSERT OR REPLACE INTO responses VALUES (?,?,?)", (key, fetched, raw))
                time.sleep(0.25)
        return {"source": source, "url": url, "request": payload,
                "retrieved_at": fetched, "cached": cached, "data": json.loads(raw)}

    def gene(self, symbol):
        return self.request("ensembl", "/lookup/symbol/homo_sapiens/" + urllib.parse.quote(symbol, safe=""))

    def protein(self, symbol):
        return self.request("uniprot", "/uniprotkb/search", {
            "query": "gene_exact:" + symbol + " AND organism_id:9606 AND reviewed:true",
            "format": "json", "size": 5})

    def literature(self, query):
        return self.request("europe_pmc", "/search", {"query": query, "format": "json", "pageSize": 10})

    def disease_targets(self, disease_id):
        query = """query($id: String!) {
          disease(efoId: $id) { id name associatedTargets(page: {index: 0, size: 25}) {
            rows { score target { id approvedSymbol } }
          } }
        }"""
        return self.request("open_targets", payload={"query": query, "variables": {"id": disease_id}})
