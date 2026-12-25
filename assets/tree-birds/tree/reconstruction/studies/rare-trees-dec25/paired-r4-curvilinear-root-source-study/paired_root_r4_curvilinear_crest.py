"""Original Ginkgo and Sweetgum r3 root crest-to-buried-root transition candidate.

Actual matched r3 optical samples show squat radial tabs and flat fin edges. Actual source grade section
widths and upper root levels show two to four exposed rings and abrupt
proximal height ramps. Work on the same seven continuous existing woody axes
and collars, differentiate actual exposed crest lengths and narrowing grade
contact, keep lower support and exact distal roots. No added roots, artificial
occlusion, camera trick, soil adjustment or native launch.
"""
from __future__ import annotations
import hashlib
import numpy as np
from grounded_root_relief import grade,smooth,need
# Independent, species-specific physical profiles derived from measured r3
# mature source section widths and top heights. Entries are per actual original
# proximal ring. Top normalized to the initial observed shoulder height.
# The width applies to the grade-crossing section, not its whole buried body.
# Deep original ring coordinates beyond the short local crest stay exact.
GINKGO={
 1:{"top":[1.,.68,.37,.145,.025,-.30,-.92],"width":[.80,.59,.34,.16,.045,0,0]},
 2:{"top":[.94,.46,.08,-.30,-.82],"width":[.81,.42,.075,0,0]},
 3:{"top":[1.,.71,.39,.18,.035,-.35,-.92],"width":[.82,.64,.43,.22,.065,0,0]},
 4:{"top":[.90,.41,.075,-.46,-.95],"width":[.84,.38,.060,0,0]},
 5:{"top":[1.,.65,.34,.13,.024,-.36,-.90],"width":[.80,.57,.33,.14,.040,0,0]},
 6:{"top":[.97,.45,-.20,-.95,-2.0],"width":[.80,.45,0,0,0]},
 7:{"top":[1.,.70,.41,.17,.030,-.32,-.90],"width":[.86,.78,.68,.25,.16,0,0]}}
def digest(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def cross_grade_width(l,h):
 l=np.asarray(l,dtype=np.float64);h=np.asarray(h,dtype=np.float64);mask=h>0
 q=list(l[mask]);hn=np.roll(h,-1);ln=np.roll(l,-1)
 for j in range(len(l)):
  if mask[j]!=(hn[j]>0):q.append(l[j]+(-h[j])*(ln[j]-l[j])/(hn[j]-h[j]))
 return 0. if len(q)<2 else float(np.ptp(q))
def sides(q):
 c=q.mean(axis=1);d=np.gradient(c[:,:2],axis=0);d/=np.maximum(np.linalg.norm(d,axis=1)[:,None],1e-12)
 return c,np.stack((-d[:,1],d[:,0]),axis=1)
def measure(q):
 q=q.astype(np.float64);c,side=sides(q);rad=np.einsum("ijk,ik->ij",q[:,:,:2]-c[:,None,:2],side);h=q[:,:,2]-grade(q[:,:,0],q[:,:,1])
 station=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c[:,:2],axis=0),axis=1))]
 top=h.max(axis=1);low=h.min(axis=1);cross=np.array([cross_grade_width(a,b) for a,b in zip(rad,h)])
 last=max(np.flatnonzero(top>0),default=-1)
 exposed=0.
 if last>=0:
  exposed=station[last]
  if last+1<len(station):exposed+=float((station[last+1]-station[last])*top[last]/(top[last]-top[last+1]))
 return {"station_m":station.tolist(),"upper_height_m":top.tolist(),"lower_height_m":low.tolist(),"grade_section_width_m":cross.tolist(),"full_buried_section_width_m":np.ptp(rad,axis=1).tolist(),
    "effective_exposed_crest_length_m":float(exposed),"estimated_grade_footprint_m2":float(np.trapz(cross,station)),"above_grade_point_count":int(np.count_nonzero(h>.004)),"suspended_ring_count_after_first":int(np.count_nonzero((top[1:]>.004)&(low[1:]>0)))}
