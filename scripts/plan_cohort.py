"""Link GDC expression and mutation files by tumor sample; plan a small technical pilot.

This is metadata linkage, not a biological cohort or mutation classifier. A linked
pair shares the same GDC tumor sample; the RNA and DNA aliquots are different
analytes of that sample, never the same aliquot. Mutation status is not assigned.
"""
import argparse
import collections
import csv
import json
from pathlib import Path

PILOT_BYTES = 20_000_000
STATUSES = ("matched", "ambiguous_multiple_files", "expression_only", "mutation_only")


def samples(row):
    """Return per-sample metadata; requires explicit GDC sample type fields."""
    result = []
    for case in row.get("cases", []):
        for sample in case.get("samples", []):
            if "sample_type" not in sample or "tissue_type" not in sample:
                raise ValueError("Inventory lacks sample_type/tissue_type; rerun acquire_cohort.py")
            result.append({"case_id": case.get("case_id"), "case": case["submitter_id"],
                           "sample_id": sample["submitter_id"], "sample_type": sample["sample_type"],
                           "tissue_type": sample["tissue_type"]})
    return result


def aliquots(row):
    return sorted(e["entity_submitter_id"] for e in row.get("associated_entities", [])
                  if e.get("entity_type") == "aliquot")


def classify(kind, row):
    """Return (tumor sample, normal sample or None, exclusion reason or None)."""
    found = samples(row)
    tumor = [s for s in found if s["tissue_type"] == "Tumor"]
    normal = [s for s in found if s["tissue_type"] == "Normal"]
    if len({s["case"] for s in found}) != 1:
        return None, None, "not exactly one case"
    if kind == "expression":
        if row.get("analysis", {}).get("workflow_type") != "STAR - Counts":
            return None, None, "not STAR - Counts"
        if len(found) != 1:
            return None, None, "not exactly one sample"
        if not tumor:
            return None, None, "non-tumor sample: " + found[0]["sample_type"]
        return tumor[0], None, None
    if len(tumor) != 1 or len(normal) != 1 or len(found) != 2:
        return None, None, "expected one tumor and one matched normal sample"
    return tumor[0], normal[0], None


def link(root):
    """Build file records, sample linkage and exclusions from a saved inventory."""
    files, excluded = [], []
    by_sample = collections.defaultdict(lambda: {"expression": [], "mutation": []})
    for kind in ("expression", "mutation"):
        for row in json.loads((root / (kind + ".json")).read_text())["data"]["hits"]:
            tumor, normal, reason = classify(kind, row)
            record = {"kind": kind, "file_id": row["file_id"], "file_name": row["file_name"],
                      "bytes": row["file_size"], "workflow": row.get("analysis", {}).get("workflow_type"),
                      "samples": sorted(s["sample_id"] for s in samples(row)), "aliquots": aliquots(row),
                      "tumor_sample": tumor, "normal_sample": normal, "excluded": reason}
            files.append(record)
            if reason:
                excluded.append(record)
            else:
                by_sample[tumor["sample_id"]][kind].append(record)
    files.sort(key=lambda r: (r["kind"], r["file_id"]))
    tumor_samples_by_case = collections.defaultdict(set)
    for sid, entry in by_sample.items():
        for record in entry["expression"] + entry["mutation"]:
            tumor_samples_by_case[record["tumor_sample"]["case"]].add(sid)
    links = []
    for sid in sorted(by_sample):
        expression, mutation = by_sample[sid]["expression"], by_sample[sid]["mutation"]
        if len(expression) > 1 or len(mutation) > 1:
            status = "ambiguous_multiple_files"
        elif expression and mutation:
            status = "matched"
        else:
            status = "expression_only" if expression else "mutation_only"
        any_record = (expression + mutation)[0]
        case = any_record["tumor_sample"]["case"]
        links.append({
            "tumor_sample": sid, "case": case, "status": status,
            "sample_type": any_record["tumor_sample"]["sample_type"],
            "expression_file_ids": ";".join(r["file_id"] for r in expression),
            "mutation_file_ids": ";".join(r["file_id"] for r in mutation),
            "rna_aliquots": ";".join(a for r in expression for a in r["aliquots"]),
            "dna_aliquots": ";".join(a for r in mutation for a in r["aliquots"]),
            "normal_sample_type": ";".join(r["normal_sample"]["sample_type"] for r in mutation),
            "other_tumor_samples_in_case": ";".join(sorted(tumor_samples_by_case[case] - {sid})),
            "bytes": sum(r["bytes"] for r in expression + mutation)})
    return files, links, excluded


def summarize(links, excluded, inventory):
    meta = json.loads(inventory.read_text()) if inventory.exists() else {}
    return {
        "gdc_data_release": meta.get("gdc_data_release"),
        "inventory_retrieved_at": meta.get("retrieved_at"),
        "tumor_samples": len(links),
        "status_counts": {s: sum(link["status"] == s for link in links) for s in STATUSES},
        "matched_by_sample_type": dict(collections.Counter(
            link["sample_type"] for link in links if link["status"] == "matched")),
        "cases_with_multiple_tumor_samples": sorted({link["case"] for link in links if link["other_tumor_samples_in_case"]}),
        "excluded_files": dict(collections.Counter(f"{r['kind']}: {r['excluded']}" for r in excluded)),
        "scope": "sample-level metadata linkage; RNA and DNA aliquots differ; no mutation labels assigned",
        "human_review": "pending"}


def choose_pilot(links, budget=PILOT_BYTES):
    """Deterministically pick the first matched primary tumor sample within budget."""
    eligible = [link for link in links if link["status"] == "matched"
                and link["sample_type"] == "Primary Tumor" and link["bytes"] <= budget]
    return min(eligible, key=lambda link: link["tumor_sample"]) if eligible else None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    files, links, excluded = link(args.inventory)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "selection-report.json").write_text(json.dumps(files, indent=2))
    with (args.output / "linkage.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(links[0]) if links else ["tumor_sample"])
        writer.writeheader()
        writer.writerows(links)
    summary = summarize(links, excluded, args.inventory / "inventory.json")
    pilot = choose_pilot(links)
    summary["pilot"] = pilot and {"tumor_sample": pilot["tumor_sample"], "bytes": pilot["bytes"],
                                  "file_ids": [pilot["expression_file_ids"], pilot["mutation_file_ids"]],
                                  "scope": "technical format and integrity pilot only"}
    (args.output / "linkage-summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    if not pilot:
        raise ValueError("No matched primary tumor pilot within budget; inspect linkage-summary.json")
    (args.output / "pilot.json").write_text(json.dumps(summary["pilot"]["file_ids"]))


if __name__ == "__main__":
    main()
