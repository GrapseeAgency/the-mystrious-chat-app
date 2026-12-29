"""Actual short-shoot Ginkgo donor composite: closed measured lamina shell with
source basal rim aperture and physically continuous original petiole. Preserve all
source mid-surface vertices, original root and two internal petiole rings. No actor
or optical promotion; vascular relief interface remains separate/held.
"""
import argparse,json,hashlib,sys,itertools
from pathlib import Path
from collections import defaultdict,Counter,deque
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'autumn-gold-ginkgo-v51-cambial-crown';P=D.parent/'paired-cambial-branch-emergence-v1';sys.path[:0]=[str(S),str(P)]
from botanical_geometry import lamina
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,broad,idx,hit_pairs
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def dig(v,t='<f8'):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def oriented(tris):
 # Every face belongs to one physical connected orientable boundary.
 edge=defaultdict(list)
 for i,T in enumerate(tris):
  for a,b in zip(T,T[1:]+T[:1]):edge[tuple(sorted((a,b)))].append((i,a,b))
 need(all(len(v)==2 for v in edge.values()),'closed material source edge incidence')
 adj=defaultdict(list)
 for q in edge.values():
  (i,a,b),(j,c,d)=q;adj[i].append((j,a==c));adj[j].append((i,a==c))
 seen={0:False};queue=deque([0])
 while queue:
  i=queue.popleft()
  for j,same in adj[i]:
   flip=seen[i]^same
   if j in seen:need(seen[j]==flip,'source material boundary orientable')
   else:seen[j]=flip;queue.append(j)
 need(len(seen)==len(tris),'actual connected shell and petiole')
 return [T[::-1] if seen[i] else T for i,T in enumerate(tris)]
def zipper(W,A,B):
 # Complete all ordered 5-to-6 correspondence paths; prohibit repeated
 # wraparound bridge edges, the actual first version's nonmanifold variants1/2.
 candidates=[]
 for rev in (False,True):
  L=B[::-1] if rev else B
  for k in range(len(L)):
   L0=L[k:]+L[:k];a=A+[A[0]];b=L0+[L0[0]]
   for path in itertools.combinations(range(len(A)+len(B)),len(A)):
    moves=set(path);i=j=0;faces=[];cost=0.;edges={(a[0],b[0])};legal=True
    for q in range(len(A)+len(B)):
     if q in moves:faces.append((a[i],a[i+1],b[j]));i+=1
     else:faces.append((a[i],b[j+1],b[j]));j+=1
     edge=(a[i],b[j])
     if edge in edges and q!=len(A)+len(B)-1:legal=False;break
     edges.add(edge);cost+=float(np.sum((W[edge[0]]-W[edge[1]])**2))
    if legal:candidates.append((cost,faces))
 need(candidates,'actual manifold cyclic correspondence')
 # Choose minimum source edge cost among actual collision-free bridge paths;
 # unchanged aperture and terminal ring, no new geometry or tolerances.
 for cost,faces in sorted(candidates,key=lambda x:x[0]):
  T=W[np.asarray(faces)];ss=np.asarray(faces);fi=np.arange(len(ss));pp=broad(T,T,idx(T));x,y=pp.T;mask=(x<y)&~np.any(ss[x,:,None]==ss[y,None,:],axis=(1,2));H,_=hit_pairs(T,T,pp[mask],faceA=fi,faceB=fi)
  if not H:return faces
 raise RuntimeError('all actual cyclic bridge paths retain strict intersection')
