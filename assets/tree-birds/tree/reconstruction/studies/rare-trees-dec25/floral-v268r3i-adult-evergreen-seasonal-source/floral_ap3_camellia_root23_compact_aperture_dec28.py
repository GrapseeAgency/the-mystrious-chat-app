"""Actual remaining young positive-grade Camellia root2/3 parent
apertures. Restore real source bole skin rather than shrinking a painted
collar. Preserve original root cross-section and old actual tissue points.
A local candidate only: f115 and original actual hole IDs."""
from copy import copy
from floral_ap3_camellia_root6_compact_aperture_dec28 import compact_skin as root6
from floral_ap3_camellia_shallow_root_crest_v2_dec28 import shallow_crest

def compact(s,i,rend):
 s0=s;s=copy(s0);s.descriptors=list(s0.descriptors);ids={d:j for j,d in enumerate(s.descriptors)}
 h=next(h for h in s.plans[0]['holes']if h['child']==i);c=h['j0'];r0=h['r0'];r1=h['r1'];w=h['w'];n=s.plans[i]['n'];assert i in (2,3)and r0==1 and w==4 and n==16 and r0<rend<r1
 def vid(k,j):
  t=(0,k,j)
  if t not in ids:ids[t]=len(s.descriptors);s.descriptors.append(t)
  return ids[t]
 old=[j for j,f in enumerate(s0.faces)if {s.descriptors[v][0]for v in f}=={0,i}];assert len(old)==32
 start=s.descriptors[s0.faces[old[0]][-1]][2];assert start=={2:4,3:5}[i]
 p=[vid(r0,j)for j in range(c,c+w+1)]+[vid(k,c+w)for k in range(r0+1,rend+1)]+[vid(rend,j)for j in range(c+w-1,c-1,-1)]+[vid(k,c)for k in range(rend-1,r0,-1)]
 q=[ids[i,0,(start+k)%n]for k in range(n)];restored=[(vid(k,j),vid(k,j+1),vid(k+1,j+1),vid(k+1,j))for k in range(rend,r1)for j in range(c,c+w)]
 m=len(p);j=k=0;bridge=[]
 while j<m or k<n:
  a=p[j%m];b=q[k%n];jn=(j+1)*n;kn=(k+1)*m
  if j<m and k<n and jn==kn:bridge.append((a,p[(j+1)%m],q[(k+1)%n],b));j+=1;k+=1
  elif j<m and(k==n or jn<kn):bridge.append((a,p[(j+1)%m],b));j+=1
  else:bridge.append((a,q[(k+1)%n],b));k+=1
 oldset=set(old);s.faces=[f for j,f in enumerate(s0.faces)if j not in oldset]+restored+bridge;s.face_axis=[a for j,a in enumerate(s0.face_axis)if j not in oldset]+[0]*len(restored)+[i]*len(bridge)
 return s,restored,bridge

def compose(original,frame,basal):
 assert frame==115 and original.slug=='camellia-japonica';s,*_=root6(original);s,r2,b2=compact(s,2,3);s,r3,b3=compact(s,3,4)
 pts=s.positions(frame);c,_=shallow_crest(s,pts,frame,basal);return s,c,{2:r2+b2,3:r3+b3}
