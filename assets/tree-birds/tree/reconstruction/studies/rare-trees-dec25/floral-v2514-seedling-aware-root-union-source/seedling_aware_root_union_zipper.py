"""V251.4 seedling-inclusive multi-age true root collar face pairing after the V251 real
physical root-course correction. Old V246 adult-only correspondence
selected on a physically crossed adult root collar. Keep all true now
corrected root coordinates and original source parent opening/first ring;
optimize one static oriented actual seam across young and adult root
shape evidence, no new root or fake geometry. Every old leaf support
stencil must independently remain exact; native-free.
"""
import math,collections
from cambial_union_zipper_v246 import normal,tri_quality,turn_penalty,edge
from plant_graph import norm,sub,dot,unit
from root_collar_welded_transition_v2502 import validate
MOVES=((1,0),(0,1),(1,1))
WEIGHT={1:1.55,9:1.35,17:.95,25:.55,85:.65,180:1.7,365:1.4,720:1.}
def oriented_parent_loop(skin,aid):
 ids=[i for i,f in enumerate(skin.faces)if {skin.descriptors[v][0]for v in f}=={0,aid}];assert ids
 nxt={}
 for i in ids:
  f=skin.faces[i]
  for a,b in zip(f,f[1:]+f[:1]):
   if skin.descriptors[a][0]==skin.descriptors[b][0]==0:
    assert a not in nxt;nxt[a]=b
 start=min(nxt);p=[start];q=nxt[start]
 while q!=start:
  assert q not in p;p.append(q);q=nxt[q]
 assert len(p)==len(nxt)
 lookup={tuple(q):i for i,q in enumerate(skin.descriptors)};child=[lookup[(aid,0,j)]for j in range(skin.plans[aid]['n'])];sign=[]
 for j,a in enumerate(child):
  b=child[(j+1)%len(child)];d=[(u,v)for i in ids for u,v in zip(skin.faces[i],skin.faces[i][1:]+skin.faces[i][:1])if {u,v}=={a,b}];assert len(d)==1;sign.append(d[0]==(b,a))
 assert len(set(sign))==1
 if not sign[0]:child=list(reversed(child))
 return ids,p,child
