#!/usr/bin/env python3
"""Validate and restore the editable files to a new directory."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import sys

HERE = Path(__file__).resolve().parent

def relative(name):
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts:
        raise ValueError(f"Invalid manifest path: {name!r}")
    return Path(*path.parts)

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 restore_editable.py NEW_OUTPUT_DIRECTORY")
    out = Path(sys.argv[1]).resolve()
    if out.exists():
        raise SystemExit(f"Output already exists: {out}")
    manifest = json.loads((HERE / "MANIFEST.json").read_text())
    out.mkdir(parents=True)
    try:
        for row in manifest:
            name = relative(row["path"])
            target = out / name
            target.parent.mkdir(parents=True, exist_ok=True)
            digest = hashlib.sha256()
            total = 0
            with target.open("xb") as dst:
                for part in row.get("parts", [row]):
                    data = (HERE / relative(part["path"])).read_bytes()
                    if len(data) != part["size"] or hashlib.sha256(data).hexdigest() != part["sha256"]:
                        raise ValueError(f"Invalid payload: {part['path']}")
                    dst.write(data)
                    digest.update(data)
                    total += len(data)
            if total != row["size"] or digest.hexdigest() != row["sha256"]:
                raise ValueError(f"Invalid reconstructed file: {row['path']}")
    except BaseException:
        shutil.rmtree(out)
        raise
    print(f"Verified and restored {len(manifest)} files.")
if __name__ == "__main__":
    main()
