"""Seat existing Ginkgo fan clusters around the real retained short-shoot tip.

The old source placed every fan of each authentic short shoot on one source
vertex. When its actual woody terminal is thickened, that shared edge is
physically inadequate. Preserve all original stable IDs and historical
original_host addresses, but deterministically choose actual existing
six-ring terminal surface addresses for the future effective leaf seat.
No new wood, leaves, photos, native launches or writes.
"""
from __future__ import annotations
import hashlib,itertools
import numpy as np
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-14)
def petiole_angles(angle):
 # Blender XYZ Euler -> true source leaf local +Y petiole unit direction.
 x,y,z=np.asarray(angle,dtype=np.float64).T
 return np.column_stack((np.cos(z)*np.sin(y)*np.sin(x)-np.sin(z)*np.cos(x),
   np.sin(z)*np.sin(y)*np.sin(x)+np.cos(z)*np.cos(x),np.cos(y)*np.sin(x)))
def retarget(old_angle,old_direction,radial,target=.24):
 # Smallest directional adjustment into physically outward source halfspace,
 # preserving existing axial lamina roll unless impossible. No camera-facing
 # tilt and no leaf size or donor change.
 d=np.sum(old_direction*radial,axis=1);t=old_direction-d[:,None]*radial;t=norm(t)
 bad=np.linalg.norm(t,axis=1)<.99
 if bad.any():
  choice=np.array([0.,0.,1.]);alt=np.cross(radial[bad],choice)
  al=np.linalg.norm(alt,axis=1)<1e-8;alt[al]=np.cross(radial[bad][al],np.array([0.,1.,0.]))
  t[bad]=norm(alt)
 v=norm(target*radial+np.sqrt(1.-target*target)*t)
 ry=old_angle[:,1]
 max_ry=np.arccos(np.clip(np.abs(v[:,2]),0.,1.));ry=np.clip(ry,-max_ry*.98,max_ry*.98)
 c=np.maximum(np.cos(ry),1e-8);rx=np.arcsin(np.clip(v[:,2]/c,-1.,1.))
 rz=np.arctan2(v[:,1],v[:,0])-np.arctan2(np.cos(rx),np.sin(ry)*np.sin(rx))
 rz=(rz+np.pi)%(2*np.pi)-np.pi
 q=np.column_stack((rx,ry,rz));need(np.max(np.abs(petiole_angles(q)-v))<2e-7,"minimal real source petiole rotation reproduces actual target direction")
 return q
