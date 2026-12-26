import sys,json
import numpy as np
from root_r4_actual_section_read import B,P,read_actual,metrics
k=sys.argv[1];keys,old,roots,rids,trunk,hosts,meta,dense,off,flat,x,y=read_actual(k)
from exact_local_crossing import local_face_triangles
import rounded_buttress_geometry_retained_lower as geom
src=keys[19];older=old[19];tri,fs=local_face_triangles(len(src),off,flat,rids,trunk[:9][trunk[:9]>=0])
ss=(B/'paired-fine-root-garden-r3-source-study/exact_local_crossing.py').read_text();ns={};exec(compile(ss[:ss.index(' return {"local_triangles"')]+''' return [(int(i),int(j),int(f[i]),int(f[j])) for i,j in ij[hit]]\n''','exact-hit','exec'),ns)
labels={}
for rt in roots:
 for nm in ("rings","collars"):
  for j,row in enumerate(rt[nm]):
   for v,z in enumerate(row):labels[z]=(rt["axis"],nm,j,v)
for j,row in enumerate(trunk):
 for v in row:
  if v>=0:labels[v]=(0,"trunk",j,0)
out,_=geom.reshape(src,older,roots,meta,1.,k,first_blend=0)
hits=ns["screen"](out,tri,fs)
from collections import Counter
co=Counter()
for i,j,a,b in hits:
 z=[[labels.get(int(v),(-1,"other",-1,-1)) for v in r] for r in tri[[i,j]]];q=[tuple(sorted({(t[0],t[1],t[2]) for t in r})) for r in z];co[tuple(q)]+=1
for q,n in co.items():print(n,q)
