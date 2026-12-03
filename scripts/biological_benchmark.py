"""Local research-only binary phenotype evaluation; no training of BridgeRNA."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def validate_manifest(rows, sample_ids):
    if len(set(sample_ids)) != len(sample_ids) or len(rows) != len(sample_ids):
        raise ValueError("Duplicate samples or manifest size mismatch")
    if any(not r["sample_id"] or not r["group_id"] or r["label"] not in ("0", "1")
           or r["split"] not in ("train", "test") for r in rows):
        raise ValueError("Invalid manifest row")
    by_id = {r["sample_id"]: r for r in rows}
    if set(by_id) != set(sample_ids):
        raise ValueError("Manifest sample IDs must match expression exactly")
    ordered = [by_id[s] for s in sample_ids]
    train = [i for i, r in enumerate(ordered) if r["split"] == "train"]
    test = [i for i, r in enumerate(ordered) if r["split"] == "test"]
    if {ordered[i]["group_id"] for i in train} & {ordered[i]["group_id"] for i in test}:
        raise ValueError("Group leakage across splits")
    labels = [int(r["label"]) for r in ordered]
    if any({labels[i] for i in split} != {0, 1} for split in (train, test)):
        raise ValueError("Both classes required in both splits")
    return train, test, labels


def evaluate(x, embeddings, train, test, labels):
    import numpy as np
    from sklearn.dummy import DummyClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import balanced_accuracy_score, confusion_matrix
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    y = np.asarray(labels)
    results = {}
    for name, features in (("majority", x), ("raw_expression", x), ("bridgerna", embeddings)):
        clf = (DummyClassifier(strategy="most_frequent") if name == "majority" else
               make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42)))
        clf.fit(features[train], y[train])
        pred = clf.predict(features[test])
        results[name] = {"balanced_accuracy": float(balanced_accuracy_score(y[test], pred)),
                         "confusion_matrix": confusion_matrix(y[test], pred, labels=[0, 1]).tolist()}
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--expression", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--bundle", type=Path, default=Path("models/bridgerna-core"))
    args = p.parse_args()
    import numpy as np
    import torch
    from bridgerna import from_pretrained, extract_embeddings
    from download_model import verify_bundle
    verify_bundle(args.bundle, core=True)
    with np.load(args.expression, allow_pickle=False) as data:
        x = np.asarray(data["expression"], dtype=np.float32)
        ids = data["sample_ids"].tolist()
        genes = data["gene_ids"].tolist()
    with (args.bundle / "canonical_genes.csv").open() as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("Missing canonical gene header")
        # Require exact upstream identifiers, never silently reorder.
        columns = list(reader)
        matching = [k for k in reader.fieldnames if [r[k] for r in columns] == genes]
        if not matching or len(set(genes)) != 15165:
            raise ValueError("Gene IDs must match a canonical bundle column in order")
    if x.shape != (len(ids), 15165) or not np.isfinite(x).all() or (x < 0).any():
        raise ValueError("Expected finite nonnegative canonical log1p(TPM) matrix")
    with args.manifest.open() as f:
        train, test, labels = validate_manifest(list(csv.DictReader(f)), ids)
    torch.set_num_threads(2)
    model = from_pretrained(str(args.bundle.resolve()), device="cpu")
    with torch.inference_mode():
        z = np.asarray(extract_embeddings(model, x, batch_size=1))
    if z.shape != (len(ids), 512) or not np.isfinite(z).all():
        raise ValueError("Invalid embedding output")
    def digest(path):
        with path.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()
    report = {"checkpoint": "r7hnr92k", "expression_sha256": digest(args.expression),
              "manifest_sha256": digest(args.manifest), "train_count": len(train), "test_count": len(test),
              "train_class_counts": [sum(labels[i] == c for i in train) for c in (0, 1)],
              "test_class_counts": [sum(labels[i] == c for i in test) for c in (0, 1)],
              "metrics": evaluate(x, z, train, test, labels), "human_review": "pending",
              "research_only": True}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
