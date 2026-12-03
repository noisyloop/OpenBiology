"""Acquire the official model snapshot without executing model code."""
import argparse
import hashlib
import json
import shutil
import tarfile
import tempfile
import urllib.request
from pathlib import Path

REPO = "nasa-compbio/NASA-BridgeRNA-Foundation-Model"
REVISION = "0e5349c4fa6dd32ec3eead159a4f7c7a62cb7be1"
MANIFEST_SHA256 = "47b0fb6e5cb071b706f68a9e20226ddac9cd2162a20fe45ccf3e3c9c0d6ae228"
REQUIRED = ("model.pt", "config.json", "canonical_genes.csv",
            "preprocessing.json", "manifest.json")


CORE = set(REQUIRED) | {"LICENSE", "NOTICE", "AUTHORS.md", "README.md"}
RELEASE_URL = "https://github.com/noisyloop/OpenBiology/releases/download/bridgerna-r7hnr92k-core-v1/bridgerna-r7hnr92k-core.tar.gz"


def install_github(destination):
    destination = destination.resolve()
    if destination.exists():
        raise FileExistsError("Choose a new destination for installation")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        root = Path(tmp)
        archive = root / "model.tar.gz"
        with urllib.request.urlopen(RELEASE_URL, timeout=60) as response, archive.open("wb") as out:
            shutil.copyfileobj(response, out)
        bundle = root / "bundle"
        bundle.mkdir()
        with tarfile.open(archive, "r:gz") as tar:
            seen = set()
            for member in tar:
                if member.name not in CORE or member.name in seen or not member.isfile():
                    raise ValueError("Unexpected or unsafe archive member")
                if member.size > 183_000_000:
                    raise ValueError("Oversized archive member")
                seen.add(member.name)
                with tar.extractfile(member) as source, (bundle / member.name).open("xb") as out:
                    shutil.copyfileobj(source, out)
            if seen != CORE:
                raise ValueError("Incomplete core archive")
        verify_bundle(bundle, core=True)
        bundle.rename(destination)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_bundle(root, *, core=False):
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
        if core and name not in CORE:
            continue
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or unsafe file: {name}")
        if path.stat().st_size != entry["bytes"] or digest(path) != entry["sha256"]:
            raise ValueError(f"Integrity mismatch: {name}")
    if not set(REQUIRED[:-1]).issubset(seen):
        raise ValueError("Manifest lacks required model files")
    if core and not (CORE - {"manifest.json"}).issubset(seen):
        raise ValueError("Manifest lacks core release files")
    return len(seen & CORE) if core else len(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--download", action="store_true",
                        help="Explicitly authorize the approximately 187 MB download")
    parser.add_argument('--source', choices=['github', 'huggingface'], default='huggingface')
    args = parser.parse_args()
    if args.download and args.source == 'github':
        install_github(args.destination)
    elif args.download:
        from huggingface_hub import snapshot_download
        snapshot_download(repo_id=REPO, revision=REVISION,
                          local_dir=str(args.destination))
    for name in REQUIRED:
        path = args.destination / name
        if not path.is_file() or not path.stat().st_size:
            parser.error(f"Missing or empty required file: {path}")
        print(f"{digest(path)}  {name}")
    print(f"Verified {verify_bundle(args.destination, core=args.source == 'github')} manifest-listed files against pinned manifest.")


if __name__ == "__main__":
    main()