def plan(skin,target,coords):
 frames=sorted(coords);assert frames==sorted(WEIGHT);faces=skin.faces
 seamidx=set();patches={};total=len(skin.descriptors)
 for aid in target:
  oldfs,p,q=oriented_parent_loop(skin,aid);m=len(p);n=len(q);seamidx.update(oldfs)
  bounds={edge(a,b)for loop in (p,q)for a,b in zip(loop,loop[1:]+loop[:1])};near={}
  for i,f in enumerate(faces):
   if i in oldfs:continue
   for a,b in zip(f,f[1:]+f[:1]):
    e=edge(a,b)
    if e in bounds:
     assert e not in near;near[e]=i
  assert set(near)==bounds
  bnd={f:{e:normal([coords[f][i]for i in faces[j]])[0]for e,j in near.items()}for f in frames}
  weights=[WEIGHT[f]for f in frames];scales={f:max(.001,sum(norm(sub(coords[f][a],coords[f][b]))for loop in (p,q)for a,b in zip(loop,loop[1:]+loop[:1]))/(m+n))for f in frames}
  cache={}
  def tr(ns,ms):
   vals=[turn_penalty(a,b)for a,b in zip(ns,ms)];return sum(w*v for w,v in zip(weights,vals))+.4*max(vals)
  def data(a,b,move):
   a,b=a%m,b%n;key=(a,b,move)
   if key in cache:return cache[key]
   di,dj=MOVES[move];x=p[a];xx=p[(a+1)%m];y=q[b];yy=q[(b+1)%n]
   f=(x,xx,y)if move==0 else(x,yy,y)if move==1 else(x,xx,yy,y);costs=[];normals=[]
   for fr in frames:
    v=[coords[fr][i]for i in f];no,area=normal(v);normals.append(no);qualities=[tri_quality(v[0],v[j],v[j+1])for j in range(1,len(v)-1)];quality=sum(min(20.,1/max(.045,t)-1)for t in qualities);c=.45*quality
    if di:c+=1.1*turn_penalty(no,bnd[fr][edge(x,xx)])
    if dj:c+=1.1*turn_penalty(no,bnd[fr][edge(y,yy)])
    if move==2:
     u,_=normal(v[:3]);w,_=normal((v[0],v[2],v[3]));c+=turn_penalty(u,w)
    c+=.07*(norm(sub(coords[fr][x],coords[fr][y]))/scales[fr])**2*(.5*(di+dj))
    if area<1e-15:c+=100.
    costs.append(c)
   v=sum(w*c for w,c in zip(weights,costs))+.35*max(costs)
   out=(v,normals,f);cache[key]=out;return out
  # Use all genuine cyclic correspondences, no old adult bias or generic
  # nearest-point shortcuts. Same proven oriented parent/child loops only.
  def valid_bridge(path):
   # A cyclic DP walk can revisit the same wrapped parent/child edge when
   # an entire boundary loop advances before the other. Reject that exact
   # topology; every real internal bridge edge must be two opposed edges.
   E=collections.Counter();D=collections.Counter()
   for f in path:
    if len(set(f))!=len(f):return False
    for u,v in zip(f,f[1:]+f[:1]):E[edge(u,v)]+=1;D[(u,v)]+=1
   expected={(u,v)for u,v in zip(p,p[1:]+p[:1])}|{(v,u)for u,v in zip(q,q[1:]+q[:1])}
   for u,v in expected:
    if D[(u,v)]!=1 or D[(v,u)]!=0 or E[edge(u,v)]!=1:return False
   for (u,v),k in E.items():
    if (u,v)in expected or (v,u)in expected:continue
    if k!=2 or D[(u,v)]!=1 or D[(v,u)]!=1:return False
   return len({v for f in path for v in f})==m+n
  original=[faces[i]for i in oldfs];assert valid_bridge(original)
  best=None
  for shift in range(n):
   for first,(di,dj)in enumerate(MOVES):
    d0=data(0,shift,first);laststate=(di,dj,first);vals={laststate:d0[0]};back={laststate:None}
    for a in range(m+1):
     for b in range(n+1):
      for t,(ta,tb)in enumerate(MOVES):
       state=(a,b,t)
       if state not in vals:continue
       prev=data(a-ta,shift+b-tb,t)[1]
       for nextmove,(na,nb)in enumerate(MOVES):
        aa,bb=a+na,b+nb
        if aa>m or bb>n:continue
        k=(aa,bb,nextmove);d1=data(a,shift+b,nextmove);value=vals[state]+d1[0]+tr(prev,d1[1])
        if value<vals.get(k,float('inf')):vals[k]=value;back[k]=state
    for k,(da,db)in enumerate(MOVES):
     end=(m,n,k)
     if end not in vals:continue
     v=vals[end]+tr(data(m-da,shift+n-db,k)[1],d0[1])
     if best and best[0]<=v:continue
     path=[];z=end
     while z is not None:
      a,b,move=z;da,db=MOVES[move];path.append(data(a-da,shift+b-db,move)[2]);z=back[z]
     path=list(reversed(path))
     if not valid_bridge(path):continue
     best=(v,shift,path)
  if best is None:best=(None,-1,original)
  assert valid_bridge(best[2]) and all(len(set(f))==len(f)for f in best[2]);oldperim={v for i in oldfs for v in faces[i]};newperim={v for f in best[2]for v in f};assert oldperim==newperim
  patches[aid]=dict(original_face_indices=oldfs,new_actual_faces=best[2],source_actual_multi_age_geometric_cost=best[0],source_cycle_shift=best[1],actual_original_perimeter_count=len(oldperim))
 # All earlier nonroot seam faces and original true plant control vertices
 # preserved; classify new root faces by true index.
 final=[f for i,f in enumerate(faces)if i not in seamidx];newclasses={}
 for aid,r in sorted(patches.items()):
  for f in r['new_actual_faces']:newclasses[len(final)]=('mixed',aid);final.append(f)
 proof=validate(final,total)
 return dict(faces=final,new_mixed_face_class=newclasses,source_original_vertex_count=total,source_no_new_points=True,source_non_target_original_faces_unchanged=True,source_actual_multi_age_root_patches=patches,whole_closed_topology=proof)
