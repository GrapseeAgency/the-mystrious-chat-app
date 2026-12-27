"""Exact actual raw-source juvenile branch collar proximity, face-area,
strict noncoplanar triangle crossings on real active recovery branch
collars, root local coordinates and unchanged mature source. No renderer."""
import argparse,sys,json,math,importlib.util
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
for n in 'previous','candidate','output':p.add_argument('--'+n,required=True,type=Path)
p.add_argument('--species',required=True);a=p.parse_args();sys.path.insert(0,str(a.candidate.resolve()))
from plant_graph import graph,length_fraction,depth_fraction
from vascular_skin_final import Skin as New
spec=importlib.util.spec_from_file_location('old_h3_skin',a.previous/'vascular_skin_final.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
c,axes,sites=graph(a.species);old=m.Skin(c,axes,a.species);new=New(c,axes,a.species)
assert old.descriptors==new.descriptors and old.faces==new.faces and old.proof==new.proof
ids={x.id for x in axes if hasattr(x,'_living_parent_support')};assert len(ids)==7
rootids={x.id for x in axes if x.kind=='root'};rootface_idx={j for axis,f in zip(new.face_axis,new.faces)if axis in rootids for j in f}
face_idx={i:[j for j,axis in enumerate(new.face_axis)if axis==i] for i in ids|{0}}
bridges={i:[j for j in face_idx[i]if len({new.descriptors[x][0]for x in new.faces[j]})>1]for i in ids}
def tris(faces,diag):
 out=[]
 for j in faces:
  f=new.faces[j]
  if len(f)==4 and diag:out.extend((j,t)for t in ((f[0],f[1],f[3]),(f[1],f[2],f[3])))
  else:out.extend((j,(f[0],f[k],f[k+1]))for k in range(1,len(f)-1))
 return out
def ray_seg_hits(p,q,tri):
 direction=q-p;v0=tri[:,0];e1=tri[:,1]-v0;e2=tri[:,2]-v0;h=np.cross(np.broadcast_to(direction,e2.shape),e2);det=np.einsum('ij,ij->i',e1,h)
 good=np.abs(det)>1e-13;safe=np.where(good,det,1.)
 s=p-v0;u=np.einsum('ij,ij->i',s,h)/safe;qq=np.cross(s,e1);v=np.einsum('ij,j->i',qq,direction)/safe;t=np.einsum('ij,ij->i',e2,qq)/safe
 return good&(u>1e-5)&(v>1e-5)&(u+v<1-1e-5)&(t>1e-5)&(t<1-1e-5)
def crossings(v,i,diag):
 b=tris(bridges[i],diag);rest=tris(face_idx[i]+face_idx[0],diag)
 rb=np.array([t for _,t in rest]);rv=v[rb];lo=rv.min(1);hi=rv.max(1);areas=np.linalg.norm(np.cross(rv[:,1]-rv[:,0],rv[:,2]-rv[:,0]),axis=1)
 hits=set()
 for index,ta in b:
  q=v[list(ta)];area=np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))
  if area<1e-10:continue
  keep=np.all(hi>=q.min(0)-1e-8,axis=1)&np.all(lo<=q.max(0)+1e-8,axis=1)&(areas>1e-10)
  keep&=~np.any(np.isin(rb,list(ta)),axis=1)
  idx=np.nonzero(keep)[0];other=rv[idx]
  if not len(other):continue
  yes=np.zeros(len(other),dtype=bool)
  for k in range(3):yes|=ray_seg_hits(q[k],q[(k+1)%3],other)
  # Other edges against one bridge triangle, independently and exactly.
  for k in range(3):
   p=other[:,k];r=other[:,(k+1)%3];d=r-p
   v0=q[0];e1=q[1]-v0;e2=q[2]-v0
   h=np.cross(d,e2);det=h@e1;good=np.abs(det)>1e-13;safe=np.where(good,det,1.)
   S=p-v0;u=np.einsum('ij,ij->i',S,h)/safe;Q=np.cross(S,e1);vv=np.einsum('ij,ij->i',d,Q)/safe;tt=Q@e2/safe
   yes|=good&(u>1e-5)&(vv>1e-5)&(u+vv<1-1e-5)&(tt>1e-5)&(tt<1-1e-5)
  for j in idx[yes]:hits.add(tuple(sorted((index,rest[int(j)][0]))))
 return hits
rows=[]
from native_anatomy import shape_frames
frames=[f for f in shape_frames()if 57<=f<=145]
# Actual native source linear blend, not the nonlinear direct source
# evaluation between native shape dates.
cache={f:(np.array(old.positions(f)),np.array(new.positions(f)))for f in frames}
for lo,hi in zip(frames,frames[1:]):
 f=(lo+hi)/2;x=(cache[lo][0]+cache[hi][0])*.5;y=(cache[lo][1]+cache[hi][1])*.5
 rooterr=float(np.linalg.norm(x[list(rootface_idx)]-y[list(rootface_idx)],axis=1).max())
 if f>=365:assert np.array_equal(x,y)
 compare=[]
 for i in sorted(ids):
  if f<axes[i].birth+4 or length_fraction(axes[i],f)<.04:continue
  raw=[]
  for v in x,y:
   parent_ids={j for k in bridges[i]for j in new.faces[k]if new.descriptors[j][0]==0}
   child=[j for j,(axis,k,_)in enumerate(new.descriptors)if axis==i and k==0]
   pc=v[list(parent_ids)].mean(0);cc=v[child].mean(0);rmax=np.linalg.norm(v[child]-cc,axis=1).max()
   area=0.;edge=[]
   for k in bridges[i]:
    f0=new.faces[k];P=v[list(f0)];area+=sum(np.linalg.norm(np.cross(P[j]-P[0],P[j+1]-P[0]))*.5 for j in range(1,len(P)-1))
    edge.extend(np.linalg.norm(np.roll(P,1,axis=0)-P,axis=1))
   raw.append((float(np.linalg.norm(cc-pc)),float(rmax),float(area),float(max(edge))))
  oldhits=[];newhits=[]
  if f<=205:
   for d in (0,1):
    oldhits.append(crossings(x,i,d));newhits.append(crossings(y,i,d))
  compare.append(dict(axis=i,prior_gap_m=raw[0][0],new_gap_m=raw[1][0],old_first_ring_radius_m=raw[0][1],new_first_ring_radius_m=raw[1][1],prior_collar_area_m2=raw[0][2],candidate_collar_area_m2=raw[1][2],prior_max_edge_m=raw[0][3],candidate_max_edge_m=raw[1][3],prior_strict_cross_pairs=[len(z)for z in oldhits],candidate_strict_cross_pairs=[len(z)for z in newhits],newly_introduced_strict_cross_pairs=[len(n-o)for o,n in zip(oldhits,newhits)]))
 row=dict(frame=f,actual_root_and_parent_root_face_max_coordinate_change_m=rooterr,active_recovery_branch_comparison=compare);rows.append(row);print(a.species,f,'rooterr',rooterr,'new crossings',sum(sum(z['newly_introduced_strict_cross_pairs'])for z in compare),'old/new gap max',max([z['prior_gap_m']for z in compare]or[0]),max([z['new_gap_m']for z in compare]or[0]),flush=True)
a.output.write_text(json.dumps(dict(species=a.species,topology_exact=True,all_mature_source_vertices_exact_from_f365=True,actual_raw_juvenile_collar_metrics=rows,scope='Actual native source linear half-date interpolation strict raw collar triangle screen, both diagonals, relative to exact accepted prior J51a; no native evaluation.'),indent=2,sort_keys=True)+'\n')
