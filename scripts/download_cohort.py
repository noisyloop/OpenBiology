"""Download explicitly approved GDC inventory UUIDs, with byte and MD5 checks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import urllib.request
import uuid


def select(inventory, approved, limit):
    if not approved or len(approved) != len(set(approved)):
        raise ValueError("Expected unique approved file IDs")
    records = {}
    for name in ("expression", "mutation"):
        for row in json.loads((inventory / (name + ".json")).read_text())["data"]["hits"]:
            fid = row["file_id"]
            if fid in records:
                raise ValueError("Duplicate inventory ID")
            records[fid] = row
    result = []
    for fid in approved:
        if str(uuid.UUID(fid)) != fid:
            raise ValueError("Invalid file UUID")
        row = records[fid]
        if row["access"] != "open" or not isinstance(row["file_size"], int) or row["file_size"] <= 0:
            raise ValueError("Invalid public file metadata")
        if len(row["md5sum"]) != 32 or any(c not in "0123456789abcdef" for c in row["md5sum"]):
            raise ValueError("Invalid source checksum")
        result.append(row)
    if sum(r["file_size"] for r in result) > limit:
        raise ValueError("Approved download exceeds byte limit")
    return result


def download(row, output):
    fid = row["file_id"]
    target = output / fid
    if target.exists():
        raise FileExistsError(target)
    md5 = hashlib.md5(usedforsecurity=False)
    sha = hashlib.sha256()
    count = 0
    with tempfile.NamedTemporaryFile(dir=output, delete=False) as tmp:
        path = Path(tmp.name)
        try:
            with urllib.request.urlopen("https://api.gdc.cancer.gov/data/" + fid, timeout=60) as response:
                while chunk := response.read(1024 * 1024):
                    count += len(chunk)
                    if count > row["file_size"]:
                        raise ValueError("File exceeds advertised size")
                    md5.update(chunk)
                    sha.update(chunk)
                    tmp.write(chunk)
            if count != row["file_size"] or md5.hexdigest() != row["md5sum"]:
                raise ValueError("Source size or checksum mismatch")
            tmp.close()
            os.replace(path, target)
        finally:
            path.unlink(missing_ok=True)
    return {"file_id":fid,"file_name":row["file_name"],"bytes":count,"md5":md5.hexdigest(),"sha256":sha.hexdigest()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory", type=Path, required=True)
    p.add_argument("--approved", type=Path, required=True, help="JSON array of human-approved UUIDs")
    p.add_argument("--max-bytes", type=int, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--download", action="store_true")
    args = p.parse_args()
    if not args.download or args.max_bytes <= 0:
        p.error("Explicit download authorization and positive byte limit required")
    rows = select(args.inventory, json.loads(args.approved.read_text()), args.max_bytes)
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "verified.jsonl").open("w") as log:
        for row in rows:
            record = download(row, args.output)
            log.write(json.dumps(record) + "\n")
            log.flush()
            print(json.dumps(record), flush=True)


if __name__ == "__main__":
    main()
