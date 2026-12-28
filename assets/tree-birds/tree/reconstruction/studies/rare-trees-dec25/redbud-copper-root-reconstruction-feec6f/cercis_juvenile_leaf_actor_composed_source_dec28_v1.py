"""Actual juvenile Cercis g1 source donor composition for corrected
actors. Explicit true cordate leaf and all seven mapped primary ribs,
original radius taper and actual host-root-preserving extended petiole.
Two source key states share exact topology, native relative morph is
linear between original open and folded endpoint geometry. No native."""
import math
import numpy as np
from cercis_juvenile_actual_leaf_material_petiole_extension_dec28_v1 import donor,p0
from cercis_juvenile_true_cordate_palmate_rib_surface_dec28_v1 import blade,actual_ribs
from audit_fagus_juvenile_lamina_explicit_center_fan_ribs_dec28_v3 import tube
def tube_faces(n,sides):
 out=[]
 for i in range(n-1):
  for k in range(sides):
   j=(k+1)%sides;out.append((i*sides+k,i*sides+j,(i+1)*sides+j,(i+1)*sides+k))
 out.append(tuple(range(sides-1,-1,-1)));out.append(tuple(range((n-1)*sides,n*sides)));return out
def compose(a,shift):
 p=p0();shift=np.asarray(shift,float);states=[];FS=None;categories=None
 for u,fold in ((0.,1.),(1.,.51)):
  V,T,P,R,_=donor(a,shift,fold=u);v=list(V);faces=[tuple(t) for t in T];names=['blade']*len(faces);blocks={'blade':(0,len(V))}
  def append(name,path,r,sides):
   off=len(v);T0=tube(path,r,sides);v.extend(T0);f=tube_faces(len(path),sides);faces.extend(tuple(off+i for i in q) for q in f);names.extend([name]*len(f));blocks[name]=(off,len(v))
  append('petiole',P,R,5)
  for name,path,r,sides,_ in actual_ribs(p,fold,True):
   if name=='petiole':continue
   append(name,path+shift,r,sides)
  if FS is None:FS=faces;categories=names
  elif FS!=faces or categories!=names:raise ValueError('actual same open and folded donor topology')
  states.append(np.asarray(v,dtype='<f4'))
 return states[0],states[1],FS,categories,blocks
def append_native_donor(p,a,shift,lin,slightly):
 """Optional source adapter for old Soup.pt/face. Old source Body tint
 colors sampled at actual true cordate source UV and new cell means.
 Native caller applies actual per-actor local opening key/geometry field."""
 O,C,F,cat,blocks=compose(a,shift);P=p0();S,Q,V=blade(P,1.);g=P['g'];colors=(lin('d8d0b7'),lin('fdf7e6'),lin('b5b58d'))
 color=[slightly(colors[0],colors[1],max(0,min(.96,.42+.23*math.sin(4*s+g)+.16*q+.13*math.sin(s*17+g)))) for s in S for q in Q]
 n,m=len(S),len(Q)
 for i in range(n-1):
  for j in range(m-1):
   ids=[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j];color.append(tuple(sum(color[k][l] for k in ids)/4 for l in range(4)))
 for name,(l,h) in blocks.items():
  if name=='blade':continue
  sides=5 if name=='petiole' else 3;cs=[colors[2],colors[1]] if name=='petiole' else [colors[1],colors[2]]
  for i in range((h-l)//sides):color.extend([cs[min(i,len(cs)-1)]]*sides)
 if len(color)!=len(O):raise ValueError('actual source color row count')
 ids=[p.pt(v,col,a0) for v,col,a0 in zip(O,color,C)]
 for q in F:p.face(tuple(ids[i] for i in q),0)
 return p
