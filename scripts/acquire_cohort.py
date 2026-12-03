"""Acquire public GDC PAAD expression and mutation file inventory, not labels."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request
import urllib.parse
from datetime import datetime, timezone

BASE = "https://api.gdc.cancer.gov/files"
STATUS = "https://api.gdc.cancer.gov/status"
# Sample type and aliquot metadata are needed to link tumor samples across files;
# mutation files list both the tumor and the matched normal sample.
FIELDS = ",".join([
    "file_id", "file_name", "file_size", "md5sum", "data_type", "access", "analysis.workflow_type",
    "cases.case_id", "cases.submitter_id", "cases.samples.submitter_id", "cases.samples.sample_type",
    "cases.samples.tissue_type", "associated_entities.entity_type",
    "associated_entities.entity_submitter_id", "associated_entities.entity_id"])


def query(data_type):
    filters = {"op":"and","content":[
        {"op":"in","content":{"field":"cases.project.project_id","value":["TCGA-PAAD"]}},
        {"op":"in","content":{"field":"access","value":["open"]}},
        {"op":"in","content":{"field":"data_type","value":[data_type]}}]}
    params = {"filters":json.dumps(filters),"format":"JSON","size":1000,
              "fields":FIELDS}
    url = BASE + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as response:
        raw = response.read(20_000_001)
    if len(raw)>20_000_000:
        raise ValueError("Metadata exceeds limit")
    data=json.loads(raw)["data"]
    if data["pagination"]["total"] != len(data["hits"]):
        raise ValueError("Incomplete inventory; pagination required")
    if not data["hits"]:
        raise ValueError("Empty inventory")
    return url,raw,data["hits"]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--download",action="store_true",help="Explicitly authorize public metadata retrieval")
    args=p.parse_args()
    if not args.download:
        p.error("Use --download to authorize retrieval")
    args.output.mkdir(parents=True,exist_ok=False)
    with urllib.request.urlopen(STATUS, timeout=60) as response:
        status=json.loads(response.read(100_000))
    report={"retrieved_at":datetime.now(timezone.utc).isoformat(),"project":"TCGA-PAAD",
            "gdc_data_release":status.get("data_release"),"gdc_api_tag":status.get("tag"),
            "human_review":"pending","sources":[]}
    for name,kind in [("expression","Gene Expression Quantification"),("mutation","Masked Somatic Mutation")]:
        url,raw,hits=query(kind)
        (args.output/(name+".json")).write_bytes(raw)
        report["sources"].append({"kind":kind,"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"files":len(hits),"total_bytes":sum(h["file_size"] for h in hits)})
    (args.output/"inventory.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
