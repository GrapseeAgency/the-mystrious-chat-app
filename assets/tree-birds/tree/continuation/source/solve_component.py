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

from collections import OrderedDict
BVH_CACHE=OrderedDict()
def cached_tree(i,a):
 key=id(a[1])
 if key in BVH_CACHE:
  result=BVH_CACHE.pop(key);BVH_CACHE[key]=result;return result[1]
 result=build(i,a[1]);BVH_CACHE[key]=(a[1],result)
 while len(BVH_CACHE)>96:BVH_CACHE.popitem(last=False)
 return result
def hit(i,a,j,b):
 if np.any(a[2]>b[3]) or np.any(b[2]>a[3]):return False
 return bool(cached_tree(i,a).overlap(cached_tree(j,b)))

import itertools,time
OUT=Path(sys.argv[sys.argv.index("--")+1]);OUT.mkdir(exist_ok=True)
seeds=[next(i for i,r in enumerate(raw) if r["id"]==key) for key in ["388902806e51d33e2ea05f4d","bf0c78f57627febbfb57ad7d"]]
initial={}
for i in range(len(raw)):
 a=aim(i,(0,0,0));initial[i]=a
deltas={}
for i,r in enumerate(raw):
 o=r["o"];keys=o.data.shape_keys.key_blocks;n=len(o.data.vertices);arrays=[]
 for key in [keys["Basis"],keys["Midrib flex"],keys["Blade edge"]]:
  a=np.empty((n,3),dtype=np.float32);key.data.foreach_get("co",a.ravel());arrays.append(a)
 dm,de=arrays[1]-arrays[0],arrays[2]-arrays[0]
 assert np.max(np.abs(dm[526:534]))==0 and np.max(np.abs(de[526:534]))==0
 deltas[i]=(dm[:526]*float(o.scale.x),de[:526]*float(o.scale.x))
def candidate(i,params):
 p,r,y,m,e=params;row=raw[i];q=row["q"]@Euler(tuple(radians(x) for x in (p,r,y)),"XYZ").to_quaternion()
 dm,de=deltas[i];local=row["xyz"]+m*dm+e*de
 xyz=(local@np.array(q.to_matrix()).T+row["root"]).astype(np.float32)
 return (q,xyz,xyz.min(0),xyz.max(0))
def near(i):
 row=raw[i];return [j for _,j,dist in kd.find_range(row["root"],row["radius"]+max_radius+.03) if j!=i]
nearby={i:near(i) for i in range(len(raw))}
coarse=list(itertools.product((-24,0,24),repeat=3))
blockers=Counter()
for i in seeds:
 for deg in coarse:
  c=candidate(i,(*deg,0,0))
  if hit(i,c,seeds[1-seeds.index(i)],initial[seeds[1-seeds.index(i)]]):continue
  for j in nearby[i]:
   if j not in seeds and hit(i,c,j,initial[j]):blockers[j]+=1
ranked=sorted(blockers,key=lambda j:(min(np.linalg.norm(raw[j]["root"]-raw[i]["root"]) for i in seeds),-blockers[j]))
print("potential blockers",[(raw[j]["id"],blockers[j]) for j in ranked],flush=True)
opts=[(*deg,m,e) for deg in itertools.product(range(-24,25,12),repeat=3) for m,e in itertools.product((-1.,0.,1.),repeat=2)]
opts.sort(key=lambda x:sum(v*v for v in x[:3])+90*(x[3]**2+x[4]**2))
attempts=[];solution=None;states=0;deadline=time.monotonic()+300
for count in [4,6,8]:
 component=set(seeds+ranked[:count]);domains={}
 for i in component:
  allowed=[]
  for params in opts:
   c=candidate(i,params)
   if not any(hit(i,c,j,initial[j]) for j in nearby[i] if j not in component):
    allowed.append((params,c))
  domains[i]=allowed
 print("component",len(component),"domains",{raw[i]["id"]:len(v) for i,v in domains.items()},flush=True)
 cache={}
 def compatible(i,a,j,b):
  key=(i,a,j,b) if i<j else (j,b,i,a)
  if key not in cache:cache[key]=not hit(i,domains[i][a][1],j,domains[j][b][1])
  return cache[key]
 def solve(remaining,chosen):
  global states
  states+=1
  if time.monotonic()>deadline or states>100000:return None
  if not remaining:return chosen
  i=min(remaining,key=lambda k:(len(remaining[k]),0 if k in seeds else 1))
  for a in remaining[i]:
   new={};valid=True
   for j,values in remaining.items():
    if j==i:continue
    keep=[b for b in values if compatible(i,a,j,b)] if j in nearby[i] else values
    if not keep:valid=False;break
    new[j]=keep
   if valid:
    result=solve(new,{**chosen,i:a})
    if result is not None:return result
  return None
 if all(domains.values()):solution=solve({i:list(range(len(v))) for i,v in domains.items()}, {})
 attempts.append(dict(component=[raw[i]["id"] for i in component],domains={raw[i]["id"]:len(v) for i,v in domains.items()},states=states,solved=solution is not None))
 if solution is not None:break
 if time.monotonic()>deadline:break
changes=[];corrections={}
if solution is not None:
 for i,a in solution.items():
  params,c=domains[i][a];o=raw[i]["o"]
  corrections[raw[i]["id"]]=dict(rotationDegrees=params[:3],midribWeight=params[3],edgeWeight=params[4])
  if any(params):
   o.data=o.data.copy();o.rotation_quaternion=c[0]
   for label,value in [("Midrib flex",params[3]),("Blade edge",params[4])]:
    key=o.data.shape_keys.key_blocks[label];key.slider_min=-1;key.slider_max=1;key.value+=value
   changes.append(dict(id=raw[i]["id"],parameters=params,maxFlexDisplacementM=float(np.linalg.norm(params[3]*deltas[i][0]+params[4]*deltas[i][1],axis=1).max())))
 bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"corrected-1080.blend"),compress=True)
report=dict(solved=solution is not None,attempts=attempts,changes=changes,corrections=corrections,rotationBudgetAdditionalDegrees=24,shapeWeightBudget=1,stalkBasePreserved=True,scope="small component bounded coordinated poses; independent evaluated all-leaf recheck required")
(OUT/"component-solver.json").write_text(json.dumps(report,indent=2))
# Export exact original static facing to reproduce unchanged policy at surrounding dates.
(OUT/"base-facing.json").write_text(json.dumps({r["id"]:list(r["o"].get("static_local_facing_deg",[0,0,0])) for r in raw},indent=2))
print("solved",report["solved"],"changed",len(changes),flush=True)
