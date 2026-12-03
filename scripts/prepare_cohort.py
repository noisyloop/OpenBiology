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


def align_tpm(frame):
    """Map unversioned Ensembl linear TPM (genes x samples) to NASA canonical log1p(TPM).

    Uses NASA's ortholog-table mapping and prepare_expression. Input genes whose
    NASA symbol is outside the canonical vocabulary are dropped first and
    recorded, so collisions among non-vocabulary genes (e.g. SNORA50A in
    GENCODE v36) do not block alignment. Collisions within the vocabulary and
    GENCODE PAR_Y copies are rejected.
    """
    import pandas as pd
    from bridgerna.data.preprocessing import prepare_expression, resource, vocabulary
    if any(str(g).endswith("_PAR_Y") for g in frame.index):
        raise ValueError("Remove GENCODE PAR_Y rows before alignment")
    ids = [str(g).strip().split(".")[0] for g in frame.index]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate gene IDs after version removal")
    # Same mapping table and rule as bridgerna.data.preprocessing (human, ensembl).
    ortho = pd.read_csv(resource("orthologs_one2one.tsv"), sep="\t")
    ortho = ortho[ortho["Human homology type"].eq("ortholog_one2one")]
    pairs = ortho[["Human gene stable ID", "Human gene name"]].dropna().drop_duplicates()
    mapper = pairs.drop_duplicates("Human gene stable ID").set_index("Human gene stable ID")["Human gene name"].to_dict()
    genes = vocabulary()
    canonical = set(genes)
    keep = [mapper.get(g, g).upper() in canonical for g in ids]
    dropped = sorted({mapper.get(g, g) for g, k in zip(ids, keep) if not k and g in mapper})
    restricted = frame.set_axis(ids).loc[[g for g, k in zip(ids, keep) if k]]
    x, audit = prepare_expression(restricted.T, input_type="tpm", species="human", gene_id_type="ensembl")
    audit.update(input_rows=len(ids), dropped_non_vocabulary_rows=len(ids) - len(restricted),
                 dropped_mapped_non_vocabulary_symbols=len(dropped), gene_ids=genes)
    return x, audit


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
    from bridgerna.data.preprocessing import vocabulary
    from download_model import verify_bundle
    verify_bundle(args.bundle, core=True)
    bundle_genes = pd.read_csv(args.bundle / "canonical_genes.csv").gene_symbol.astype(str).tolist()
    if bundle_genes != vocabulary():
        raise ValueError("Bundle gene order differs from the installed NASA vocabulary")
    if not 0 < args.min_coverage <= 1:
        raise ValueError("Invalid coverage threshold")
    with args.labels.open() as f:
        selected, excluded = select_samples(list(csv.DictReader(f)))
    ids = [r["sample_id"] for r in selected]
    with args.tpm.open() as f:
        header = next(csv.reader(f, delimiter="\t"))
    if header[0] != "gene_id" or len(header) != len(set(header)):
        raise ValueError("Expected unique gene_id and sample columns")
    frame = pd.read_csv(args.tpm, sep="\t", dtype={"gene_id": str}).set_index("gene_id")
    missing_samples = [i for i in ids if i not in frame.columns]
    if missing_samples:
        raise ValueError("Labelled samples missing from TPM matrix: " + ",".join(missing_samples))
    x, audit = align_tpm(frame[ids])
    coverage = audit["matched_canonical_genes"] / len(audit["gene_ids"])
    if coverage < args.min_coverage:
        raise ValueError("Insufficient canonical gene coverage")
    genes = audit.pop("gene_ids")
    args.output.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(args.output / "expression.npz", expression=x, sample_ids=np.asarray(ids), gene_ids=np.asarray(genes))
    with (args.output / "samples.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=["sample_id","group_id","label","split"])
        writer.writeheader()
        writer.writerows(selected)
    def digest(path):
        with path.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()
    (args.output / "audit.json").write_text(json.dumps({"tpm_sha256":digest(args.tpm),"labels_sha256":digest(args.labels),"canonical_coverage":coverage,"gene_identifier":"NASA canonical gene_symbol order","nasa_preprocessing_audit":audit,"included":len(ids),"excluded":excluded,"human_review":"pending","pretraining_overlap":"unknown"},indent=2))


if __name__ == "__main__":
    main()
