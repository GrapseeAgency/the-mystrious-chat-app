"""Assemble and verify the exact normal-open Blender file, offline."""
import hashlib
import json
from pathlib import Path

base = Path(__file__).resolve().parent
m = json.loads((base / "transport.json").read_text(encoding="utf-8"))
assert m["filename"] == "Magnolia-First-Wood.blend"
assert m["bytes"] == 14470074
assert m["sha256"] == "a9f9e207995b6667c2f696853e3d7883a9ed3949b9dfde57fb8eb861c3dae4f6"
assert [e["name"] for e in m["parts"]] == [f"Magnolia-First-Wood.blend.{i:02d}.part" for i in range(1, 14)]
parts = []
for e in m["parts"]:
    data = (base / "parts" / e["name"]).read_bytes()
    if len(data) != e["bytes"] or hashlib.sha256(data).hexdigest() != e["sha256"]:
        raise SystemExit("Part failed verification: " + e["name"])
    parts.append(data)
out = b"".join(parts)
if len(out) != m["bytes"] or hashlib.sha256(out).hexdigest() != m["sha256"]:
    raise SystemExit("Reconstructed Blender file failed verification.")
dest = base / "normal" / m["filename"]
with dest.open("xb") as f:
    f.write(out)
print(f"{m['sha256']}  {m['filename']}")
