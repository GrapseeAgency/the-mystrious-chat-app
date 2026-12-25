"""Ginkgo and Sweetgum tapered fine visible buttress and seated root transitions, additive r3 study.

Uses exactly the r2 native root-ring and collar topology; original trunk, all
other wood, every organ host, and the two most distal root rings stay exact.
Individual widths physically taper instead of merely burying seven rounded
wide feet. Genuine ring centers, irregularity and underlying soil grade
remain; outer, low fine tongues become visible asymmetrically. This is source
geometry only, not approved native optics. All-age own/foreign local surface
intersection screening required before authoring.
"""
from __future__ import annotations
import numpy as np,hashlib
from grounded_root_relief import grade,smooth,norm,need
# Root identities and asymmetric profile, indexed by actual original root ID.
# Values are fractions of each real old visible width and mature root height.
# Root 3 extends later and finer; root 4 stays largely embedded. None is a
# camera-facing mask or a uniform overall root scale.
PROFILES={"ginkgo":{
 1:{"width":(.74,.49,.31,.23),"top":(1.,.76,.17,.020,-.18)},
 2:{"width":(.72,.46,.29,.21),"top":(1.,.32,.055,-.17,-.55)},
 3:{"width":(.79,.57,.37,.25),"top":(1.,.75,.30,.11,.020,-.22)},
 4:{"width":(.68,.47,.29,.21),"top":(1.,.20,-.19,-.56)},
 5:{"width":(.77,.53,.34,.23),"top":(1.,.70,.26,.072,-.10)},
 6:{"width":(.71,.45,.28,.21),"top":(1.,.28,.055,-.18,-.55)},
 7:{"width":(.70,.44,.28,.20),"top":(1.,.43,.17,.035,-.15)}},
 "sweetgum":{
 1:{"width":(.72,.43,.28,.20),"top":(1.,.31,.085,-.14,-.50)},
 2:{"width":(.80,.58,.37,.25),"top":(1.,.73,.23,.070,-.15)},
 3:{"width":(.77,.53,.34,.24),"top":(1.,.47,.13,.025,-.21)},
 4:{"width":(.69,.43,.27,.20),"top":(1.,.32,.055,-.19,-.62)},
 5:{"width":(.81,.59,.38,.27),"top":(1.,.80,.34,.095,.019,-.18)},
 6:{"width":(.75,.48,.30,.22),"top":(1.,.39,.085,.015,-.22)},
 7:{"width":(.68,.42,.27,.19),"top":(1.,.55,.19,.035,-.18)}}}
def digest(q):return hashlib.sha256(np.ascontiguousarray(q).tobytes()).hexdigest()
def local_xy_dirs(center):
 d=np.empty((len(center),2),dtype=np.float64)
 for i in range(len(center)):
  local=center[min(i+1,len(center)-1),:2]-center[max(i-1,0),:2]
  d[i]=norm(local)
 return d
def ring_result(q,root,p,weight):
 # Physical width measured along each actual ring's local transverse direction.
 cent=q.mean(axis=1);dirs=local_xy_dirs(cent);need(np.min(np.linalg.norm(dirs,axis=1))>.95,"existing real root centerline")
 side=np.stack((-dirs[:,1],dirs[:,0]),axis=1)
 radial=np.einsum("ijk,ik->ij",q[:,:,:2]-cent[:,None,:2],side)
 W=np.ptp(radial,axis=1);need(np.all(W>1e-7),"existing mature root has distinct positive cross-section")
 # Keep deep distal root taper exactly. A smoothly decelerating width
 # envelope walks backwards from the genuine distal root width so that
 # narrowing the visible portion never introduces a hidden reverse bulge.
 n=len(q);target=W.copy()
 f=np.interp(np.arange(n),[0,1,2,3,5,8,n-2,n-1],[*p["width"],.36,.69,1.,1.])
 target[:n-2]=np.minimum(W[:n-2],W[:n-2]*f[:n-2])
 for i in range(n-3,-1,-1):target[i]=max(target[i],target[i+1]*1.025)
 # Very small developmental differences may have non-monotone exact old
 # cross-sections; require proposed taper never widens the prior root above
 # that source cross-section. Preserve exact first/last existing IDs.
 target=np.minimum(target,W)
 ratio=np.clip(target/W,.12,1.)
 h=q[:,:,2]-grade(q[:,:,0],q[:,:,1]);old_top=h.max(axis=1);bottom=h.min(axis=1)
 # Actual first shoulder height remains the source per age; other tips follow
 # irregular individually defined low physical exposure fractions.
 h0=max(float(old_top[0]),0.)
 need(h0>0,"physical root emerges before changing actual above-grade taper")
 top=np.asarray(old_top).copy();new_bottom=bottom.copy()
 # Never leave a raised visible ring dangling as an apparently detached wedge.
 # Preserve actual buried depth where it already exists, but taper a shallow
 # load-bearing section below the exact source soil where necessary.
 active_above=np.flatnonzero(old_top>.003)
 if len(active_above):
  limit=min(n-2,max(len(p["top"]),int(active_above[-1])+1))
  new_bottom[:limit]=np.minimum(bottom[:limit],-np.minimum(.010,W[:limit]*.08))
 for j,m in enumerate(p["top"]):
  if j==0:continue
  # Target height lies between original buried base and a fine near-grade
  # real upper root; arm never extends past its existing structural rings.
  exact=h0*m
  low=new_bottom[j]+min(.008,.15*W[j]);upper=max(h0*.90,old_top[j],low+.001)
  # Never pull deep horizontal load-bearing root tissue up to make a picture.
  # Raise only shallow already near-grade terminal tissue; leave wholly
  # embedded original outer root body exactly in its prior depth.
  if old_top[j]<-.035:continue
  if exact<0. and old_top[j]<0.:continue
  top[j]=np.clip(exact,low,upper)
 # Blend one further underground boundary to the actual original; deep distal
 # geometry never moves vertically or laterally.
 if len(p["top"])<n-2:
  j=len(p["top"]);top[j]=min(old_top[j],old_top[j-1]-.001) if old_top[j-1]<0 else old_top[j]
 for j in range(n-2,n):top[j]=old_top[j]
 target_h=new_bottom[:,None]+(top-new_bottom)[:,None]*np.clip((h-bottom[:,None])/np.maximum(old_top-bottom,1e-10)[:,None],0.,1.)
 surface=smooth(-.047,.006,h)
 h_new=h+(target_h-h)*weight*surface
 # Slim, rounded-triangular cambial shoulders: narrower crest and outward
 # footing than a whole constant-width ellipsoid. Underground support stays
 # broad for the actual loading shoulder, without a flat cut or hidden root.
 slender=.12*smooth(-.045,.06,h_new)
 slender*=np.interp(np.arange(n),[0,1,2,4,7,n-2,n-1],[.55,.9,1.,.8,.3,0.,0.])[:,None]
 xy_ratio=1.-(1.-ratio[:,None]*(1.-slender))*smooth(-.042,.020,np.maximum(h,h_new))
 # Only an actual mature r2 original near-grade tissue is changed; the early
 # individual root bank and its younger local geometry remain distinct.
 shift=radial[:,:,None]*(xy_ratio[:,:,None]-1.)*side[:,None,:]*weight
 result=q.copy();result[:,:,:2]+=shift
 result[:,:,2]=h_new+grade(result[:,:,0],result[:,:,1])
 result[n-2:]=q[n-2:]
 return result,{"original_width":W,"target_width":np.ptp(np.einsum("ijk,ik->ij",result[:,:,:2]-cent[:,None,:2],side),axis=1),"old_height":old_top,"new_height":(result[:,:,2]-grade(result[:,:,0],result[:,:,1])).max(axis=1)}
