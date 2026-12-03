"""Prepare local curated cohort inputs; never infer wild type from missing variants."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from biological_benchmark import validate_manifest


def select_samples(rows):
    selected = []
    excluded = []
    seen = set()
    for row in rows:
        sid = row["sample_id"]
        if not re.fullmatch(r"TCGA-[A-Z0-9]{2}-[A-Z0-9]{4}-01[A-Z]", sid) or sid in seen:
            raise ValueError("Expected unique primary tumor sample barcodes")
        seen.add(sid)
        if row["mutation_status"] not in ("mutant", "wild_type", "unknown"):
            raise ValueError("Invalid mutation status")
        if row["mutation_status"] == "unknown" or row["coverage_reviewed"] != "yes" or row["histology_reviewed"] != "yes":
            excluded.append(sid)
            continue
        if not row["label_source"].strip():
            raise ValueError("Missing independent label provenance")
        selected.append(dict(sample_id=sid, group_id=sid[:12],
                             label="1" if row["mutation_status"] == "mutant" else "0",
                             split=row["split"]))
    validate_manifest(selected, [r["sample_id"] for r in selected])
    return selected, excluded


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tpm", type=Path, required=True, help="TSV: gene_id then sample barcode columns, linear TPM")
    p.add_argument("--labels", type=Path, required=True)
    p.add_argument("--bundle", type=Path, default=Path("models/bridgerna-core"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--min-coverage", type=float, default=0.95)
    args = p.parse_args()
    import numpy as np
    import pandas as pd
    from download_model import verify_bundle
    verify_bundle(args.bundle, core=True)
    if not 0 < args.min_coverage <= 1:
        raise ValueError("Invalid coverage threshold")
    with args.labels.open() as f:
        selected, excluded = select_samples(list(csv.DictReader(f)))
    ids = [r["sample_id"] for r in selected]
    with args.tpm.open() as f:
        header = next(csv.reader(f, delimiter="\t"))
    if header[0] != "gene_id" or len(header) != len(set(header)):
        raise ValueError("Expected unique gene_id and sample columns")
    frame = pd.read_csv(args.tpm, sep="\t", dtype={"gene_id": str})
    frame["gene_id"] = frame["gene_id"].str.replace(r"\.\d+$", "", regex=True)
    if frame["gene_id"].duplicated().any():
        raise ValueError("Duplicate gene IDs after version removal")
    frame = frame.set_index("gene_id")
    canonical = pd.read_csv(args.bundle / "canonical_genes.csv", dtype=str)
    candidates = [c for c in canonical if canonical[c].str.fullmatch(r"ENSG\d+").all()]
    if len(candidates) != 1:
        raise ValueError("Cannot uniquely identify canonical Ensembl column")
    genes = canonical[candidates[0]].tolist()
    if len(genes) != 15165 or len(set(genes)) != 15165:
        raise ValueError("Invalid canonical gene list")
    coverage = sum(g in frame.index for g in genes) / len(genes)
    if coverage < args.min_coverage:
        raise ValueError("Insufficient canonical gene coverage")
    values = frame[ids].to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("Expected finite nonnegative linear TPM")
    x = np.log1p(frame[ids].reindex(genes, fill_value=0).to_numpy(dtype=float).T).astype(np.float32)
    args.output.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(args.output / "expression.npz", expression=x, sample_ids=np.asarray(ids), gene_ids=np.asarray(genes))
    with (args.output / "samples.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=["sample_id","group_id","label","split"])
        writer.writeheader()
        writer.writerows(selected)
    def digest(path):
        with path.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()
    (args.output / "audit.json").write_text(json.dumps({"tpm_sha256":digest(args.tpm),"labels_sha256":digest(args.labels),"canonical_coverage":coverage,"missing_genes":[g for g in genes if g not in frame.index],"included":len(ids),"excluded":excluded,"human_review":"pending","pretraining_overlap":"unknown"},indent=2))


if __name__ == "__main__":
    main()
