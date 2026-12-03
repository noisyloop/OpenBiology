"""Run retrieval benchmarks; expected findings never enter connector queries."""
import argparse
import json
from pathlib import Path
from discovery import Discovery


def run_case(client, case):
    checks = []
    evidence = {}
    calls = {
        "disease": lambda: client.disease_targets(case["disease_id"]),
        "gene": lambda: client.gene(case["gene"]),
        "protein": lambda: client.protein(case["gene"]),
        "literature": lambda: client.literature(case["literature_query"]),
    }
    for name, call in calls.items():
        try:
            evidence[name] = call()
        except Exception as exc:
            checks.append({"name": name, "passed": False, "error": str(exc)})
    def check(name, fn):
        if name not in evidence:
            return
        try:
            passed = bool(fn(evidence[name]["data"]))
            checks.append({"name": name, "passed": passed})
        except (KeyError, TypeError, ValueError) as exc:
            checks.append({"name": name, "passed": False, "error": str(exc)})
    if "disease" in evidence and evidence["disease"]["data"].get("data", {}).get("disease") is None:
        checks.append({"name": "disease", "passed": False, "error": "Unknown Open Targets disease ID: " + case["disease_id"]})
        disease_missing = True
    else:
        disease_missing = False
    if not disease_missing:
        check("disease", lambda d: set(case["expected_targets"]).issubset({
        r["target"]["approvedSymbol"] for r in d["data"]["disease"]["associatedTargets"]["rows"]}))
    check("gene", lambda d: d["display_name"] == case["gene"] and d["species"] == "homo_sapiens")
    check("protein", lambda d: any(
        g.get("geneName", {}).get("value") == case["gene"]
        for r in d["results"] for g in r.get("genes", [])))
    check("literature", lambda d: d["hitCount"] > 0 and bool(d["resultList"]["result"]))
    return {"id": case["id"], "passed": all(c["passed"] for c in checks),
            "checks": checks, "evidence": evidence, "human_review": "pending",
            "scope": "retrieval only; not biological validation"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=Path("benchmarks/cases.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    client = Discovery()
    results = [run_case(client, case) for case in json.loads(args.cases.read_text())]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2))
    print(json.dumps([{"id": r["id"], "passed": r["passed"], "checks": r["checks"]} for r in results]))
    raise SystemExit(0 if results and all(r["passed"] for r in results) else 1)


if __name__ == "__main__":
    main()
