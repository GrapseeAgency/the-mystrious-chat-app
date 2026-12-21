"""Export exact noncollapsed saved Yoshino wood cages at four original clock anchors.

Usage: python export_original_wood_age_anchors.py EXACT.blend audit_first_leader.py EMPTY_DIR
Requires Python 3.11+, NumPy, zstandard. No Blender, network or source mutation.
"""
from bisect import bisect_left
from collections import Counter
import contextlib
import gzip
import hashlib
import io
import json
from pathlib import Path
import struct
import sys

import numpy as np

MASTER = "ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
AUDIT = "6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
ADULT = "46bd11f602bcb2717f8701a71c013f18f5c17d5c"
ANCHORS = (
    ("f0001", 1., (1, 1502, 0)),
    ("f0049", 49., (1, 0, 1502)),
    ("f0454", 454., (5, 5, 1493)),
    ("f0859-subframe", 859.2738037109375, (331, 58, 1114)),
)
CLASSES = ("exact_exported", "exact_single_point", "off_key_same_single_point")
_ALLOWED_OBJECT_ACTIONS = {
    ('modifiers["Uneven cambium"].strength', 0),
    ('modifiers["Annual wood | spring and summer"].strength', 0),
}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def loaded(src):
    g = {}
    with contextlib.redirect_stdout(io.StringIO()) as report:
        exec(compile(src, "<pinned original R11 source reader>", "exec"), g)
    return g, json.loads(report.getvalue())

def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]

def halfopen_ranges(rows):
    runs = []
    for n in rows:
        if runs and n == runs[-1][1]:
            runs[-1][1] += 1
        else:
            runs.append([n, n+1])
    return runs

if sys.flags.optimize or len(sys.argv) != 4:
    raise SystemExit(__doc__)
helper = Path(sys.argv[2]).read_bytes()
assert sha(helper) == AUDIT
dest = Path(sys.argv[3])
assert dest.is_dir() and not dest.is_symlink() and not any(dest.iterdir())
g, base = loaded(helper)
assert base["master_sha256"] == MASTER
P, U, L, B, O, I, S = (g[k] for k in ("p","ub","lb","nodes","offset","intr","lit"))
data, ptrs, dna = g["data"], g["ptrs"], g["D"]
coll, = [b[-1] for b in g["blocks"] if b[0] == b"GR\0\0" and g["name"]("Collection", b[-1]) == "GR01 Woody organs"]
assert not L(coll, "Collection", "children") and not P("ID", coll + O("Collection", "id"), "lib")
assert I(coll, "Collection", "flag", "B") == 0
ids = [P("CollectionObject", a, "ob") for _, a in B(L(coll, "Collection", "gobject"), "CollectionObject")]
assert len(ids) == len(set(ids)) == 1503
names = [g["targetid"](p)[2:] for p in ids]
assert names[0] == "TRUNK" and len(set(names)) == len(ids)
pinned_ids = set(ids)
g["blocks"] = [b for b in g["blocks"] if b[0] == b"OB\0\0" and b[2] in pinned_ids]
bezt_stride = dna["BezTriple"][0]
bezt_value = O("BezTriple", "vec") + 12
bezt_ipo = O("BezTriple", "ipo")

def action(typ, address):
    ad = U(P(typ, address, "adt"))
    if not ad:
        return ()
    assert not L(ad,"AnimData","nla_tracks") and not L(ad,"AnimData","drivers")
    ac = U(P("AnimData", ad, "action"))
    if not ac:
        return ()
    assert not P("ID", ac+O("bAction","id"), "lib") and I(ac, "bAction", "layer_array_num") == 0
    return tuple(B(L(ac,"bAction","curves"),"FCurve"))

def curve_name(f):
    return S(U(P("FCurve",f,"rna_path")),100), I(f,"FCurve","array_index")

