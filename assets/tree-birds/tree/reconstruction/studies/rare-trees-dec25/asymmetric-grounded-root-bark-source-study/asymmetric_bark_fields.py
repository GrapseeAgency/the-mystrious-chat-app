"""Exact local update of existing native adult rest/axial bark fields.

The previous full bake derives per-axis centers/tangents from that axis's own
ring coordinates, then blends the parent and child's directions at original
welded collars. Only original root/trunk ring addresses may change in this
revision. Preserve every other native field byte, recompute those eight axes
and collars with one affected connection, and first prove their old values
against the actual persisted prior field. No Blender or write on import.
"""
from __future__ import annotations
import numpy as np
from grounded_bark import unit
from grounded_root_relief import need,digest
def axis_frame(a,dense,meta,adult):
 r=a["rings"];s=a["sides"];o=meta["offset"][a["id"]]
 ids=np.asarray(dense[o:o+r*s],dtype=np.int32).reshape(r,s);mask=ids>=0;cnt=mask.sum(axis=1)
 x=np.zeros((r,3),dtype=np.float64)
 for k in range(r):
  if cnt[k]:x[k]=adult[ids[k,mask[k]]].mean(axis=0)
 valid=np.flatnonzero(cnt);need(len(valid)>=1,"actual original surviving ring vertices")
 if len(valid)!=r:
  for j in range(3):x[:,j]=np.interp(np.arange(r),valid,x[valid,j])
 v=np.zeros_like(x);v[0]=x[1]-x[0];v[-1]=x[-1]-x[-2];v[1:-1]=x[2:]-x[:-2]
 fallback=np.array([0.,0.,1.]) if a["order"]==0 else unit((np.cos(a["angle"]),np.sin(a["angle"]),-.18 if a["order"]==-1 else a["rise"]))
 v[np.linalg.norm(v,axis=1)<1e-8]=fallback;v=unit(v)
 return ids,mask,x,v
def local_fields(meta,dense,old_adult,new_adult,old_rest,old_flow,old_birth):
 nv=len(old_adult);axes=meta["axes"];need(np.array_equal(old_adult,old_rest) and old_flow.shape==(nv,3) and old_birth.shape==(nv,) and old_flow.dtype==old_birth.dtype==old_adult.dtype==new_adult.dtype==np.float32,"exact actual existing native bark fields")
 need([a["id"] for a in axes[:8]]==list(range(8)) and axes[0]["order"]==0 and all(a["order"]==-1 and a["parent"]==0 for a in axes[1:8]),"same eight original root/trunk axes")
 affected=set(range(8));ring_ids=np.unique(np.concatenate([dense[meta["offset"][a["id"]]:meta["offset"][a["id"]]+a["rings"]*a["sides"]] for a in axes[:8]]))
 collars=np.asarray([i for a in axes[:8] for off in meta["collar_offsets"][a["id"]] for i in dense[off:off+a["sides"]] if i>=0],dtype=np.int32)
 diff=np.flatnonzero(np.any(old_adult!=new_adult,axis=1));need(np.all(np.isin(diff,np.r_[ring_ids[ring_ids>=0],collars])),"only existing root/trunk rings and their collars can move")
 selected=affected|{a["id"] for a in axes if a["parent"] in affected}
 old_frames={i:axis_frame(axes[i],dense,meta,old_adult) for i in selected}
 new_frames={i:axis_frame(axes[i],dense,meta,new_adult) for i in selected}
 flow=np.copy(old_flow);checked=set()
 def apply(z,ov,nv):
  z=np.asarray(z,dtype=np.int32);need(np.all(z>=0) and not set(map(int,z))&checked,"exact unique original field address")
  old=np.broadcast_to(np.asarray(ov,dtype=np.float32),(len(z),3))
  need(np.array_equal(old_flow[z],old),"actual saved prior local tangent must match original exact source bake")
  flow[z]=np.asarray(nv,dtype=np.float32);checked.update(map(int,z))
 for i in sorted(affected):
  oi,mask,_,v0=old_frames[i];ni,nm,_,v1=new_frames[i]
  need(np.array_equal(oi,ni) and np.array_equal(mask,nm),"same exact ring membership")
  for k in range(oi.shape[0]):apply(oi[k,mask[k]],v0[k],v1[k])
 for a in axes[1:]:
  i=a["id"];pa=a["parent"];cols=meta["collar_offsets"][i]
  if not cols or not(i in affected or pa in affected):continue
  need(i in selected and pa in selected,"actual affected axis/collar neighborhood")
  _,_,oc,ov=old_frames[i];_,_,pc,pv=old_frames[pa]
  _,_,nc,nv0=new_frames[i];_,_,qc,qv=new_frames[pa]
  a0=int(np.argmin(np.linalg.norm(pc-oc[0],axis=1)));a1=int(np.argmin(np.linalg.norm(qc-nc[0],axis=1)))
  for j,o in enumerate(cols):
   z=np.asarray(dense[o:o+a["sides"]],dtype=np.int32);z=z[z>=0];t=(.16,.64)[j] if len(cols)==2 else .5
   p=(1-t)*pv[a0]+t*ov[0];v=(1-t)*qv[a1]+t*nv0[0]
   old=unit(p) if np.linalg.norm(p)>1e-8 else ov[0];new=unit(v) if np.linalg.norm(v)>1e-8 else nv0[0]
   apply(z,old,new)
 changed=np.flatnonzero(np.any(flow!=old_flow,axis=1));need(set(map(int,changed))<=checked and np.all(np.isfinite(flow)) and np.max(np.abs(np.linalg.norm(flow,axis=1)-1))<2.e-6,"only exact dependent field addresses changed, all normalized")
 return (np.ascontiguousarray(new_adult,dtype=np.float32),flow,old_birth.copy()),{"selected_axes":len(selected),"prior_flow_vertices_verified":len(checked),"changed_flow_vertices":len(changed),"changed_rest_vertices":len(diff),"unchanged_birth_vertices":len(old_birth),"unrelated_saved_flow_vertices_exact":len(flow)-len(checked)}
