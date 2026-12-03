"""Acquire the official model snapshot without executing model code."""
import argparse
import hashlib
import json
from pathlib import Path

REPO = "nasa-compbio/NASA-BridgeRNA-Foundation-Model"
REVISION = "0e5349c4fa6dd32ec3eead159a4f7c7a62cb7be1"
MANIFEST_SHA256 = "47b0fb6e5cb071b706f68a9e20226ddac9cd2162a20fe45ccf3e3c9c0d6ae228"
REQUIRED = ("model.pt", "config.json", "canonical_genes.csv",
            "preprocessing.json", "manifest.json")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_bundle(root):
    root = root.resolve()
    manifest = root / "manifest.json"
    if digest(manifest) != MANIFEST_SHA256:
        raise ValueError("Manifest does not match pinned SHA-256")
    entries = json.loads(manifest.read_text(encoding="utf-8"))["files"]
    seen = set()
    for entry in entries:
        name = entry["file"]
        if Path(name).name != name or name in seen:
            raise ValueError(f"Invalid or duplicate manifest path: {name}")
        seen.add(name)
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or unsafe file: {name}")
        if path.stat().st_size != entry["bytes"] or digest(path) != entry["sha256"]:
            raise ValueError(f"Integrity mismatch: {name}")
    if not set(REQUIRED[:-1]).issubset(seen):
        raise ValueError("Manifest lacks required model files")
    return len(seen)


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
    print(f"Verified {verify_bundle(args.destination)} manifest-listed files against pinned manifest.")


if __name__ == "__main__":
    main()
