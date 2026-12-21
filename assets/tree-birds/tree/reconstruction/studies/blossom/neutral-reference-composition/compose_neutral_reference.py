"""Print a hash-verified placement plan or stream an optional neutral layered OBJ to stdout."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

SCHEMA = "yoshino.r11.neutral-reference-composition.v1"
IDS = ("wood", "litter")
ROOT = Path(__file__).resolve().parent

def need(ok, why):
    if not ok:
        raise ValueError(why)

def sha(source):
    return hashlib.sha256(source).hexdigest()

def resource(folder, spec):
    name = spec["file"]
    need(bool(name) and Path(name).name == name and name not in {".", ".."}, "invalid resource filename")
    path = folder / name
    with path.open("rb") as f:
        data = f.read(spec["published_bytes"] + 1)
    need(len(data) == spec["published_bytes"] and sha(data) == spec["published_sha256"], "wrong published bytes: " + name)
    encoding = spec["compression"]
    if encoding == "gzip":
        import io
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as z:
            data = z.read(spec["decoded_bytes"] + 1)
    else:
        need(encoding == "none", "unsupported resource compression")
    need(len(data) == spec["decoded_bytes"] and sha(data) == spec["decoded_sha256"], "wrong decoded bytes: " + name)
    return data

def prove_receipt(m, layer, raw):
    receipt = json.loads(raw)
    w = layer["id"] == "wood"
    need(m["source_master_commit"] == receipt["source_commit" if w else "source_master_commit"] and
         m["source_master_sha256"] == receipt["source_master_sha256"], "not the same pinned R11 master")
    g = receipt["artifact"]
    need((g["sha256"], g["bytes"]) == (layer["geometry"]["decoded_sha256"], layer["geometry"]["decoded_bytes"])
         and g["points" if w else "vertices"] == layer["vertices"]
         and g["polygon_faces"] == layer["polygon_faces"], "provenance disagrees with geometry metadata")
    if w:
        need(receipt["original_xyz_bbox_scene_units"] == layer["bbox"] and receipt["not_an_evaluated_pose_or_full_tree"]
             and receipt["admitted_actors"] == layer["wood_parts"], "invalid original wood endpoint scope")
    else:
        need([g["scene_xyz_bounds_min"], g["scene_xyz_bounds_max"]] == layer["bbox"]
             and receipt["source_actor_local_trs_and_parent_inverse"] == "identity"
             and receipt["source_parent_object"] == "Verge | placement only"
             and receipt["source_parent_trs_original_f32_bytes_little_endian_hex"] ==
                 {"loc": "0000000000000000a77cbb3c", "rot": "00000000000000000772933f", "size": "e9c0fb3ee9c0fb3ee9c0fb3e"},
             "original litter placement changed")

def read_ply(layer, data):
    wood = layer["id"] == "wood"
    xyz_type, idx_type, vertex_fmt = ("float", "int", "<fff") if wood else ("double", "ushort", "<ddd")
    nv, nf = layer["vertices"], layer["polygon_faces"]
    stop = data.find(b"end_header\n", 0, 1024)
    need(stop >= 0, "missing PLY header")
    header = data[:stop].decode("ascii").splitlines()
    expected = ["ply", "format binary_little_endian 1.0",
                f"element vertex {nv}", f"property {xyz_type} x", f"property {xyz_type} y",
                f"property {xyz_type} z", f"element face {nf}", f"property list uchar {idx_type} vertex_indices"]
    if wood:
        expected += ["property ushort source_part"]
    need([h for h in header if not h.startswith("comment ")] == expected, "unexpected original PLY layout")
    start = stop + len(b"end_header\n")
    idx = start + nv*struct.calcsize(vertex_fmt)
    points = tuple(struct.iter_unpack(vertex_fmt, memoryview(data)[start:idx]))
    need(len(points) == nv and all(math.isfinite(x) for p in points for x in p), "bad original XYZ")
    bounds = [[fn(p[j] for p in points) for j in range(3)] for fn in (min, max)]
    need(bounds == layer["bbox"], "basis bounds do not match receipt")
    faces = []
    for _ in range(nf):
        n = data[idx]
        need(n >= 3, "bad face corner count")
        f = struct.unpack_from("<" + ("i" if wood else "H")*n + ("H" if wood else ""), data, idx+1)
        face, part = (f[:-1], f[-1]) if wood else (f, None)
        need(all(0 <= x < nv for x in face) and (part is None or 0 <= part < layer["wood_parts"]), "bad source face")
        faces.append((face, part))
        idx += 1 + (4*n+2 if wood else 2*n)
    need(idx == len(data), "unexpected trailing PLY bytes")
    return points, faces

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--wood-dir", type=Path, help="local directory containing the two published wood .gz inputs")
    p.add_argument("--litter-dir", type=Path, help="local directory containing the original litter .ply and receipt")
    p.add_argument("--layer", choices=IDS, action="append", help="repeat for each enabled layer; default both")
    p.add_argument("--format", choices=("plan", "obj"), default="plan", help="stdout; OBJ is optional generated interchange")
    a = p.parse_args()
    m = json.loads((ROOT / "neutral-reference-composition.json").read_bytes())
    need(m["schema"] == SCHEMA and tuple(x["id"] for x in m["layers"]) == IDS, "wrong manifest")
    enabled = set(a.layer if a.layer is not None else [x["id"] for x in m["layers"] if x["default_enabled"]])
    need(enabled and (a.layer is None or len(enabled) == len(a.layer)), "duplicate or missing layer selection")
    loaded = []
    for layer in m["layers"]:
        ident = layer["id"]
        if ident not in enabled:
            continue
        folder = a.wood_dir if ident == "wood" else a.litter_dir
        need(folder is not None and layer["placement"] == "identity", "missing --" + ident + "-dir or changed placement")
        prove_receipt(m, layer, resource(folder, layer["provenance"]))
        points, faces = read_ply(layer, resource(folder, layer["geometry"]))
        loaded.append((layer, points, faces))
    if a.format == "plan":
        print(json.dumps({
            "schema": SCHEMA, "basis": m["original_axes"], "source_master_commit": m["source_master_commit"],
            "selected_layers": [{**layer, "byte_verified_and_basis_bounds_checked": True} for layer, _, _ in loaded],
            "total_vertices": sum(len(x[1]) for x in loaded), "total_polygons": sum(len(x[2]) for x in loaded),
            "identity_transform_for_every_enabled_layer": True, "limits": m["limits"],
        }, indent=2, allow_nan=False))
        return
    out = sys.stdout
    out.write("# Neutral Yoshino R11 reference only; no evaluated pose, ground fit, visibility, or appearance\n")
    out.write("# Authored Blender XYZ, Z up. No axis conversion, normalization, triangulation or transforms applied.\n")
    base = 1
    for layer, points, faces in loaded:
        ident = layer["id"]
        out.write(f"o yoshino_r11_{ident}\n")
        for point in points:
            out.write("v " + " ".join(format(x, ".17g") for x in point) + "\n")
        prev = -1
        for face, part in faces:
            if part != prev:
                out.write(f"g wood_part_{part:04d}\n" if part is not None else "g original_weathered_litter\n")
                prev = part
            out.write("f " + " ".join(str(base+i) for i in face) + "\n")
        base += len(points)

if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OverflowError, OSError, EOFError, IndexError, struct.error) as e:
        sys.exit(f"Neutral composition held: {e}")
