"""One exact f115 geometry probe, no native or topology mutation.
All original AP3 graph, ring vertices, leaf owners, dates remain untouched.
Try only cyclic child-loop correspondence on actual selected mixed zip faces.
This checks edge geometry/area, not full-date collision or stock acceptance.
"""
import sys,math,collections,hashlib,json
from pathlib import Path
A=Path(__file__).parent;E=A/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
from plant_graph import graph,length_fraction,norm,sub,cross,unit,dot
from vascular_skin_final import Skin
from juvenile_artist_camera import source_rows
F=115
def zipper(p,q,i):
 m=len(p);n=len(q);q=q[i:]+q[:i];j=k=0;faces=[]
 while j<m or k<n:
  p0=p[j%m];q0=q[k%n];jn=(j+1)*n;kn=(k+1)*m
  if j<m and k<n and jn==kn:faces.append((p0,p[(j+1)%m],q[(k+1)%n],q0));j+=1;k+=1
  elif j<m and (k==n or jn<kn):faces.append((p0,p[(j+1)%m],q0));j+=1
  else:faces.append((p0,q[(k+1)%n],q0));k+=1
 return faces
def metrics(faces,xyz,desc):
 edges=set();areas=[]
 for face in faces:
  for a,b in zip(face,face[1:]+face[:1]):
   if desc[a][0]!=desc[b][0]:edges.add(tuple(sorted((a,b))))
  p=[xyz[j] for j in face];areas.append(sum(norm(cross(sub(p[j],p[0]),sub(p[j+1],p[0])))*.5 for j in range(1,len(p)-1)))
 e=[norm(sub(xyz[a],xyz[b])) for a,b in edges]
 return {'max_cross_edge_m':max(e),'rms_cross_edge_m':math.sqrt(sum(x*x for x in e)/len(e)),'total_patch_area_m2':sum(areas),'smallest_face_area_m2':min(areas),'matched_cross_edge_count':len(e)}
def run(slug):
 cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);p=skin.positions(F);desc=skin.descriptors
 ids={d:j for j,d in enumerate(desc)};active=collections.Counter(s['axis']for s in sites if not source_rows(s)[3])
 mixed=collections.defaultdict(list)
 for face,i in zip(skin.faces,skin.face_axis):
  if axes[i].kind=='wood' and len({desc[j][0]for j in face})==2:mixed[i].append(face)
 actual={i:metrics(x,p,desc) for i,x in mixed.items()}
 selected=[i for i in actual if actual[i]['max_cross_edge_m']>.01 and max(p[j][2]for face in mixed[i]for j in face)>.15]
 rows=[]
 for i in sorted(selected,key=lambda i:-actual[i]['max_cross_edge_m']):
  parent,h=skin.holes[i];m=skin.plans[parent]['n'];r0,r1,j0,w=h['r0'],h['r1'],h['j0'],h['w'];j1=(j0+w)%m
  P=[ids[parent,r0,(j0+k)%m]for k in range(w+1)]+[ids[parent,k,j1]for k in range(r0+1,r1+1)]+[ids[parent,r1,(j0+k)%m]for k in range(w-1,-1,-1)]+[ids[parent,k,j0]for k in range(r1-1,r0,-1)]
  Q=[ids[i,0,j] for j in range(skin.plans[i]['n'])]
  # Match original face list exactly, not guessed direction.
  variants=[zipper(P,Q,j)for j in range(len(Q))]
  orig=next(j for j,x in enumerate(variants)if x==mixed[i])
  results=[metrics(x,p,desc)for x in variants]
  before=results[orig];best=min(range(len(Q)),key=lambda j:(results[j]['max_cross_edge_m'],results[j]['rms_cross_edge_m']))
  radcenter=tuple(sum(p[j][k]for j in Q)/len(Q) for k in range(3));radius=max(norm(sub(p[j],radcenter))for j in Q)
  # Distinct shape geometry unchanged; edge incidence unchanged by cyclic shift.
  rows.append(dict(axis=i,parent=parent,birth=axes[i].birth,live_fraction=length_fraction(axes[i],F),active_owner_count=active[i],live_first_ring_radius_m=radius,actual_phase=orig,best_f115_phase=best,actual=before,phase_only=results[best],max_edge_reduction_fraction=1-results[best]['max_cross_edge_m']/before['max_cross_edge_m'],original_mixed_face_sha256=hashlib.sha256(json.dumps(mixed[i],separators=(',',':')).encode()).hexdigest()))
 return dict(species=slug,actual_frame=F,selected=rows,raw_wood_vertex_count=len(p),no_vertices_modified=True,no_host_positions_modified=True)
out={'scope':'One actual f115 cyclic correspondence feasibility. Not integrated topology, native or all-date acceptance. No remapped vertices or host stations.', 'species':[run(s)for s in ('camellia-japonica','rhododendron-arboreum')]}
print(json.dumps(out,indent=2,sort_keys=True))