def anchor_support(keys, frame, times):
    # Stock v4.3.2 do_mesh_key divides ctime by 100 in binary32 before noncyclic setkeys.
    j = bisect_left(keys, (frame, -float("inf")))
    if j == 0 or j == len(keys) or keys[j][0] == frame:
        y = keys[min(j,len(keys)-1)][1]
        clock = (y,y)
    else:
        # The clean original linear F-Curve cannot exceed these adjacent endpoint values.
        # Nonconstant clock intervals are used only to prove single-point absence, never
        # to create an interpolated surface.
        clock = tuple(sorted((keys[j-1][1],keys[j][1])))
    lo, hi = (min(times[-1],max(times[0],f32(y/100.))) for y in clock)
    a, b = bisect_left(times,lo), bisect_left(times,hi)
    return (a if times[a] == lo else a-1), b, lo == hi and times[a] == lo, clock

def raw_key(kb,nv):
    blk = ptrs[P("KeyBlock",kb,"data")]
    assert blk[1] == 12*nv
    xyz = np.frombuffer(data,dtype="<f4",count=3*nv,offset=blk[-1]).reshape(nv,3)
    assert np.isfinite(xyz).all()
    return xyz

def collapsed(x):
    bits = x.view("<u4")
    return bool(np.all(bits == bits[0]))

def collapsed_corners(x):
    return bool(np.all(x == x[0]))

results = {label: {"classes": {k:[] for k in CLASSES}, "positions": [], "faces": [], "parts": [], "next_vertex":0}
           for label,_,_ in ANCHORS}
clock_hashes = []
for idx,name in enumerate(names):
    o,m,v,edges,faces,mods,_ = g["object_record"](name)
    nv = len(v)
    assert not I(o,"Object","shapeflag","B") & 1     # OB_SHAPE_LOCK
    assert not L(o,"Object","constraints")
    assert {curve_name(f) for _,f in action("Object",o)} <= _ALLOWED_OBJECT_ACTIONS
    k = U(P("Mesh",m,"key"))
    assert k and not P("ID",k+O("Key","id"),"lib")
    assert I(k,"Key","type","h") == 0 and I(k,"Key","elemsize") == 12
    assert P("Key",k,"from") == P("Object",o,"data")
    keyblocks = [h for _,h in B(L(k,"Key","block"),"KeyBlock")]
    assert len(keyblocks) >= 2 and all(I(h,"KeyBlock","type","h") == 0 and I(h,"KeyBlock","totelem") == nv for h in keyblocks)
    times = [I(h,"KeyBlock","pos","f") for h in keyblocks]
    assert times[0] == 0. and all(b>a for a,b in zip(times,times[1:]))
    (_,f), = action("Key",k)
    assert curve_name(f) == ("eval_time",0) and I(f,"FCurve","extend","h") == 0
    assert not I(f,"FCurve","flag","h") & ((1<<4)|(1<<10))  # not muted or disabled
    assert not L(f,"FCurve","modifiers") and not P("FCurve",f,"driver") and not P("FCurve",f,"fpt")
    ptr = U(P("FCurve",f,"bezt"))
    nt = I(f,"FCurve","totvert")
    assert ptr and nt > 1
    assert all(data[ptr+bezt_stride*j+bezt_ipo] == 1 for j in range(nt))
    keys = [struct.unpack_from("<2f",data,ptr+bezt_stride*j+bezt_value) for j in range(nt)]
    assert all(np.isfinite(x) for p in keys for x in p) and all(b[0]>a[0] for a,b in zip(keys,keys[1:]))
    clock_hashes.append(sha(b"".join(struct.pack("<f",t) for t in times) +
                            b"".join(struct.pack("<2f",*p) for p in keys)))
    for label,frame,_ in ANCHORS:
        piece = results[label]
        a,b,exact,clock = anchor_support(keys,frame,times)
        assert 0 <= a <= b < len(keyblocks)
        x = raw_key(keyblocks[a],nv)
        if not exact:
            # No off-key noncollapsed input is admitted. Even a collapsed-but-shifting
            # point is held unless every possible bracketing saved XYZ byte is unchanged.
            assert collapsed(x) and all(x.tobytes()==raw_key(keyblocks[j],nv).tobytes() for j in range(a+1,b+1)), (label,name,a,b)
            piece["classes"]["off_key_same_single_point"].append(idx)
        elif collapsed(x):
            assert a == b
            piece["classes"]["exact_single_point"].append(idx)
        else:
            assert a == b and not collapsed_corners(x)
            piece["classes"]["exact_exported"].append(idx)
            start = piece["next_vertex"]
            part = {"source_object": name, "source_part":idx, "anchor_eval_time":clock[0],
                    "saved_key_name":S(keyblocks[a]+O("KeyBlock","name"),64), "saved_key_position_f32":times[a],
                    "saved_xyz_sha256":sha(x.tobytes()),"vertex_start":start,"vertices":nv,"polygons":len(faces)}
            piece["parts"].append(part)
            piece["positions"].append(x)
            for face in faces:
                assert 3 <= len(face) <= 255
                piece["faces"].append((tuple(int(i)+start for i in face),idx))
            piece["next_vertex"] += nv