def build(rows,layout,accepted,old_wood,new_wood):
 entries=rows[0];accepted=np.asarray(accepted,dtype=bool)&layout["eligible"];axis_ids=layout["axis_ids"][accepted];rings=layout["ring_ids"][accepted]
 lookup={int(n):i for i,n in enumerate(axis_ids)};groups={}
 for q in entries:
  if q["branch"] in lookup and q["spur"]==30000*q["branch"]:groups.setdefault(q["branch"],[]).append(q)
 need(set(groups)==set(map(int,axis_ids)) and all(3<=len(q)<=5 and len({r["host"] for r in q})==1 for q in groups.values()),"exact genuine original Ginkgo short-shoot fan clusters, no fabricated supports")
 all_result=[]
 for count in (3,4,5):
  axes=np.asarray([int(j) for j in axis_ids if len(groups[int(j)])==count],dtype=np.int32)
  if not len(axes):continue
  all_perm=np.array(list(itertools.permutations(range(6),count)),dtype=np.int32)
  for start in range(0,len(axes),128):
   part=axes[start:start+128];g=[sorted(groups[int(j)],key=lambda r:r["index"]) for j in part];rr=np.array([lookup[int(j)] for j in part],dtype=np.int32);T=rings[rr]
   old_tip=old_wood[T[:,2]].astype(np.float64);new_tip=new_wood[T[:,2]].astype(np.float64);new_mid=new_wood[T[:,1]].astype(np.float64)
   radial=norm(new_tip-new_tip.mean(axis=1,keepdims=True));old_radial=norm(old_tip-old_tip.mean(axis=1,keepdims=True))
   axial=norm(new_tip.mean(axis=1)-new_mid.mean(axis=1))
   for i,group in enumerate(g):need(group[0]["host"] in T[i,2],"historical exact original fan host belongs to actual true cap ring")
   angles=np.asarray([[[q["tilt"],q["roll"],q["spin"]] for q in r] for r in g],dtype=np.float64)
   P=petiole_angles(angles.reshape(-1,3)).reshape(len(part),count,3)
   score=np.einsum("nli,nri->nlr",P,radial)
   s=score[:,np.arange(count)[None,:],all_perm]
   # Maximise the worst radial departure while respecting true three-to-five
   # distinct leaf positions on the original six-sided terminal rim.
   objective=s.sum(axis=2)+2.2*s.min(axis=2);winner=all_perm[np.argmax(objective,axis=1)]
   new_hosts=np.take_along_axis(T[:,2],winner,axis=1)
   new_radial=np.take_along_axis(radial,winner[:,:,None],axis=1)
   old_h=np.asarray([[q["host"] for q in r] for r in g],dtype=np.int32);old_slot=np.argmax(T[:,2,:][:,:,None]==old_h[:,None,:],axis=1)
   old_side=np.take_along_axis(old_radial,old_slot[:,:,None],axis=1);old_dot=np.sum(P*old_side,axis=2)
   axial_dot=np.einsum("nli,ni->nl",P,axial);before=np.sum(P*new_radial,axis=2)
   fix=(before<.16)&(axial_dot<.35)
   new_angle=angles.copy()
   if fix.any():new_angle[fix]=retarget(angles[fix],P[fix],new_radial[fix])
   new_P=petiole_angles(new_angle.reshape(-1,3)).reshape(len(part),count,3);out=np.sum(new_P*new_radial,axis=2)
   axial_after=np.einsum("nli,ni->nl",new_P,axial)
   need(np.all((out>=.159999)|(axial_after>=.349999)),"every changed original fan projects out of its true terminal rim or forward beyond apex")
   for i,group in enumerate(g):
    need(len(set(map(int,new_hosts[i])))==count,"actual individual fan attachment addresses distinct on one original spur tip")
    for j,q in enumerate(group):
     all_result.append((q["index"],q["branch"],int(old_h[i,j]),int(new_hosts[i,j]),*new_angle[i,j],float(old_dot[i,j]),float(out[i,j]),float(axial_after[i,j]),bool(fix[i,j])))
 all_result.sort(key=lambda q:q[0]);ids=np.array([r[:4] for r in all_result],dtype=np.int32)
 values=np.array([r[4:7] for r in all_result],dtype=np.float32);source=np.array([r[7:10] for r in all_result],dtype=np.float64)
 need(len(np.unique(ids[:,0]))==len(ids),"original stable fan IDs unchanged and uniquely mapped")
 before=source[:,0];after=source[:,1];ax=source[:,2]
 w={"physically_supported_existing_short_shoots":len(axis_ids),"actual_original_fan_leaves":len(ids),"fan_attachment_address_sha256":digest(ids),"final_native_rest_angle_sha256":digest(values),
    "original_shared_tip_leaf_radial_dot_below_minus_0p2":int((before<-.2).sum()),"new_tip_leaf_radial_dot_below_minus_0p2":int((after<-.2).sum()),
    "new_radial_or_forward_apical_exit_gate":int(((after>=.159999)|(ax>=.349999)).sum()),
    "minimal_fan_angle_corrections":sum(bool(r[-1]) for r in all_result),
    "maximum_source_tip_seat_displacement_m":float(np.linalg.norm(new_wood[ids[:,3]].astype(np.float64)-old_wood[ids[:,2]].astype(np.float64),axis=1).max()),
    "scope":"Actual original fan IDs and source rest angles on original existing ring geometry. Effective future cap seats distinct, historical original_host unchanged, true per-source leaf dimensions unchanged. Rest-axis physical direction check only; native wind/optical and exact full blade collision remain distinct."}
 return ids,values,w
