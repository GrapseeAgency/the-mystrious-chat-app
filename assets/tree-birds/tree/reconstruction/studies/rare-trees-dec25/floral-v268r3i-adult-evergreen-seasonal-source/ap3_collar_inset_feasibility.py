"""Bounded one-date native-source geometry experiment, not integrated or native.
Rebuild each actual mixed zipper with a true inset parental bark aperture.
Every old original point/ring/seat remains exact; only new local tissue points
and local replacement faces. No dynamic topology approved by this experiment.
"""
import sys,math,collections,json,hashlib
from pathlib import Path
E=Path(__file__).parent/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
from plant_graph import graph,living_mount_site,sub,add,mul,norm,cross,dot
from vascular_skin_final import Skin
F=115
TARGETS={'camellia-japonica':(2608,2614,2609,2610,2611,2613,7),'rhododendron-arboreum':(3446,3447,3448,3452,3449,3451)}
def mean(P):return tuple(sum(x[i]for x in P)/len(P)for i in range(3))
def lerp(a,b,t):return add(mul(a,1-t),mul(b,t))
def zipper(p,q,k):
 m=len(p);n=len(q);q=q[k:]+q[:k];j=k=0;faces=[]
 while j<m or k<n:
  p0=p[j%m];q0=q[k%n];jn=(j+1)*n;kn=(k+1)*m
  if j<m and k<n and jn==kn:faces.append((p0,p[(j+1)%m],q[(k+1)%n],q0));j+=1;k+=1
  elif j<m and (k==n or jn<kn):faces.append((p0,p[(j+1)%m],q0));j+=1
  else:faces.append((p0,q[(k+1)%n],q0));k+=1
 return faces
def area(F,p):
 q=[p[j]for j in F];return sum(norm(cross(sub(q[j],q[0]),sub(q[j+1],q[0])))*.5 for j in range(1,len(q)-1))
def bridge_metrics(faces,p,child):
 e=set()
 for f in faces:
  for a,b in zip(f,f[1:]+f[:1]):
   if (a in child)!=(b in child):e.add(tuple(sorted((a,b))))
 L=[norm(sub(p[a],p[b]))for a,b in e]
 return dict(max_cross_edge_m=max(L),rms_cross_edge_m=math.sqrt(sum(x*x for x in L)/len(L)),actual_bridge_area_m2=sum(area(f,p)for f in faces),minimum_face_area_m2=min(area(f,p)for f in faces))
def boundary_params(skin,ids,i):
 par,h=skin.holes[i];p=skin.plans[par];n=p['n'];r0,r1,j0,w=h['r0'],h['r1'],h['j0'],h['w'];j1=(j0+w)%n
 keys=([(r0,j0+k)for k in range(w+1)]+[(k,j0+w)for k in range(r0+1,r1+1)]+[(r1,j0+k)for k in range(w-1,-1,-1)]+[(k,j0)for k in range(r1-1,r0,-1)])
 P=[ids[par,k,j%n]for k,j in keys];Q=[ids[i,0,j]for j in range(skin.plans[i]['n'])]
 U=[(p['us'][k]-p['us'][r0])/(p['us'][r1]-p['us'][r0])for k,j in keys];V=[(j-j0)/w for k,j in keys]
 return par,h,P,Q,U,V
