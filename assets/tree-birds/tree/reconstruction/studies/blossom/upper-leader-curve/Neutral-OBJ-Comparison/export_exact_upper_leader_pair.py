"""Offline OBJ original-versus-v1 source comparison; no Blender.
Usage: python export_exact_upper_leader_pair.py EXACT.blend audit_first_leader.py exact-delta.json existing-empty-dir
"""
import contextlib
import hashlib
import io
import json
import sys
from pathlib import Path
import numpy as np

A="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
D="8e6acd10028f3f0ad0f24a5b76de1e2dc0f788c8c9dfaaf28f78d62c66b3a524"
def hash_(b):return hashlib.sha256(b).hexdigest()
def f32(p):return np.asarray(p,dtype="<f4").tobytes()
if sys.flags.optimize or len(sys.argv)!=5:raise SystemExit(__doc__)
q=Path(sys.argv[2]).read_bytes()
raw=Path(sys.argv[3]).read_bytes()
assert hash_(q)==A and hash_(raw)==D
d=json.loads(raw)
g={}
with contextlib.redirect_stdout(io.StringIO()) as s:
    exec(compile(q,"<pinned original stored-cage audit>","exec"),g)
a=json.loads(s.getvalue())
assert a["master_sha256"]==d["source_master_sha256"] and a["master_commit"]==d["source_commit"]
names=[g["ROOT"],g["COLLAR"],g["SCION"]]
titles=["TRUNK_original","first_leader_living_cortex_original","apical_scion"]
assert d["exact_source_object"]==names[2]
points=[g["records"][n][2] for n in names]
faces=[g["records"][n][4] for n in names]
assert [len(v) for v in points]==[374,176,66] and [len(f) for f in faces]==[376,156,56]
before=points[2]
after=before.copy()
assert hash_(f32(before))==d["exact_stored_source_xyz_f32_sha256"]
assert [r["index"] for r in d["position_delta"]]==list(range(33,55))
for r in d["position_delta"]:
    i=r["index"]
    assert f32(before[i])==f32(r["original_xyz"])
    after[i]=r["candidate_xyz"]
assert hash_(f32(after))==d["candidate_stored_xyz_f32_sha256"]
assert np.flatnonzero(np.any(after!=before,axis=1)).tolist()==list(range(33,55))
def obj(vs,phase):
    lines=["# Yoshino R11 stored wood cage, "+phase+". No materials, renderer, or axis remapping."]
    offset=1
    for title,v,fs in zip(titles,vs,faces):
        lines.append("o "+title)
        lines.extend("v "+" ".join(format(x,".9g") for x in row) for row in v)
        lines.extend("f "+" ".join(str(int(i)+offset) for i in face) for face in fs)
        offset+=len(v)
    return ("\n".join(lines)+"\n").encode("ascii")
def attest(b,vs):
    # Round-trip exactly the artifact bytes, not only its in-memory operands.
    offset=1; r=[]; e=[]; title=None; observed=[]
    def accept():
        nonlocal offset
        if title is None:return
        i=len(observed); v=vs[i]
        assert title==titles[i] and f32(r)==f32(v)
        assert e==[tuple(int(k)+offset for k in f) for f in faces[i]]
        observed.append({"source_object":names[i],"vertices":len(r),"polygons":len(e),
                         "vertex_positions_sha256_f32":hash_(f32(r))})
        offset+=len(r)
    for line in b.decode("ascii").splitlines():
        t=line.split(" ")
        if t[0]=="#":continue
        if t[0]=="o":
            accept(); r=[];e=[]; title=t[1]
        elif t[0]=="v":r.append([float(x) for x in t[1:]])
        elif t[0]=="f":e.append(tuple(map(int,t[1:])))
        else:raise ValueError("unrecognized OBJ record")
    accept()
    assert len(observed)==3
    return observed
out=Path(sys.argv[4])
assert out.is_dir() and not out.is_symlink() and not any(out.iterdir())
receipt={"scope":"Stored wood cage comparison, not evaluated geometry or material appearance",
         "source_master_sha256":a["master_sha256"],"source_master_commit":a["master_commit"],
         "published_delta_commit":"80c11379ce73337d03941226d0cef2ecec47e619",
         "exact_delta_sha256":D,"position_basis":"unchanged original Blender XYZ; no recentering/rotation/scale",
         "changed_scion_vertex_ids_zero_based":list(range(33,55)),"files":{}}
pending={}
for name,v,phase in (("Yoshino-upper-leader-original.obj",points,"original"),
                     ("Yoshino-upper-leader-v1.obj",points[:2]+[after],"unapplied source-delta v1")):
    b=obj(v,phase)
    receipt["files"][name]={"sha256":hash_(b),"bytes":len(b),"exact_roundtrip":attest(b,v)}
    pending[name]=b
pair=list(receipt["files"].values())
assert pair[0]["exact_roundtrip"][:2]==pair[1]["exact_roundtrip"][:2]
pending["upper-leader-obj.receipt.json"]=(json.dumps(receipt,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
for name,b in pending.items():
    path=out/name
    with path.open("xb") as f:f.write(b)
    assert path.read_bytes()==b