def donor(q):
 var=q['source_variant'];canonical_diag=next(x['diag']for x in q['actual_shell_geometry_checks']if not x['actual_strict_nonincident_shell_hits']);v,f,rm=lamina('ginkgo',var);v=np.asarray(v,float);W=np.asarray(q['actual_shell_coordinates_m'],float).tolist();F=[tuple(x)for x in q['actual_shell_faces']];n=q['actual_original_midsurface_vertex_count'];need(n==265 and dig(v)==q['actual_original_full_donor_sha256'],'actual exact donor and shell')
 # Literal basal point and actual two neighbors within original fan edge.
 base=257;left=256;right=258;r0=float(np.linalg.norm(v[290]-np.array([0.,v[290,1],0.])))
 # Preserve every source shell point. Tiny aperture follows original rim shape, width from actual petiole diameter.
 splits={}
 for off in (0,n):
  for t in (left,right):
   x=np.asarray(W[base+off]);y=np.asarray(W[t+off]);frac=(r0*.95)/abs(y[0]-x[0]);need(0<frac<1,'aperture inside existing source edge')
   m=len(W);W.append((x+frac*(y-x)).tolist());splits[tuple(sorted((base+off,t+off)))]=m
 # Split triangulated upper/lower old blade faces only along actual original edges.
 surface=F[:528];rim=F[528:];T,_=triangulate(surface,range(len(surface)),canonical_diag);tris=[];roles=[]
 for f0 in T:
  face=tuple(map(int,f0));pieces=[face]
  for key,m in splits.items():
   updated=[]
   for x in pieces:
    if not set(key)<=set(x):updated.append(x);continue
    a,b=key;c=next(i for i in x if i not in key);updated.extend(((a,m,c),(m,b,c)))
   pieces=updated
  tris.extend(pieces);roles.extend(([0]if max(face)<n else [3])*len(pieces))
 # Keep all original rim faces except two nearest basal point; retain outer portion of these faces.
 for f0 in rim:
  upper=[i for i in f0 if i<n]
  if base in upper and len(set(upper)&{left,right})==1:
   t=next(i for i in upper if i!=base);new=(t,splits[tuple(sorted((t,base)))],splits[tuple(sorted((t+n,base+n)))],t+n)
   tris.extend(((new[0],new[1],new[2]),(new[0],new[2],new[3])));roles.extend((4,4))
  else:
   T0=tuple(map(int,np.roll(f0,-1)))if canonical_diag else f0;tris.extend(((T0[0],T0[1],T0[2]),(T0[0],T0[2],T0[3])));roles.extend((4,4))
 # Opening boundary is the actual six vertices on original surfaces, not detached blade/flag.
 A=[splits[tuple(sorted((left,base)))],base,splits[tuple(sorted((right,base)))],splits[tuple(sorted((right+n,base+n)))],base+n,splits[tuple(sorted((left+n,base+n)))]]
 # Original duplicate rings at 46% and 82% are welded (coordinates bit exact).
 ids=[265,270,280,290];rings=[]
 for k,st in enumerate(ids):
  R=v[st:st+5].copy()
  if k==3:
   # Keep original terminal tangent and slide by one original tip radius to enter actual aperture, before blade point.
   last=v[280:285];delta=R-last;frac=r0/(float(np.mean(delta[:,1])));R-=frac*delta
  group=list(range(len(W),len(W)+5));W.extend(R.tolist());rings.append(group)
 need(np.array_equal(np.asarray(W)[rings[0]],v[265:270])and np.array_equal(np.asarray(W)[rings[1]],v[270:275])and np.array_equal(np.asarray(W)[rings[2]],v[280:285]),'source root and internal petiole rows exact')
 for a,b in zip(rings,rings[1:]):
  for j in range(5):
   i=(j+1)%5;tris.extend(((a[j],a[i],b[i]),(a[j],b[i],b[j])));roles.extend((1,1))
 # Close actual basal ring at original wood insertion cross section.
 for i in range(1,4):tris.append((rings[0][0],rings[0][i],rings[0][i+1]));roles.append(1)
 W=np.asarray(W,float);bridge=zipper(W,A,rings[-1]);tris.extend(bridge);roles.extend([1]*len(bridge));tris=oriented(tris);T=W[np.asarray(tris)]
 volume=float(np.sum(np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])))/6)
 if volume<0:tris=[q[::-1]for q in tris];T=W[np.asarray(tris)];volume=-volume
 edges={tuple(sorted((a,b)))for t in tris for a,b in zip(t,t[1:]+t[:1])};need(len(W)-len(edges)+len(tris)==2,'one actual physically connected genus-zero leaf')
 ss=np.asarray(tris,np.int32);fi=np.arange(len(ss));keep=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-11;need(keep.all(),'actual nonzero connected lamina and petiole triangles')
 pp=broad(T,T,idx(T));x,y=pp.T;k=(x<y)&~np.any(ss[x,:,None]==ss[y,None,:],axis=(1,2));pp=pp[k];h,_=hit_pairs(T,T,pp,faceA=fi,faceB=fi)
 return {'actual_source_variant':var,'actual_explicit_source_canonical_diagonal':canonical_diag,'actual_original_alternate_quad_diagonal_held':any(x['actual_strict_nonincident_shell_hits']for x in q['actual_shell_geometry_checks']),'actual_source_donor_sha256':dig(v),'actual_original_shell_sha256':q['actual_shell_sha256'],'actual_original_shell_vertices_exact':bool(np.array_equal(W[:2*n],np.asarray(q['actual_shell_coordinates_m']))),'actual_original_petiolar_root_rows':rings[0],'actual_original_petiolar_internal_rows':rings[1:3],'actual_current_material_aperture_rows':A,'actual_source_terminal_tangent_seat_displacement_m':r0,'actual_joined_vertices_m':W.tolist(),'actual_joined_triangles':tris,'actual_joined_roles':roles,'actual_joined_vertex_sha256':dig(W),'actual_joined_triangle_count':len(tris),'actual_joined_volume_m3':volume,'actual_nonincident_source_candidate_pairs':len(pp),'actual_held_strict_nonincident_pairs':sorted(h)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh actual physical attachment source')
 source=D/'Ginkgo-Dec29-Actual-Fan-Physical-Lamina-Shell-Source.json';need(sha(source)=='df9fd9dd2bb77b3f3d8149601360847d244a3e6164c42b3bca0f84deb1c1af4c','actual prior thickness source')
 q=json.loads(source.read_bytes());v=[donor(x)for x in q['actual_candidate_templates']if x['actual_shoot_class']=='short_shoot' and any(not r['actual_strict_nonincident_shell_hits']for r in x['actual_shell_geometry_checks'])]
 result={'schema':'anuxeve.ginkgo.dec29.actual_short_shoot_welded_petiole_canonical_v2','actual_physical_shell_source_sha256':sha(source),'actual_source_templates':v,'actual_held_variants':[x['actual_source_variant']for x in v if x['actual_held_strict_nonincident_pairs']],'scope':'Original short-shoot fan exact shell coordinates, original root and two inner petiole sections, true small material aperture, joined closed manifold geometry. Proximal original terminal ring moved one actual terminal radius along prior tangent, actual previously clear explicit source diagonal; alternate prior noncanonical quad holds remain retained, no whole actor/host/peer or vein interface or native acceptance; all prior alternate diagonal holds remain recorded separately.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),[(r['actual_source_variant'],len(r['actual_held_strict_nonincident_pairs']))for r in v],flush=True)
if __name__=='__main__':main()
