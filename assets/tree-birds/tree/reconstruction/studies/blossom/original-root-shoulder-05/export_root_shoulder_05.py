"""Export exact stored Yoshino TRUNK and original Collar tongue 05.
python export_root_shoulder_05.py EXACT.blend audit_first_leader.py EMPTY_FOLDER
"""
import contextlib, hashlib, io, json, sys
from pathlib import Path
import numpy as np

AUDIT="6da83c65b8a51899390d22fe9359759983420f75cd4201e7fce17c3e9c166235"
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
def sha(b):return hashlib.sha256(b).hexdigest()
def f32(x):return np.array(x,dtype="<f4").tobytes()
if len(sys.argv)!=4 or sys.flags.optimize:raise SystemExit(__doc__)
source=Path(sys.argv[2]).read_bytes();assert sha(source)==AUDIT
g={}
with contextlib.redirect_stdout(io.StringIO()) as log:
    exec(compile(source,"<exact-published-first-leader-audit>","exec"),g)
as_read=json.loads(log.getvalue())
assert as_read["master_sha256"]==MASTER
names=("TRUNK","Collar tongue 05")
t=root=None
t=g["records"][names[0]]
root=g["object_record"](names[1])
assert [len(t[2]),len(t[4]),len(root[2]),len(root[4])]==[374,376,64,58]
assert root[5]==[["Rootflare | lower shoulder",57,7,"Rootflare | seat the six original shoulders"],
                 ["Rounded root grain",1,7,None]]
def links(a,b):
    p=g["alignments"](a[2],a[3],b[2],b[4],0)
    q=g["alignments"](a[2],a[3],b[2],b[4],1)
    return sorted((i,j,p[i,j],q[i,j]) for i,j in p.keys()&q.keys())
contacts={"root_edges_to_TRUNK_faces":links(root,t),"TRUNK_edges_to_root_faces":links(t,root)}
assert tuple(map(len,contacts.values()))==(2,8)
def graph(group,rec,expected):
    nodes,edges=g["graph"](rec[6][group])
    names={v["defaults"]["Name"] for v in nodes.values() if v["type"]=="GeometryNodeInputNamedAttribute"}
    assert expected<=names
    parsed=json.dumps([nodes,sorted(edges)],ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
    return {"original_group":group,"nodes":len(nodes),"links":len(edges),"source_field_names":sorted(names),
            "canonical_graph_sha256":sha(parsed)}
graphs=[graph("Rootflare | seat the six original shoulders",root,{"yd_flare_root_guide","yd_flare_tongue_delta"}),
        graph("Rootflare | true root shoulder profile",t,{"yd_flare_slot_a","yd_flare_slot_b","yd_flare_span"})]
out=Path(sys.argv[3]);assert out.is_dir() and not out.is_symlink() and not any(out.iterdir())
obj_names=("TRUNK","Collar_tongue_05")
lines=["# Original Yoshino R11 stored wood root-shoulder detail. No materials, no coordinate changes."]
shift=1
for title,rec in zip(obj_names,[t,root]):
    lines.append("o "+title)
    lines.extend("v "+" ".join(format(x,".9g") for x in v) for v in rec[2])
    lines.extend("f "+" ".join(str(int(i)+shift) for i in f) for f in rec[4])
    shift+=len(rec[2])
b=("\n".join(lines)+"\n").encode("ascii")
def parse(data):
    rows={}
    for l in data.decode("ascii").splitlines():
        k,*parts=l.split(" ")
        if k=="#":continue
        if k=="o":
            key=parts[0]
            assert key in obj_names and key not in rows
            rows[key]=[[],[]]
        elif k=="v":rows[key][0].append([float(x) for x in parts])
        elif k=="f":rows[key][1].append(tuple(int(x) for x in parts))
        else:raise ValueError(k)
    return rows
rows=parse(b)
objects={}
shift=1
for name,obj,rec in zip(names,obj_names,(t,root)):
    xyz,fs=rows[obj]
    assert f32(xyz)==f32(rec[2]) and fs==[tuple(int(i)+shift for i in f) for f in rec[4]]
    shift+=len(rec[2])
    objects[name]={"obj_group":obj,"points":len(xyz),"faces":len(fs),"positions_f32_sha256":sha(f32(xyz)),
                   "bbox_scene_units":[np.min(xyz,axis=0).tolist(),np.max(xyz,axis=0).tolist()]}
name="Yoshino-R11-root-shoulder-05.obj"
receipt={"scope":"SELECTED original stored pre-modifier wood root detail, not evaluated, posed or all-six root flare",
         "master_commit":as_read["master_commit"],"master_sha256":MASTER,"objects":objects,
         "source_modifier_graphs":graphs,"strict_tri_quad_contact_both_diagonal_results":contacts,
         "coordinates":"original Blender XYZ, no offsets, reorientation or scaling",
         "excluded_other_shoulders":"00–04 intentionally not included; no independently witnessed stored contact in this study",
         "artifact":{"name":name,"bytes":len(b),"sha256":sha(b)},"native_render_app_claim":False}
for k,raw in ((name,b),("root-shoulder-05.receipt.json",(json.dumps(receipt,ensure_ascii=False,sort_keys=True,
                                                                  allow_nan=False,indent=2)+"\n").encode())):
    p=out/k
    with p.open("xb") as fd:fd.write(raw)
    assert p.read_bytes()==raw