def run(slug):
 cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);old=skin.positions(F);ids={d:j for j,d in enumerate(skin.descriptors)}
 rings=collections.defaultdict(list)
 for j,(i,k,c) in enumerate(skin.descriptors):rings[i,k].append(j)
 complete={k for k,v in rings.items()if len(v)==skin.plans[k[0]]['n']}
 protected=collections.Counter()
 for s in sites:
  if not living_mount_site(s):continue
  a=s['axis'];u=s['station'];us=skin.plans[a]['us'];ll=[k for i,k in complete if a==i and us[k]<=u];hh=[k for i,k in complete if a==i and us[k]>=u]
  if ll and hh:
   protected[a,max(ll)]+=1;protected[a,min(hh)]+=1
 mixed=collections.defaultdict(list)
 for face,i in zip(skin.faces,skin.face_axis):
  if i in TARGETS[slug] and len({skin.descriptors[j][0]for j in face})==2:mixed[i].append(face)
 out=[]
 for i in TARGETS[slug]:
  par,h,P,Q,U,V=boundary_params(skin,ids,i);p=skin.plans[par];n=p['n'];r0,r1,j0,w=h['r0'],h['r1'],h['j0'],h['w']
  phase=next(k for k in range(len(Q))if zipper(P,Q,k)==mixed[i]);base=bridge_metrics(mixed[i],old,set(Q));first_center=mean([old[j]for j in Q])
  cen=[mean([old[j]for j in rings[par,r]])for r in (r0,r1)]
  def surface(u,v):
   a=j0+w*v;j=int(math.floor(a));s=a-j
   ringpts=[lerp(old[ids[par,r,j%n]],old[ids[par,r,(j+1)%n]],s)for r in (r0,r1)]
   return lerp(*ringpts,u)
  candidates=[]
  for fz in (.55,.70,.85):
   for fa in (.60,.75,.90):
    for center in (.40,.50,.60):
     # Inner aperture follows actual parent surface, not a planar fan.
     u=[center+(x-center)*fz for x in U];v=[.5+(x-.5)*fa for x in V]
     new=[surface(a,b)for a,b in zip(u,v)]
     idx=list(range(len(old),len(old)+len(P)));xyz=old+new
     annulus=[(P[j],P[(j+1)%len(P)],idx[(j+1)%len(P)],idx[j])for j in range(len(P))]
     bridge=zipper(idx,Q,phase)
     # Verify exact oriented outer/child boundary and all interior edges.
     def directed(fs):return collections.Counter((a,b)for f in fs for a,b in zip(f,f[1:]+f[:1]))
     def boundary(fs):
      d=directed(fs);return {e:k for e,k in d.items()if not d[e[::-1]]}
     assert boundary(annulus+bridge)==boundary(mixed[i])
     all_e=directed(annulus+bridge);assert all(x==1 for x in all_e.values())
     # Annular new bark must face away from actual parent axis. Quads
     # are checked using both constituent triangle normals, never zero area.
     minout=1.;annarea=0.
     for face in annulus:
      a,b,c,d=[xyz[j]for j in face]
      for x,y,z in ((a,b,c),(a,c,d)):
       m=mean([x,y,z]);axisvec=sub(cen[1],cen[0]);den=dot(axisvec,axisvec);t=max(0.,min(1.,dot(sub(m,cen[0]),axisvec)/max(1e-15,den)))
       radial=sub(m,lerp(*cen,t));normal=cross(sub(y,x),sub(z,x));ll=norm(normal)*norm(radial)
       minout=min(minout,dot(normal,radial)/max(1e-15,ll));annarea+=.5*norm(normal)
     bm=bridge_metrics(bridge,xyz,set(Q))
     if minout<.03 or bm['minimum_face_area_m2']<1e-12:continue
     candidates.append(dict(fz=fz,fa=fa,center=center,annulus_outward_min_cosine=minout,annulus_area_m2=annarea,bridge=bm,new_vertex_count=len(new),new_face_count=len(annulus)+len(bridge),old_face_count=len(mixed[i]),new_coordinates=new,new_faces=annulus+bridge))
  best=min(candidates,key=lambda v:(v['bridge']['max_cross_edge_m'],v['bridge']['rms_cross_edge_m']))if candidates else None
  out.append(dict(axis=i,owner_brackets_parent_endpoints=[protected[par,r0],protected[par,r1]],owner_brackets_first_child=protected[i,0],before=base,valid_annulus_trials=len(candidates),candidate=best,edge_reduction=None if best is None else 1-best['bridge']['max_cross_edge_m']/base['max_cross_edge_m']))
 return dict(species=slug,old_raw_vertex_count=len(old),old_ring_coordinates_retained=True,candidates=out)
if __name__=='__main__':
 print(json.dumps(dict(scope='f115 actual raw source geometry only; candidate annular patch, not complete topology/collision/date/native acceptance',species=[run(s)for s in TARGETS]),sort_keys=True,indent=2))
