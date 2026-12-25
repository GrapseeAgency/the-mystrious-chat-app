"""Ginkgo's existing order-5 pachycaulous spur body correction.

Source-only geometry. Never rebuild topology or add actors/axes. Three native
rings per existing shoot retain true centreline, birth, actual mature first
ring and zipper into long shoot, existing material/host/leaf IDs. The
needlepoint taper was inappropriate for real long-lived stubby Ginkgo spurs, but
a hair-thin parent is not magically repaired by a larger distal lump. A
separate support correction is needed for spurs whose existing base diameter
is under 1 mm. Do not use these candidate positions before the actual all-age
local collision gate and native reopen/optical acceptance.
"""
from __future__ import annotations
import hashlib,math
import numpy as np
SOURCE={
 "adult_original_cache_sha256":"ae69af77608df70790e410f32a1210738f6de33dc4973e710984a86902f852b9",
 "adult_r2_actual_sha256":"dbbf8c884d8f67d3bbddde69efe8a753afb797313cf2e3e1b7e4c793846599b4",
 "current_native_master_sha256":"52144e8ce9ed117a9af3d5933e66634064a26b3fc2fc84b3cd42dbbf993965f9",
 "birth_min_base_radius_m":.0005}
def need(x,m):
 if not bool(x):raise RuntimeError(m)
def digest(q):return hashlib.sha256(np.ascontiguousarray(q).tobytes()).hexdigest()
def smooth(a,b,x):
 t=np.clip((x-a)/np.maximum(b-a,1e-12),0.,1.);return t*t*(3.-2.*t)
def layout(meta,dense,bank):
 """Extract existing true source indices, with no invented branch or ring."""
 axes=[a for a in meta["axes"] if a["order"]==5]
 need(len(axes)==14440 and all((a["rings"],a["sides"])==(3,6) for a in axes),"exact authored Ginkgo spur set")
 need(all(len(meta["collar_offsets"][a["id"]])==0 and meta["axes"][a["parent"]]["order"] in (3,4,6) for a in axes),"actual fine spur zipper to original long-shoot tissue")
 ids=np.asarray([[int(v) for v in dense[meta["offset"][a["id"]]:meta["offset"][a["id"]]+18]] for a in axes],dtype=np.int32).reshape(-1,3,6)
 need(np.all(ids>=0)&(len(np.unique(ids))==ids.size) and ids.max()<len(bank),"actual original distinct intact rings including exact cap")
 a0=np.asarray(bank[ids],dtype=np.float64);cent=a0.mean(axis=2);R=np.linalg.norm(a0-cent[:,:,None,:],axis=3).mean(axis=2)
 L=np.linalg.norm(cent[:,2]-cent[:,0],axis=1)
 ids0=np.asarray([a["id"] for a in axes],dtype=np.int32);start=np.asarray([a["start"] for a in axes],dtype=np.float64);full=np.asarray([a["full"] for a in axes],dtype=np.float64)
 own=np.asarray([a["radius"] for a in axes],dtype=np.float64)
 supported=R[:,0]>=SOURCE["birth_min_base_radius_m"]
 # Species-specific stoutness preserves source's own physical radius ranges
 # and actual existing neck. No absolute full-tree enlargement or hidden
 # stand-in. The original narrow base zipper remains exactly in place.
 body=np.maximum(R[:,1],np.minimum.reduce([own*.78,R[:,0]*1.26,L*.058]))
 tip=np.maximum(R[:,2],np.minimum.reduce([body*.86,R[:,0]*1.02+0.00020,own*.72,L*.05]))
 need(np.all(body[supported]>=R[supported,1]) and np.all(tip[supported]>=R[supported,2]) and np.all(tip[supported]<=.003),"bounded genuine stub thickness")
 witness={"actual_original_axes":len(axes),"supported_necks_diameter_at_least_1mm":int(supported.sum()),
          "too_thin_necks_held":int((~supported).sum()),"original_host_tip_diameter_median_m":float(2*np.median(R[:,2])),
          "supported_original_tip_diameter_median_m":float(2*np.median(R[supported,2])),
          "candidate_supported_tip_diameter_median_m":float(2*np.median(tip[supported])),
          "candidate_supported_tip_diameter_range_m":[float(2*tip[supported].min()),float(2*tip[supported].max())],
          "maximum_candidate_body_radius_m":float(body[supported].max()),"all_existing_first_rings_unchanged":True}
 return {"axis_ids":ids0,"ring_ids":ids,"adult_radii":R,"adult_centers":cent,"adult_length":L,"birth":start,"full":full,"body":body,"tip":tip,"eligible":supported,"witness":witness}
