"""Inspect verified GDC payloads: formats, hashes and aliquot consistency.

Technical validation only. No mutation labels are assigned: a MAF record (or its
absence) is reported as file content, never as a sample's KRAS status.
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
import re
from pathlib import Path

STAR_COLUMNS = ["gene_id", "gene_name", "gene_type", "unstranded", "stranded_first", "stranded_second",
                "tpm_unstranded", "fpkm_unstranded", "fpkm_uq_unstranded"]
STAR_SUMMARY = {"N_unmapped", "N_multimapping", "N_noFeature", "N_ambiguous"}
MAF_REQUIRED = {"Hugo_Symbol", "Chromosome", "Start_Position", "Variant_Classification", "Tumor_Sample_Barcode",
                "Matched_Norm_Sample_Barcode", "Tumor_Sample_UUID", "Matched_Norm_Sample_UUID", "HGVSp_Short",
                "t_depth", "t_alt_count", "n_depth"}
GENE = re.compile(r"(ENSG\d+)\.\d+(_PAR_Y)?")


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read_star(path):
    """Return (report, {unversioned Ensembl ID: linear TPM}) excluding PAR_Y copies."""
    with path.open() as f:
        first = f.readline().rstrip("\n")
        if not first.startswith("# gene-model: "):
            raise ValueError("Missing STAR gene-model header")
        reader = csv.reader(f, delimiter="\t")
        if next(reader) != STAR_COLUMNS:
            raise ValueError("Unexpected STAR augmented counts columns")
        tpm, summary, par_y, par_y_tpm = {}, set(), 0, 0.0
        for row in reader:
            if len(row) != len(STAR_COLUMNS):
                raise ValueError("Malformed STAR row")
            if row[0] in STAR_SUMMARY:
                summary.add(row[0])
                continue
            match = GENE.fullmatch(row[0])
            if not match:
                raise ValueError("Unexpected gene identifier: " + row[0][:40])
            value = float(row[6])
            if not math.isfinite(value) or value < 0:
                raise ValueError("Expected finite nonnegative TPM")
            if match.group(2):
                par_y += 1
                par_y_tpm += value
                continue
            if match.group(1) in tpm:
                raise ValueError("Duplicate gene after version removal")
            tpm[match.group(1)] = value
    if summary != STAR_SUMMARY:
        raise ValueError("Missing STAR summary rows")
    report = {"format": "STAR augmented gene counts", "gene_model": first[len("# gene-model: "):],
              "genes": len(tpm), "par_y_rows_excluded": par_y, "par_y_tpm_sum": par_y_tpm,
              "tpm_sum": round(sum(tpm.values()) + par_y_tpm, 3), "unit_used": "tpm_unstranded (linear)",
              "sample_identifier_in_file": False}
    return report, tpm


def read_maf(path):
    with gzip.open(path, "rt") as f:
        header, records = {}, []
        for line in f:
            if not line.startswith("#"):
                break
            key, _, value = line[1:].rstrip("\n").partition(" ")
            header[key] = value
        columns = line.rstrip("\n").split("\t")
        missing = MAF_REQUIRED - set(columns)
        if missing:
            raise ValueError("MAF lacks columns: " + ",".join(sorted(missing)))
        for line in f:
            values = line.rstrip("\n").split("\t")
            if len(values) != len(columns):
                raise ValueError("Malformed MAF row")
            records.append(dict(zip(columns, values)))
    pairs = {(r["Tumor_Sample_Barcode"], r["Matched_Norm_Sample_Barcode"], r["Tumor_Sample_UUID"],
              r["Matched_Norm_Sample_UUID"]) for r in records}
    report = {"format": "GDC MAF", "version": header.get("version"), "annotation_spec": header.get("annotation.spec"),
              "tumor_aliquot_header": header.get("tumor.aliquot"), "normal_aliquot_header": header.get("normal.aliquot"),
              "records": len(records), "sample_pairs": sorted(map(list, pairs)),
              "mutation_labels": "not assigned; absence of a record is not wild type"}
    return report


def check_maf(report, row):
    """Cross-check MAF aliquots against GDC file metadata."""
    entities = {e["entity_id"]: e["entity_submitter_id"] for e in row.get("associated_entities", [])
                if e.get("entity_type") == "aliquot"}
    problems = []
    for key in ("tumor_aliquot_header", "normal_aliquot_header"):
        if report[key] not in entities:
            problems.append(key + " not in GDC associated aliquots")
    if len(report["sample_pairs"]) > 1:
        problems.append("multiple tumor/normal pairs in one file")
    for tumor, normal, tumor_id, normal_id in report["sample_pairs"]:
        if entities.get(tumor_id) != tumor or entities.get(normal_id) != normal:
            problems.append("record barcodes/UUIDs disagree with GDC metadata")
        if tumor_id != report["tumor_aliquot_header"] or normal_id != report["normal_aliquot_header"]:
            problems.append("record UUIDs disagree with MAF header")
    return sorted(set(problems))


def inventory_rows(root):
    rows = {}
    for kind in ("expression", "mutation"):
        for row in json.loads((root / (kind + ".json")).read_text())["data"]["hits"]:
            rows[row["file_id"]] = (kind, row)
    return rows


def inspect(inventory, downloads):
    rows = inventory_rows(inventory)
    results, tpm = [], {}
    for line in (downloads / "verified.jsonl").read_text().splitlines():
        entry = json.loads(line)
        path = downloads / entry["file_id"]
        if sha256(path) != entry["sha256"]:
            raise ValueError("SHA-256 changed since download: " + entry["file_id"])
        kind, row = rows[entry["file_id"]]
        result = {"file_id": entry["file_id"], "kind": kind, "sha256": entry["sha256"], "problems": []}
        if kind == "expression":
            report, values = read_star(path)
            sample_ids = [s["submitter_id"] for c in row["cases"] for s in c["samples"]]
            if len(sample_ids) != 1:
                result["problems"].append("expression file is not linked to one sample")
            else:
                tpm[sample_ids[0]] = values
        else:
            report = read_maf(path)
            result["problems"] = check_maf(report, row)
        result.update(report)
        results.append(result)
    return results, tpm


def write_tpm(tpm, output):
    """Write gene_id + sample columns, restricted to genes present in every sample."""
    samples = sorted(tpm)
    genes = sorted(set.intersection(*(set(v) for v in tpm.values())))
    with output.open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["gene_id"] + samples)
        for gene in genes:
            writer.writerow([gene] + [repr(tpm[s][gene]) for s in samples])
    return {"tpm_tsv": str(output), "samples": samples, "genes": len(genes), "sha256": sha256(output)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory", type=Path, required=True)
    p.add_argument("--downloads", type=Path, required=True, help="Directory with verified.jsonl from download_cohort.py")
    p.add_argument("--output", type=Path, required=True, help="JSON format report")
    p.add_argument("--tpm-tsv", type=Path, help="Optional linear TPM TSV for prepare_cohort.py")
    args = p.parse_args()
    results, tpm = inspect(args.inventory, args.downloads)
    report = {"files": results, "human_review": "pending",
              "scope": "technical format and provenance inspection; no biological labels"}
    if args.tpm_tsv and tpm:
        report["tpm_export"] = write_tpm(tpm, args.tpm_tsv)
    args.output.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    if any(r["problems"] for r in results):
        raise SystemExit("Payload inconsistencies found; see report")


if __name__ == "__main__":
    main()
