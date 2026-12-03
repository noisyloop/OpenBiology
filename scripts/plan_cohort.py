"""Plan a small technical pilot; not a biological cohort or mutation classifier."""
import argparse
import json
from pathlib import Path


def plan(root):
    result = []
    for kind in ("expression", "mutation"):
        for row in json.loads((root / (kind+".json")).read_text())["data"]["hits"]:
            samples = sorted({s["submitter_id"] for c in row.get("cases", []) for s in c.get("samples", [])})
            result.append({"kind":kind,"file_id":row["file_id"],"file_name":row["file_name"],
                           "bytes":row["file_size"],"workflow":row.get("analysis",{}).get("workflow_type"),
                           "samples":samples})
    return sorted(result,key=lambda r:(r["kind"],r["file_id"]))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    rows=plan(args.inventory)
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/"selection-report.json").write_text(json.dumps(rows,indent=2))
    expression=[r for r in rows if r["kind"]=="expression" and r["workflow"]=="STAR - Counts"]
    mutation=[r for r in rows if r["kind"]=="mutation"]
    pairs=[(e,m) for e in expression for m in mutation if e["bytes"]+m["bytes"]<=20_000_000]
    if not pairs:
        raise ValueError("No eligible technical files within 20 MB; inspect selection report")
    e,m=min(pairs,key=lambda pair:(sum(r["bytes"] for r in pair),pair[0]["file_id"],pair[1]["file_id"]))
    (args.output/"pilot.json").write_text(json.dumps([e["file_id"],m["file_id"]]))
    print(json.dumps({"pilot":[e,m],"total_bytes":e["bytes"]+m["bytes"],"scope":"independent file integrity pilot only; not biologically matched"},indent=2))


if __name__=="__main__":
    main()
