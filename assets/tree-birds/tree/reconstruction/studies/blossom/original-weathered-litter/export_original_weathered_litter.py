"""Export exact original Yoshino R11 weathered habitat litter in saved scene basis.

Usage: python export_original_weathered_litter.py EXACT.blend audit_first_leader.py EMPTY_DIR
Dependencies: Python 3.11+, NumPy, zstandard. No Blender, network or original writes.
"""
import contextlib
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys

import numpy as np

AUDIT = "6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
MASTER = "ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
LITTER = "14   /   Weathered leaf litter"
PARENT = "Verge | placement only"
VERGE = "VERGE  /  Root-collar origin"
GROUND = "03    Feeder roots  +  litter"
STILL = "Yoshino-R11-original-weathered-litter-scene-basis.ply"

def sha(b):
    return hashlib.sha256(b).hexdigest()

def encoded(a):
    return json.dumps(a, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False).encode() + b"\n"

if sys.flags.optimize or len(sys.argv) != 4:
    raise SystemExit(__doc__)
source = Path(sys.argv[2]).read_bytes()
assert sha(source) == AUDIT
dest = Path(sys.argv[3])
assert dest.is_dir() and not dest.is_symlink() and not any(dest.iterdir())
g = {}
with contextlib.redirect_stdout(io.StringIO()) as report:
    exec(compile(source, "<exact R11 saved source reader>", "exec"), g)
baseline = json.loads(report.getvalue())
assert baseline["master_sha256"] == MASTER
P, U, L, B, O, I = (g[n] for n in ("p", "ub", "lb", "nodes", "offset", "intr"))
data, ptrs = g["data"], g["ptrs"]

def one(code, typ, prefix, name):
    row, = [b for b in g["blocks"] if b[0] == code and g["name"](typ, b[-1]) == prefix + name]
    assert not P("ID", row[-1] + O(typ, "id"), "lib")
    return row[2], row[-1]

def field_values(typ, a, k, n):
    return struct.unpack_from(f"<{n}f", data, a + O(typ, k))

def field_bytes(typ, a, k, n):
    i = a + O(typ, k)
    return data[i:i+4*n].hex()

def child_ptrs(c):
    return {P("CollectionChild", x, "collection") for _, x in B(L(c, "Collection", "children"), "CollectionChild")}

def member_ptrs(c):
    return {P("CollectionObject", x, "ob") for _, x in B(L(c, "Collection", "gobject"), "CollectionObject")}

actor, oa = one(b"OB\0\0", "Object", "OB", LITTER)
parent, pa = one(b"OB\0\0", "Object", "OB", PARENT)
mesh_ptr, mesh = one(b"ME\0\0", "Mesh", "ME", LITTER)
assert P("Object", oa, "data") == mesh_ptr and P("Object", oa, "parent") == parent
assert not P("Object", pa, "parent")
assert all(I(o, "Object", "rotmode", "h") == 1 and I(o, "Object", "partype", "h") == 0 for o in (oa, pa))
for o in (oa, pa):
    assert not P("Object", o, "adt") and not L(o, "Object", "constraints") and not L(o, "Object", "modifiers")
    assert field_values("Object", o, "dloc", 3) == field_values("Object", o, "drot", 3) == (0., 0., 0.)
    assert field_values("Object", o, "dsize", 3) == (0., 0., 0.)  # unused saved DNA defaults
assert field_values("Object", oa, "parentinv", 16) == tuple(float(x % 5 == 0) for x in range(16))
t = field_values("Object", pa, "loc", 3)
r = field_values("Object", pa, "rot", 3)
s = field_values("Object", pa, "size", 3)
assert t == (0., 0., 0.02288658730685711) and r == (0., 0., 1.1519173383712769)
assert s == (0.49170616269111633,) * 3
assert field_values("Object", oa, "loc", 3) == field_values("Object", oa, "rot", 3) == (0., 0., 0.)
assert field_values("Object", oa, "size", 3) == (1., 1., 1.)
assert not P("Mesh", mesh, "key") and not P("Mesh", mesh, "adt")
_, scene = one(b"SC\0\0", "Scene", "SC", "Fork / Portrait")
root = U(P("Scene", scene, "master_collection"))
verge, va = one(b"GR\0\0", "Collection", "GR", VERGE)
ground, ga = one(b"GR\0\0", "Collection", "GR", GROUND)
assert g["name"]("Collection", root) == "GRScene Collection"
assert verge in child_ptrs(root) and ground in child_ptrs(va) and actor in member_ptrs(ga)
assert [I(c, "Collection", "flag", "B") for c in (root, va, ga)] == [32, 0, 0]