def reshape(original,roots,kind,age):
 need(original.dtype==np.float32 and len(roots)==7,"actual native float32 root bank")
 weight=float(smooth(.236,.404,age));out=original.copy();receipt=[]
 if weight<=0:return out,[]
 for root in roots:
  i=root["axis"];p=PROFILES[kind][i];ids=np.asarray(root["rings"],dtype=np.int32);cols=np.asarray(root["collars"],dtype=np.int32)
  need(ids.shape==(13,14) and cols.shape==(2,14),"exact existing root and continuous parent collar")
  q=original[ids].astype(np.float64);h=q[:,:,2]-grade(q[:,:,0],q[:,:,1])
  if h[0].max()<=1e-5 or np.min(np.ptp(q[:,:,:2],axis=1).max(axis=1))<1e-6:continue
  new,w=ring_result(q,root,p,weight)
  out[ids]=new.astype(np.float32)
  # Existing two welded root collar loops follow the actual new first-ring
  # displacement gently, using exact topological edge correspondence. No new
  # hole, overlapping separate buttress, cap, or parent trunk geometry.
  correction=new[0]-q[0];phase=np.asarray(root["collar_to_first_ring"],dtype=np.int32)
  need(len(phase)==14 and len(np.unique(phase))==14,"actual exact first collar-to-root ring edges")
  out[cols[0]]=(original[cols[0]].astype(np.float64)+correction[phase]*.17).astype(np.float32)
  out[cols[1]]=(original[cols[1]].astype(np.float64)+correction[phase]*.54).astype(np.float32)
  need(np.array_equal(out[ids[-2:]],original[ids[-2:]]),"exact existing distal root body and cap")
  a=out[ids].astype(np.float64);z=a[:,:,2]-grade(a[:,:,0],a[:,:,1]);old_h=h
  # Measure actual near-grade visible width on each true source ring.
  cent=q.mean(axis=1);d=local_xy_dirs(cent);side=np.stack((-d[:,1],d[:,0]),axis=1)
  old=np.einsum("ijk,ik->ij",q[:,:,:2]-cent[:,None,:2],side);newrad=np.einsum("ijk,ik->ij",a[:,:,:2]-cent[:,None,:2],side)
  def vv(rad,hi):
   return [float(np.ptp(rad[j,hi[j]>.004])) if np.any(hi[j]>.004) else 0. for j in range(13)]
  receipt.append({"axis":i,"old_width_m":w["original_width"].tolist(),"candidate_width_m":np.ptp(newrad,axis=1).tolist(),
                  "old_visible_width_m":vv(old,old_h),"candidate_visible_width_m":vv(newrad,z),
                  "old_max_above_m":old_h.max(axis=1).tolist(),"candidate_max_above_m":z.max(axis=1).tolist(),
                  "candidate_min_above_m":z.min(axis=1).tolist(),"candidate_suspended_visible_rings_after_first":int(np.count_nonzero((z[1:].max(axis=1)>.004)&(z[1:].min(axis=1)>0.))),
                  "exact_distal_rings_unchanged":True})
 allowed=np.unique(np.asarray([j for r in roots for part in (r["rings"],r["collars"]) for row in part for j in row],dtype=np.int32))
 changed=np.flatnonzero(np.any(out!=original,axis=1));need(np.all(np.isin(changed,allowed)),"only existing source root and collar vertices, original trunk and all other wood exact")
 return out,receipt
