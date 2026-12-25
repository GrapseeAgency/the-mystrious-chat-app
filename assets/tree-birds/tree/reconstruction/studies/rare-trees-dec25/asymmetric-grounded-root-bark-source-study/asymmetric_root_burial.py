"""Second, separately authored asymmetric root burial on exact grounded revisions.

Actual V5.2 f506 root-crop shows seven broad grey exposed toes. Original distal
root tips are buried: the visible long toes are broad soil intersection surfaces.
Keep every existing axis, welded parent socket, XY coordinate, canopy host, and
already buried distal ring. Give only a few proximal shoulder sectors visible
load-bearing relief; most roots disappear naturally below grade immediately
beyond their collars. One continuous monotone grade-relative column map means
shared trunk/root tissue stays integrated. No native launch or source writes.
"""
from __future__ import annotations
import numpy as np
from grounded_root_relief import need,grade,heights,norm,smooth,cross_width
BURIED_PRESETS={
 "ginkgo":{"visible_end":(.19,.11,.28,.08,.23,.09,.15),"shoulder_factor":(.70,.50,.76,.35,.65,.38,.66),"top_radius":.77,"buried_width":.48},
 "sweetgum":{"visible_end":(.12,.26,.16,.10,.31,.14,.22),"shoulder_factor":(.55,.74,.60,.39,.83,.50,.69),"top_radius":.83,"buried_width":.47}}
def bury_more(original,roots,kind,allowed,trunk):
 need(kind in BURIED_PRESETS and original.dtype==np.float32,"source float32")
 out=original.copy();pres=BURIED_PRESETS[kind];iids=np.asarray(allowed,dtype=np.int32);q=original[iids].astype(np.float64);xy=q[:,:2];h=heights(q)
 sum_delta=np.zeros(len(q));weight=np.zeros(len(q))
 for root in roots:
  i=root["axis"];r=np.asarray(root["rings"],dtype=np.int32)
  orig=original[r].astype(np.float64);cent=orig.mean(axis=1);d=norm(cent[-1,:2]-cent[0,:2])
  if np.linalg.norm(d)<.99:continue
  ss=np.column_stack((cent[:,:2]@d,cent[:,:2]@np.array([-d[1],d[0]])))
  if np.any(np.diff(ss[:,0])<=1e-8):continue
  side=np.array([-d[1],d[0]]);width=np.asarray([cross_width(a,d) for a in orig])
  rad=width[0];active=float(smooth(.0008,.009,rad))
  if active<=0.:continue
  x=np.linspace(0.,1.,len(orig));p=xy@d;lateral=xy@side
  u=np.interp(p,ss[:,0],x);path=np.interp(p,ss[:,0],ss[:,1])
  original_heights=np.asarray([heights(a) for a in orig]);low=original_heights.min(axis=1);high=original_heights.max(axis=1)
  top0=max(0.,min(high[0]*pres["shoulder_factor"][i-1],rad*pres["top_radius"]))
  tip=min(high[-1],-.001);e=pres["visible_end"][i-1];bury=rad*pres["buried_width"]
  target=np.where(x<=e,top0*(1.-smooth(0.,e,x))**1.30,tip*smooth(e,min(.74,e+.29),x))
  bottom=np.minimum(-bury*(1.-.26*x),target-.9*width)
  # One continuous affine grade map at each XY location, not a separate displaced
  # tube, and the same map is applied to nearby trunk and all collar vertices.
  k=np.clip((target-bottom)/np.maximum(high-low,1e-9),.42,1.12)
  shift=np.minimum(np.minimum(0.,bottom-k*low),target-k*high)
  # Smooth lateral field extends across the shared trunk/parent socket. The
  # complete deformation is a pointwise convex blend of monotone z maps.
  # This leaves XY unchanged, avoids roots growing into adjacent roots.
  lim=np.interp(p,ss[:,0],width)
  lim=np.maximum(lim,rad*.43)
  lat=np.abs(lateral-path)
  w=(1.-smooth(lim*1.05,lim*2.65,lat))*smooth(ss[0,0]*.45,ss[0,0]*.86,p)*active
  # Distal taper is a smooth horizontal transition into the exact original root.
  w*=1.-smooth(.72,.94,u)
  v=np.interp(p,ss[:,0],k);b=np.interp(p,ss[:,0],shift)
  # Preserve tissue above the affected basal root plane; preserve sufficient
  # deep soil below the shift. Slopes are strictly positive on all four pieces.
  H=max(high.max()+rad*.35,rad*2.7);F=max(H+rad*2.75,H*1.65)
  D=np.maximum(np.abs(b)*1.75,rad*1.25)
  atH=v*H+b;need(np.all(atH<F) and np.all(D+b>0.),"positive column-map slopes")
  y=np.where(h< -D,h,np.where(h<0.,-D+(D+b)*(h+D)/D,np.where(h<=H,v*h+b,np.where(h<F,atH+(F-atH)*(h-H)/(F-H),h))))
  sum_delta+=w*(y-h);weight+=w
 # Blend all root sector fields on each original XY column. This is a
 # monotone vertical function with constant weights within each XY column.
 delta=sum_delta/np.maximum(1.,weight)
 q[:,2]+=delta;out[iids]=q.astype(np.float32)
 # The original buried basal ngon is non-planar. Its old triangulation already
 # crosses one adjacent buried face at adulthood. Seat this existing cap on one
 # plane below its actual adjacent tissue, without adding faces or changing XY.
 # Keep exact dormant keys unchanged.
 if np.any(delta!=0.):
  cap=np.asarray(trunk[0],dtype=np.int32);need(np.all(cap>=0) and len(cap)==42,"exact original basal cap")
  rings=np.asarray(trunk[1:8],dtype=np.int32);rings=rings[rings>=0]
  rr=np.linalg.norm(out[cap,:2],axis=1).max();near=iids[(np.linalg.norm(out[iids,:2],axis=1)<=rr+.012)&(~np.isin(iids,cap))]
  under=np.unique(np.r_[rings,near]);need(len(under)>30,"existing buried support tissue")
  depth=min(float(out[cap,2].min()),float(out[under,2].min())-max(.0002,float(rr)*.008),float(np.min(grade(out[cap,0],out[cap,1])))-.003)
  out[cap,2]=np.float32(depth)
 return out
def bury_at_age(original,roots,kind,allowed,trunk,age):
 # Do not rework the very small original root/collar contacts. The extra
 # visible shoulder correction gradually enters with the first thicker
 # nursery wood. Composition is a convex blend of the previous source and
 # the monotonic new vertical map; all adult coordinates are unchanged from
 # the independently evaluated stronger burial candidate above.
 need(0.<=age<=1.,"exact structural age")
 if age<=.18:return original.copy()
 revised=bury_more(original,roots,kind,allowed,trunk)
 if age>=.29:return revised
 w=float(smooth(.18,.29,age))
 result=original.copy()
 result[:,2]=(original[:,2].astype(np.float64)*(1.-w)+revised[:,2].astype(np.float64)*w).astype(np.float32)
 return result