nv, nf, nc = (I(mesh, "Mesh", k) for k in ("totvert", "totpoly", "totloop"))
assert (nv, nf) == (10500, 7200)
xyz, domain = g["raw_attribute"](mesh, "position", 3*nv, "<f4")
assert domain == "vdata" and np.isfinite(xyz).all()
corner_ids, domain = g["raw_attribute"](mesh, ".corner_vert", nc, "<i4")
assert domain == "ldata" and 0 <= corner_ids.min() <= corner_ids.max() < nv < 65536
face_offs = ptrs[P("Mesh", mesh, "poly_offset_indices")]
assert face_offs[1] == 4*(nf+1)
offs = np.frombuffer(data, dtype="<i4", count=nf+1, offset=face_offs[-1])
assert offs[0] == 0 and offs[-1] == nc and np.logical_and(np.diff(offs) >= 3, np.diff(offs) <= 255).all()
x, y, z = xyz.astype(np.float64).reshape(nv, 3).T
c, sin = math.cos(r[2]), math.sin(r[2])
sc = s[0]
# No recentering, inferred ground, reshaping or independent leaf transforms.
basis = np.column_stack((sc*(c*x-sin*y), sc*(sin*x+c*y), sc*z+t[2]))
assert np.isfinite(basis).all()
basis_bytes = basis.astype("<f8", copy=False).tobytes()
faces = b"".join(
    struct.pack("<B" + "H"*int(e-b), e-b, *corner_ids[b:e])
    for b, e in zip(offs[:-1], offs[1:])
)
header = (
    "ply\nformat binary_little_endian 1.0\n"
    "comment Yoshino R11 original static habitat litter in authored scene basis; no materials\n"
    f"element vertex {nv}\nproperty double x\nproperty double y\nproperty double z\n"
    f"element face {nf}\nproperty list uchar ushort vertex_indices\nend_header\n"
).encode("ascii")
blob = header + basis_bytes + faces
receipt = {
    "scope": "Exact original stored static habitat litter topology and source geometry transformed into authored scene basis; not living Yoshino foliage or soil contact",
    "source_master_commit": baseline["master_commit"],
    "source_master_sha256": MASTER,
    "source_reader_sha256": AUDIT,
    "source_scene": "Fork / Portrait",
    "source_collection_path": ["Scene Collection", VERGE, GROUND],
    "source_object_and_mesh": LITTER,
    "source_parent_object": PARENT,
    "source_actor_local_trs_and_parent_inverse": "identity",
    "source_parent_saved_xyz_euler_radians": r,
    "source_parent_saved_translation": t,
    "source_parent_saved_scale": s,
    "source_parent_trs_original_f32_bytes_little_endian_hex": {
        k: field_bytes("Object", pa, k, 3) for k in ("loc", "rot", "size")
    },
    "source_local_xyz_f32le_sha256": sha(xyz.tobytes()),
    "source_face_offsets_i32le_sha256": sha(offs.tobytes()),
    "source_face_corner_ids_i32le_sha256": sha(corner_ids.tobytes()),
    "artifact": {
        "name": STILL, "bytes": len(blob), "sha256": sha(blob), "vertices": nv,
        "polygon_faces": nf, "polygon_corners": nc, "scene_xyz_f64le_sha256": sha(basis_bytes),
        "scene_xyz_bounds_min": basis.min(axis=0).tolist(), "scene_xyz_bounds_max": basis.max(axis=0).tolist(),
    },
    "scene_basis_mapping": "column-vector Rz(saved rot.z) * uniform saved scale * local + saved translation; binary64 from original serialized binary32 inputs, not an evaluated Blender matrix",
    "geometry_scope": "no evaluated frame, visibility, living leaf or season, material or shading, soil contact, other habitat, whole-tree or app integration claim",
}
for name, payload in ((STILL, blob), ("original-weathered-litter.receipt.json", encoded(receipt))):
    path = dest/name
    with path.open("xb") as f:
        f.write(payload)
    assert path.read_bytes() == payload
