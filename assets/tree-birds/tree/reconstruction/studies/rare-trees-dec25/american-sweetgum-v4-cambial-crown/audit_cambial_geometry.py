#!/usr/bin/env python3
"""Source-only reproducible cambial topology, seat and root checks. No Blender."""
import argparse,collections,gc,json,os,time
from pathlib import Path
import numpy as np
from botanical_presets import SPEC
from cambial_geometry import CambialPlant,land_z,mix,norm,sub
from botanical_geometry import lamina
EXPECT={"sweetgum":{"axes":5865,"vertices":290447,"faces":308379,"edges":598824,"leaves":49737},
        "ginkgo":{"axes":19092,"vertices":529964,"faces":572794,"edges":1102756,"leaves":82374}}
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 a=argparse.ArgumentParser();a.add_argument("--species",choices=tuple(EXPECT),required=True);q=a.parse_args();c=EXPECT[q.species]
 os.sched_setaffinity(0,[min(os.sched_getaffinity(0))])
 plant=CambialPlant(SPEC[q.species]);w=plant.witness()
 need((w["axes"],w["total_wood_vertices"],w["faces"])==(c["axes"],c["vertices"],c["faces"]) and w["welded_parent_sockets"]==c["axes"]-1,"exact authored scaffold")
 old,oldrep=plant.source.organs();new,newrep=plant.organs();need(len(old)==len(new)==c["leaves"] and len(oldrep)==len(newrep),"exact original organ roster")
 need(all(all(o[k]==n[k] for k in o if k!="host") and 0<=n["host"]<plant.n_verts for o,n in zip(old+oldrep,new+newrep)),"stable donor identity, support and timing")
 donor_dims=[]
 for i in range(4):
  vs,fs,roles=lamina(q.species,i);v=np.array(vs);donor_dims.append({"variant":i,"local_bounds_m":[v.min(axis=0).tolist(),v.max(axis=0).tolist()]})
 del old,oldrep,new,newrep
 edges=collections.Counter();orientation=collections.Counter();parent=list(range(plant.n_verts))
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for f in plant.faces:
  need(len(f)>=3 and len(set(f))==len(f),"duplicate face vertex")
  for i,v in enumerate(f):
   z=f[(i+1)%len(f)];k=(v,z) if v<z else (z,v);edges[k]+=1;orientation[k]+=1 if v<z else -1
   x,y=find(v),find(z)
   if x!=y:parent[y]=x
 E=len(edges);need(E==c["edges"] and all(v==2 for v in edges.values()) and all(v==0 for v in orientation.values()) and
  len({find(x) for x in range(plant.n_verts)})==1 and plant.n_verts-E+len(plant.faces)==2,"not one closed oppositely oriented welded surface")
 del edges,orientation,parent;gc.collect()
 ages=[];roots=[];clearance=collections.defaultdict(list)
 for age in (0.,.22,.55,1.):
  t=time.monotonic();xyz=plant.wood(age);need(xyz.shape==(plant.n_verts,3) and np.all(np.isfinite(xyz)),"unstable age geometry")
  ages.append({"age":age,"bounds":[xyz.min(axis=0).tolist(),xyz.max(axis=0).tolist()],"wall_s":round(time.monotonic()-t,3)})
  if age!=1:continue
  cc,ww,uu,vv=plant._cached_state
  for b in plant.axes[1:]:
   inds=plant._dense[plant.offset[b.id]:plant.offset[b.id]+b.sides]
   if b.order==-1:
    ids=plant._dense[plant.offset[b.id]:plant.offset[b.id]+b.rings*b.sides]
    tip=xyz[ids[-b.sides:][ids[-b.sides:]>=0]];near=xyz[ids[:b.sides*5][ids[:b.sides*5]>=0]]
    buried=max(float(v[2])-land_z(float(v[0]),float(v[1])) for v in tip);visible=max(float(v[2])-land_z(float(v[0]),float(v[1])) for v in near)
    need(buried<-.035 and visible>.025,"root not visible and embedded");roots.append({"axis":b.id,"tip_max_above_ground_m":buried,"shoulder_max_above_ground_m":visible})
   if b.order not in (-1,1,2,3):continue
   par=plant.axes[b.parent];k,j,z,x=plant.sockets[b.id];kf=k+z*.5
   socket=plant._sample(par,kf,j+x*.5,1.,cc,ww,uu,vv);i=min(par.rings-2,int(kf));pc=mix(cc[par.id][i],cc[par.id][i+1],kf-i)
   out=np.array(norm(sub(socket,pc)));r=ww[b.id][0]
   if r>1e-7:
    v=float(np.min((xyz[inds[inds>=0]]-np.array(socket))@out)/r)
    need(v>-.10,"actual structural collar neck reenters parent cambial tangent plane")
    clearance[b.order].append(v)
 need(len(roots)==7,"each root independently measured")
 print(json.dumps({"scope":"Pure authored source mesh checks only; no appearance, intersection-free proof across continuous age, native rendering or app claim.",
  "species":q.species,"topology":w,"closed_edges":E,"boundary_edges":0,"connected_components":1,"euler":2,
  "stable_leaf_records":c["leaves"],"leaf_donor_local_dimensions":donor_dims,"age_geometry":ages,"individual_roots":roots,
  "structural_neck_clearance_over_radius":{str(k):{"count":len(v),"min":min(v),"median":float(np.median(v))} for k,v in clearance.items()}},sort_keys=True,indent=2))
if __name__=="__main__":main()
