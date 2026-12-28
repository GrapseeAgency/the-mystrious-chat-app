"""Existing Fagus g1 explicit blade, actual seven paired primary rib paths,
midrib, fine marginal hair identities and unchanged original 3-ring
petiole. Exact open/fold endpoint topology, original source radius and
current individual opening clock. No native scene or altered actor IDs."""
import math
import numpy as np
from fagus_juvenile_lamina_explicit_center_fan_ribs_dec28_v3 import mesh,attached_ribs
from fagus_juvenile_lamina_vein_aligned_surface_dec28_v1_1 import params,shape,sample_grid,cohort_width_scale
from audit_fagus_juvenile_lamina_explicit_center_fan_ribs_dec28_v3 import tube
from cercis_juvenile_leaf_actor_composed_source_dec28_v1 import tube_faces
def compose():
 p=params(1);L=p['L'];W=p['W']*cohort_width_scale()[0];states=[];oldf=None;oldname=None
 for fold in (1.,.51):
  S,Q,g=sample_grid(p,W,fold);V,T=mesh(S,Q,g);v=list(V);faces=[tuple(t) for t in T];names=['blade']*len(faces);blocks={'blade':(0,len(V))}
  def append(name,path,r,sides):
   off=len(v);T0=tube(path,r,sides);v.extend(T0);f=tube_faces(len(path),sides);faces.extend(tuple(off+i for i in q) for q in f);names.extend([name]*len(f));blocks[name]=(off,len(v))
  mid=shape(p,.001,0.,fold,W);root=p['R'];P=np.asarray([root,root+.56*(mid-root)+p['v']*.001,mid]);append('petiole',P,np.array([L*.013,L*.011,L*.0075]),5)
  for name,path,r,sides,scope in attached_ribs(p,W,fold):append(name,path,r,sides)
  if oldf is None:oldf=faces;oldname=names
  elif oldf!=faces or oldname!=names:raise ValueError('exact same source opened/folded mesh topology')
  states.append(np.asarray(v,dtype='<f4'))
 return states[0],states[1],oldf,oldname,blocks
