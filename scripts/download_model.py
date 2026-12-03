"""Acquire the official model snapshot without executing model code."""
import argparse
import hashlib
from pathlib import Path

REPO = "nasa-compbio/NASA-BridgeRNA-Foundation-Model"
REVISION = "0e5349c4fa6dd32ec3eead159a4f7c7a62cb7be1"
REQUIRED = ("model.pt", "config.json", "canonical_genes.csv",
            "preprocessing.json", "manifest.json")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--download", action="store_true",
                        help="Explicitly authorize the approximately 187 MB download")
    args = parser.parse_args()
    if args.download:
        from huggingface_hub import snapshot_download
        snapshot_download(repo_id=REPO, revision=REVISION,
                          local_dir=str(args.destination))
    for name in REQUIRED:
        path = args.destination / name
        if not path.is_file() or not path.stat().st_size:
            parser.error(f"Missing or empty required file: {path}")
        print(f"{digest(path)}  {name}")
    print("Required files present; hashes recorded, NOT independently verified.")
    print("Do not load until the upstream manifest and trusted hashes are checked.")


if __name__ == "__main__":
    main()