def proposed(bank,layout,age,accepted=None):
 """Apply only candidate/accepted distal ring radii to the actual existing bank.

 The ring center and old eccentric angular directions are retained. A very
 early collapsed cap may borrow the exact existing middle ring radial frame,
 but never creates tissue before the original structural age. The actual
 initial base ring and all its parent zipper vertices stay unchanged.
 """
 need(bank.dtype==np.float32 and bank.ndim==2 and bank.shape[1]==3,"actual source float32 bank")
 fixed=layout["eligible"] if accepted is None else np.asarray(accepted,dtype=bool)&layout["eligible"]
 ids=layout["ring_ids"];a=bank[ids].astype(np.float64);cent=a.mean(axis=2);v=a-cent[:,:,None,:];R=np.linalg.norm(v,axis=3).mean(axis=2)
 current=R[:,0];adult=layout["adult_radii"][:,0]
 live=smooth(layout["birth"],layout["full"],age)
 # Continuous width relative to the actual existing live cambium. No step
 # activation as the first leaf opens or a dormant leaf source appears.
 grown=np.clip(current/np.maximum(adult,1e-14),0.,1.)
 activation=smooth(0.,.82,live)*smooth(0.000035,.00035,current)
 correction=np.clip(grown**.78*activation,0.,1.)
 active=fixed&(live>0)&(correction>0)&(R[:,1]>3e-8)
 new=a.copy()
 for r,target in ((1,layout["body"]),(2,layout["tip"])):
  want=np.maximum(R[:,r],R[:,r]+(target-layout["adult_radii"][:,r])*correction)
  ix=np.flatnonzero(active&(want>R[:,r]+1e-8))
  if not len(ix):continue
  # Distal old radial shape is retained by a positive isotropic scale. If
  # a genuinely tiny early cap precision-collapsed, use the *existing* local
  # middle-ring radial geometry projected into the real distal tangent frame.
  rr=R[ix,r];base=v[ix,r];good=rr>1.5e-7
  if (~good).any():
   at=ix[~good];T=cent[at,2]-cent[at,1];T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-14)
   vv=v[at,1];vv=vv-np.sum(vv*T[:,None,:],axis=2,keepdims=True)*T[:,None,:]
   vv-=vv.mean(axis=1,keepdims=True);q=np.linalg.norm(vv,axis=2).mean(axis=1)
   base[~good]=vv;rr[~good]=q
  valid=rr>1e-9
  ix=ix[valid];base=base[valid];rr=rr[valid];base*=want[ix,None,None]/rr[:,None,None]
  new[ix,r]=cent[ix,r,None,:]+base
 out=bank.copy();ix=np.flatnonzero(active);out[ids[ix,1:].reshape(-1)]=new[ix,1:].astype(np.float32).reshape(-1,3)
 # Same exact base and every non-spur vertex, no movement of the centerline
 # beyond native float32 rounding. No replacement of original branch seats.
 need(np.array_equal(out[ids[:,0]],bank[ids[:,0]]),"exact first ring and true parent zipper boundary")
 actual=out[ids[ix,1:]].astype(np.float64);old_cent=cent[ix,1:];new_cent=actual.mean(axis=2)
 need(not len(ix) or np.max(np.abs(new_cent-old_cent))<2.5e-6,"existing centerlines retained to native quantization")
 return out,{"active_axes":int(len(ix)),"changed_vertices":int(np.count_nonzero(np.any(out!=bank,axis=1))),
             "exact_original_shape_key_sha256":digest(bank),"candidate_shape_key_sha256":digest(out)}
def actual_radius_metrics(bank,layout,mask=None):
 k=layout["eligible"] if mask is None else mask
 a=bank[layout["ring_ids"][k]].astype(np.float64);cent=a.mean(axis=2);R=np.linalg.norm(a-cent[:,:,None,:],axis=3).mean(axis=2)
 return {"count":len(a),"base_median_mm":float(np.median(R[:,0])*2000.),"body_median_mm":float(np.median(R[:,1])*2000.),"tip_median_mm":float(np.median(R[:,2])*2000.),"tip_max_mm":float(R[:,2].max()*2000.)}