def publish_bytes(name,raw):
    with (dest/name).open("xb") as f:
        f.write(raw)
    assert (dest/name).read_bytes() == raw

receipt = {
    "scope":"Original stored pre-modifier Yoshino wood source at fixed original local-clock anchors; not measured Blender visibility, assembly/contact, appearance, or any whole living-tree pose",
    "source_master_commit":base["master_commit"],"source_master_sha256":MASTER,"source_reader_sha256":AUDIT,
    "source_collection":"01 Woody organs","source_part_count":1503,
    "source_parts_same_zero_based_order_as_published_adult_endpoint_catalog_at":ADULT,
    "per_part_clock_sha256_input":"little-endian original KeyBlock position float32 array followed by original action (frame,value) float32 pairs, one SHA per wood source part",
    "per_part_clock_sha256_of_ascii_concatenated_hashes":sha("".join(clock_hashes).encode("ascii")),
    "stock_key_basis": "v4.3.2 do_mesh_key computes float32 eval_time / 100; noncyclic setkeys clamps outside support and copies an exact KEY_LINEAR block. Off-key substitution is never used.",
    "scope_omissions": ["native modifier or Geometry Nodes outputs","nursery roles, later root/fan/art extra collections","living foliage, flowers, materials, birds or terrain","tested native visibility, physically seated branches, full rendered tree or app delivery"],
    "frames":[]
}
files=[]
for label,frame,count in ANCHORS:
    a=results[label]
    z={k:len(v) for k,v in a["classes"].items()}
    assert tuple(z[k] for k in CLASSES)==count and sum(z.values())==len(ids)
    assert sorted(i for v in a["classes"].values() for i in v)==list(range(len(ids)))
    xyz=np.concatenate(a["positions"]).astype("<f4")
    nf=len(a["faces"])
    nv=len(xyz)
    h=(f"ply\nformat binary_little_endian 1.0\ncomment Yoshino R11 original pre-modifier saved wood cages at authored clock anchor {frame}\n"
       f"element vertex {nv}\nproperty float x\nproperty float y\nproperty float z\n"
       f"element face {nf}\nproperty list uchar int vertex_indices\nproperty ushort source_part\nend_header\n").encode()
    fs=b"".join(struct.pack("<B"+"i"*len(loop)+"H",len(loop),*loop,part) for loop,part in a["faces"])
    ply=h+xyz.tobytes()+fs
    blob=gzip.compress(ply,compresslevel=9,mtime=0)
    name=f"Yoshino-R11-original-wood-age-{label}.ply.gz"
    receipt["frames"].append({"source_clock_frame":frame,"artifact":name,"gzip_bytes":len(blob),"gzip_sha256":sha(blob),
        "ply_bytes":len(ply),"ply_sha256":sha(ply),"vertices":nv,"polygons":nf,
        "original_xyz_min_max_scene_units":[xyz.min(0).tolist(),xyz.max(0).tolist()],
        "classification_counts":z,
        "classification_source_part_indices_in_half_open_ranges":{k:halfopen_ranges(v) for k,v in a["classes"].items()},
        "exact_exported_original_parts":a["parts"]})
    files.append((name,blob))
for name,blob in files:
    publish_bytes(name,blob)
publish_bytes("original-wood-age-anchors.receipt.json",json.dumps(receipt,ensure_ascii=False,allow_nan=False,indent=2,sort_keys=True).encode()+b"\n")
