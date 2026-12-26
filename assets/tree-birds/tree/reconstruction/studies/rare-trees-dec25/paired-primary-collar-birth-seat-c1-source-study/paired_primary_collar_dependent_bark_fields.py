"""Rebuild only original primary collar-dependent native adult bark fields.
The old exact native P/D/A fields are read against the actual independent
R3 stock receipt. Match the old source directional bake exactly before
updating the same original address. No new bark shader, organ, root, clock
or topology. Real nested parent skin collars follow parent grain, then
the living outgoing neck. Existing unrelated values remain byte-exact.
"""
import numpy as np
from grounded_bark import unit
from grounded_root_relief import need,digest
from asymmetric_bark_fields import axis_frame
def update_primary_fields(meta,dense,old_adult,new_adult,old_rest,old_flow,old_birth,layout,witness,species):
 nv=len(old_adult);axes=meta["axes"];need(np.array_equal(old_adult,old_rest) and old_flow.shape==(nv,3) and old_birth.shape==(nv,) and old_flow.dtype==old_birth.dtype==old_adult.dtype==new_adult.dtype==np.float32,"exact actual existing native physical bark fields")
 affected={q["axis"] for q in layout};need(all(axes[i]["order"]==1 and axes[i]["parent"]==0 for i in affected),"actual original selected primary branch collars")
 allowed=np.unique(np.concatenate([np.r_[q["rings"][:q["free_prefix_rings"]].reshape(-1),q["collars"].reshape(-1)] for q in layout]));allowed=allowed[allowed>=0]
 diff=np.flatnonzero(np.any(old_adult!=new_adult,axis=1));need(np.all(np.isin(diff,allowed)),"only original unoccupied proximal neck/collar vertices can move")
 selected={0}|affected|{a["id"] for a in axes if a["parent"] in affected}
 old_frames={i:axis_frame(axes[i],dense,meta,old_adult) for i in selected};new_frames={i:axis_frame(axes[i],dense,meta,new_adult) for i in selected}
 flow=old_flow.copy();checked=set();rows={q["axis"]:q for q in witness}
 def apply(z,ov,nv1):
  z=np.asarray(z,dtype=np.int32);need(np.all(z>=0) and not set(map(int,z))&checked,"same unique original native field address")
  old=np.broadcast_to(np.asarray(ov,dtype=np.float32),(len(z),3));need(np.array_equal(old_flow[z],old),"actual prior local tangent must match the original source bake exactly")
  flow[z]=np.asarray(nv1,dtype=np.float32);checked.update(map(int,z))
 for i in sorted(affected):
  oi,mask,_,v0=old_frames[i];ni,nm,_,v1=new_frames[i];need(np.array_equal(oi,ni) and np.array_equal(mask,nm),"same original native ring membership")
  for k in range(oi.shape[0]):apply(oi[k,mask[k]],v0[k],v1[k])
 for a in axes[1:]:
  i=a["id"];pa=a["parent"];cols=meta["collar_offsets"][i]
  if not cols or not(i in affected or pa in affected):continue
  need(i in selected and pa in selected,"actual affected primary collar/branch child neighborhood")
  _,_,oc,ov=old_frames[i];_,_,pc,pv=old_frames[pa];_,_,nc,nv0=new_frames[i];_,_,qc,qv=new_frames[pa]
  a0=int(np.argmin(np.linalg.norm(pc-oc[0],axis=1)));a1=int(np.argmin(np.linalg.norm(qc-nc[0],axis=1)))
  for j,o in enumerate(cols):
   z=np.asarray(dense[o:o+a["sides"]],dtype=np.int32);z=z[z>=0];t=(.16,.64)[j] if len(cols)==2 else .5;tt=t
   if i in affected:
    if rows[i]["mode"]=="nested actual curved parent mantle":
     # Both nested loops lie on the physical parent skin. The first
     # retains parent axially; the inner follows it while gradually
     # turning onto the actual free outgoing neck.
     tt=(.0,.32)[j]
    else:
     tt=(.16,float(rows[i]["native_second_collar_blend"]))[j]
   p=(1-t)*pv[a0]+t*ov[0];v=(1-tt)*qv[a1]+tt*nv0[0]
   old=unit(p) if np.linalg.norm(p)>1e-8 else ov[0];new=unit(v) if np.linalg.norm(v)>1e-8 else nv0[0];apply(z,old,new)
 changed=np.flatnonzero(np.any(flow!=old_flow,axis=1));need(set(map(int,changed))<=checked and np.all(np.isfinite(flow)) and np.max(np.abs(np.linalg.norm(flow,axis=1)-1))<2.e-6,"only actual local dependent field addresses changed and normalized")
 return (np.ascontiguousarray(new_adult,dtype=np.float32),flow,old_birth.copy()),{"actual_primary_axes":sorted(affected),"actual_related_axis_count":len(selected),"old_flow_addresses_exact":len(checked),"changed_flow_vertices":len(changed),"changed_rest_vertices":len(diff),"all_birth_count_exact":len(old_birth),"unrelated_saved_flow_vertices_exact":len(flow)-len(checked)}