def candidate(q,config,weight):
 c,side=sides(q);rad=np.einsum("ijk,ik->ij",q[:,:,:2]-c[:,None,:2],side)
 h=q[:,:,2]-grade(q[:,:,0],q[:,:,1]);top=h.max(axis=1);bottom=h.min(axis=1)
 h0=float(top[0]);cross0=cross_grade_width(rad[0],h[0]);need(h0>1e-6 and cross0>1e-6,"existing physically exposed initial shoulder")
 p=np.array(config["top"],dtype=np.float64);w=np.array(config["width"],dtype=np.float64);n=len(p)
 need(n+2<len(q),"preserve deep and original distal root")
 # First affected station transitions continuously into unchanged older
 # original support, rather than lifting all seven roots above the grade.
 t=top.copy();targets=p*h0
 for j in range(n):
  # Positive crest can continue only along an actual original proximal ring
  # with sufficient existing root depth and section width. No invented root.
  if targets[j]>0 and top[j]<-max(.14,1.6*h0):continue
  if targets[j]<=0 and top[j]<=targets[j]: 
   # Continue underground gradually where old upper tissue dives deeply.
   limit=max(.025,1.02*h0);t[j]=min(targets[j],top[j]+limit)
  else:t[j]=targets[j]
 # Rejoin the real old buried top over the following two native rings, not a
 # disconnected edge or flat cap. Older fully distal ring bytes unchanged.
 for j in (n,n+1):
  t[j]=top[j]+(t[n-1]-top[n-1])*(.25 if j==n else .075)
 t=t*weight+top*(1.-weight)
 lo=bottom+.27*(top-bottom)
 t=np.maximum(t,lo+.05*(top-lo))
 frac=np.clip((h-lo[:,None])/np.maximum(top[:,None]-lo[:,None],1e-12),0.,1.)
 new_h=h+(t-top)[:,None]*frac
 # Root cross sections remain lower-load-bearing and asymmetric. Solve
 # for the real polygon grade crossing width on that retained native ring.
 # Only upper tissue near/below grade gets narrowed. Deep support vertices
 # and actual old root path still remain, as does every already closed face.
 result=q.copy()
 for j in range(n):
  if t[j]<=0:continue
  base=cross_grade_width(rad[j],new_h[j]);desired=w[j]*cross0
  if base<=1e-9 or desired<=0:continue
  target=base*(1.-weight)+min(desired,base)*weight
  k=smooth(-max(.025,.46*(top[j]-bottom[j])),-.003,new_h[j])
  def transverse(a):return rad[j]*(1.-(1.-a)*k)
  lo0,hi0=.13,1.
  for _ in range(24):
   mid=(lo0+hi0)*.5
   if cross_grade_width(transverse(mid),new_h[j])<target:lo0=mid
   else:hi0=mid
  lat=transverse((lo0+hi0)*.5);shift=(lat-rad[j])[:,None]*side[j][None,:]
  result[j,:,:2]+=shift
 result[:,:,2]=new_h+grade(result[:,:,0],result[:,:,1])
 result[n+2:]=q[n+2:]
 return result
def reshape(old,roots,age,species="ginkgo"):
 need(species in ("ginkgo","sweetgum") and old.dtype==np.float32 and len(roots)==7,"exact real original native root key")
 out=old.copy();receipts=[]
 # Actual shorter juvenile root-bank sections failed when the adult crest was
 # imposed too early. Preserve all nineteen? No: preserve the observed earlier
 # stage keys through .807. The extended cambial shoulder appears gradually
 # only as the source trunk becomes strongly mature.
 w=float(smooth(.807,.955,age))
 if w<=0:return out,receipts
 for root in roots:
  i=root["axis"];rs=np.asarray(root["rings"],dtype=np.int32);cs=np.asarray(root["collars"],dtype=np.int32)
  q=old[rs].astype(np.float64);h=q[:,:,2]-grade(q[:,:,0],q[:,:,1])
  if h[0].max()<1e-6 or np.min(np.ptp(q[:,:,:2],axis=1).max(axis=1))<1e-6:continue
  z=candidate(q,(GINKGO if species=="ginkgo" else SWEETGUM)[i],w);out[rs]=z.astype(np.float32)
  correction=z[0]-q[0];phase=np.asarray(root["collar_to_first_ring"],dtype=np.int32);need(len(phase)==14 and len(np.unique(phase))==14,"exact original connected collar ring correspondence")
  out[cs[0]]=(old[cs[0]].astype(np.float64)+.20*correction[phase]).astype(np.float32)
  out[cs[1]]=(old[cs[1]].astype(np.float64)+.58*correction[phase]).astype(np.float32)
  need(np.array_equal(out[rs[-2:]],old[rs[-2:]]),"exact pre-existing distal buried root source")
  before,after=measure(q),measure(out[rs])
  receipts.append({"axis":i,"before":before,"after":after})
  need(after["suspended_ring_count_after_first"]==0,"no visible floating root rings")
 rootids=np.unique(np.asarray([j for r in roots for n in ("rings","collars") for a in r[n] for j in a],dtype=np.int32))
 diff=np.flatnonzero(np.any(out!=old,axis=1));need(np.all(np.isin(diff,rootids)),"keep all original unrelated wood and trunk exact")
 return out,receipts

SWEETGUM={
 1:{"top":[.97,.46,-.20,-1.30,-2.2],"width":[.82,.43,0,0,0]},
 2:{"top":[1.,.72,.23,.045,-.64,-1.43,-1.94],"width":[.84,.64,.39,.14,0,0,0]},
 3:{"top":[1.,.63,.31,.13,.026,-.37,-.91],"width":[.82,.56,.31,.15,.040,0,0]},
 4:{"top":[.96,.39,-.80,-2.50,-3.60],"width":[.80,.42,0,0,0]},
 5:{"top":[1.,.77,.44,.19,.038,-.32,-.88],"width":[.86,.68,.45,.24,.060,0,0]},
 6:{"top":[.99,.65,.33,.13,.024,-.34,-.90],"width":[.83,.62,.37,.17,.045,0,0]},
 7:{"top":[1.,.72,.39,.15,.022,-.38,-.90],"width":[.86,.72,.53,.25,.080,0,0]}}
