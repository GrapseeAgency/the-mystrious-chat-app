"""Constrained facing fit for a static editable Tree snapshot.

No moved sockets, resized leaves, deleted blades or claims about motion.
"""
from collections import Counter
import json
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Euler
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import numpy as np

scene=bpy.context.scene
graph=bpy.context.evaluated_depsgraph_get()
raw=[]
for o in scene.objects:
    if o.get("kind")!="source-leaf":
        continue
    obj=o.evaluated_get(graph)
    mesh=obj.data
    xyz=np.empty((len(mesh.vertices),3),dtype=np.float32)
    mesh.vertices.foreach_get("co",xyz.ravel())
    mesh.calc_loop_triangles()
    tr=np.empty((len(mesh.loop_triangles),3),dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices",tr.ravel())
    tr=tr[np.all(tr<526,axis=1)]
    assert len(tr)==945
    xyz=xyz[:526]*float(obj.scale.x)
    radius=float(np.linalg.norm(xyz,axis=1).max())
    raw.append({"o":o,"xyz":xyz,"tr":tr.tolist(),"root":np.asarray(obj.location,dtype=float),
                "q":obj.rotation_quaternion.copy(),"radius":radius,"id":o["source_organ_id"]})
raw.sort(key=lambda r:r["id"])
kd=KDTree(len(raw))
for i,r in enumerate(raw):kd.insert(r["root"],i)
kd.balance()
max_radius=max(r["radius"] for r in raw)
neighbors=[]
for i,r in enumerate(raw):
    neighbors.append([j for _,j,d in kd.find_range(r["root"],r["radius"]+max_radius)
                      if j!=i and d<=r["radius"]+raw[j]["radius"]])

def aim(i,degs):
    r=raw[i]
    q=r["q"] @ Euler(tuple(radians(x) for x in degs),"XYZ").to_quaternion()
    xyz=(r["xyz"]@np.array(q.to_matrix()).T+r["root"]).astype(np.float32)
    return q,xyz,xyz.min(0),xyz.max(0)

def build(i, xyz):
    return BVHTree.FromPolygons(xyz.tolist(),raw[i]["tr"],all_triangles=True,epsilon=0)

def hit(i, a, j, b):
    if np.any(a[2]>b[3]) or np.any(b[2]>a[3]):return False
    aa=a[4] if len(a)>4 else build(i,a[1])
    bb=b[4]
    return bool(aa.overlap(bb))

options=[(0,0,0)]+[(p,r,y) for p in (-72,-54,-36,-18,0,18,36,54,72)
                           for r in (-42,-21,0,21,42) for y in (-72,-48,-24,0,24,48,72) if (p,r,y)!=(0,0,0)]
def mobility(deg):
    p,r,y=deg
    return p*p+1.25*r*r+1.1*y*y
options.sort(key=mobility)
ordered=sorted(range(len(raw)),key=lambda i:(-len(neighbors[i]),raw[i]["id"]))
committed={}
chosen={}
for i in ordered:
    opts=[j for j in neighbors[i] if j in committed]
    q=None
    winner=None
    for deg in options:
        candidate=aim(i,deg)
        if not any(hit(i,candidate,j,committed[j]) for j in opts):
            q=candidate
            winner=deg
            break
    if q is None:
        q=aim(i,(0,0,0))
        winner=(0,0,0)
    committed[i]=(*q,build(i,q[1]))
    chosen[i]=winner
for round_no in range(2):
    pair_set=set()
    for i,a in committed.items():
        for j in neighbors[i]:
            if j>i and hit(i,a,j,committed[j]):
                pair_set.add((i,j))
    if not pair_set:break
    degree=Counter(k for pair in pair_set for k in pair)
    for i,_ in degree.most_common():
        old=committed[i];best_deg=chosen[i];best=old
        least=sum(hit(i,old,j,committed[j]) for j in neighbors[i])
        if not least:continue
        for deg in options:
            candidate=aim(i,deg)
            errors=sum(hit(i,candidate,j,committed[j]) for j in neighbors[i])
            if errors<least:
                best=(*candidate,build(i,candidate[1]))
                least=errors;best_deg=deg
            if errors==0:break
        committed[i]=best;chosen[i]=best_deg
# A tight pair can require both leaves to turn together. Compute each
# feasible domain against its fixed neighbors before trying joint choices.
def feasible(i,ignore):
    answers=[]
    for deg in [chosen[i]]+options:
        trial=aim(i,deg)
        if not any(hit(i,trial,k,committed[k]) for k in neighbors[i] if k!=ignore):
            answers.append((deg,(*trial,build(i,trial[1]))))
    return answers
for _ in range(3):
    changed=False
    for i in ordered:
        for j in neighbors[i]:
            if j<=i or not hit(i,committed[i],j,committed[j]):continue
            left,right=feasible(i,j),feasible(j,i)
            pairs=((da,a,db,b) for da,a in left for db,b in right)
            good=next(((da,a,db,b) for da,a,db,b in pairs if not hit(i,a,j,b)),None)
            if good:
                chosen[i],committed[i],chosen[j],committed[j]=good
                changed=True
    if not changed:break
dense=sorted([(p,r,y) for p in range(-72,73,9) for r in range(-42,43,7) for y in range(-72,73,9)],key=mobility)
for i in ordered:
    for j in neighbors[i]:
        if j<=i or not hit(i,committed[i],j,committed[j]):continue
        initial=options
        options=dense
        left,right=feasible(i,j),feasible(j,i)
        options=initial
        good=next(((da,a,db,b) for da,a in left for db,b in right if not hit(i,a,j,b)),None)
        if good:
            chosen[i],committed[i],chosen[j],committed[j]=good
remaining=[]
for i,a in committed.items():
    for j in neighbors[i]:
        if j>i and hit(i,a,j,committed[j]):
            remaining.append([raw[i]["id"],raw[j]["id"]])
for i,r in enumerate(raw):
    q=committed[i][0]
    assert (np.asarray(r["o"].location)-r["root"]).dot(np.asarray(r["o"].location)-r["root"])==0
    r["o"].rotation_quaternion=q
    r["o"]["static_local_facing_deg"]=list(chosen[i])
out=Path(sys.argv[sys.argv.index("--")+1])
report={"day":scene["source_day"],"positive_blades":len(raw),"adjusted":sum(d!=(0,0,0) for d in chosen.values()),
        "rotation_budget_deg":{"pitch":72,"roll":42,"yaw":72},"remaining_pairs":remaining,
        "scope":"single static pose; angles constrained; no moving attachments, scale, or dropping blades"}
out.with_suffix(".facing.json").write_text(json.dumps(report,indent=2)+"\n")
print(f"Day {report['day']}: changed {report['adjusted']} orientations, {len(remaining)} pairs remain",flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
