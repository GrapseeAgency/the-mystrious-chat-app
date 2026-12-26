"""R5 rounded physical root section, same original actual R4 ring topology.

R4 actual native same-lens root optics showed high, very narrow triangular
fin crests. The prior upper-width-only taper decoupled the visible tissue from
the wider underground body. Re-fit both sides of the same original ring as a
rounded upper cambial section and retained load-bearing lower section. The
actual older source supplies the full width, ring phase and stable root path;
the real local grade controls exposure, not a camera-facing fin or mask.
"""
from __future__ import annotations
import numpy as np
from grounded_root_relief import grade,smooth,need
# Existing true seven roots differ in physical original radius and length.
# Fractions of each actual root's first original R4 above-grade shoulder.
# Small lateral roots descend earlier; the broad actual major shoulders
# remain relatively low, and each real buried body is retained underneath.
PROFILES={
"ginkgo":{
1:(1.,.63,.29,.065,-.12),2:(.98,.32,-.10),3:(1.,.65,.32,.11,-.07),4:(.93,.20,-.18),5:(1.,.54,.24,.045,-.14),6:(.97,.28,-.15),7:(1.,.70,.36,.09,-.09)},
"sweetgum":{
1:(.99,.35,-.15),2:(1.,.64,.26,.055,-.12),3:(1.,.59,.27,.062,-.10),4:(.96,.28,-.20),5:(1.,.72,.37,.11,-.06),6:(1.,.57,.26,.065,-.11),7:(1.,.60,.27,.050,-.12)}}
def physical_frame(q):
 c=q.astype(np.float64).mean(axis=1)
 station=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c[:,:2],axis=0),axis=1))]
 d=np.gradient(c[:,:2],axis=0);d/=np.maximum(np.linalg.norm(d,axis=1)[:,None],1e-12)
 side=np.stack((-d[:,1],d[:,0]),axis=1)
 lat=np.einsum("ijk,ik->ij",q[:,:,:2]-c[:,None,:2],side)
 h=q[:,:,2]-grade(q[:,:,0],q[:,:,1])
 return c,station,d,side,lat,h
def rounded_ring(q,source,profile,species,axis,phase_seed,weight,first_blend=.43):
 # Source is prior exact R3 same body, used only for genuine angular order
 # and actual lower full section envelope. Preserve R4 exact path and age.
 C,station,D,S,L,H=physical_frame(q)
 OC,OS,OD,OSide,OL,OH=physical_frame(source)
 n,m=L.shape;need(n==13 and m==14 and np.all(np.diff(station)>1e-8),"actual original thirteen fourteen-sided root sections")
 top=H.max(1);bottom=H.min(1);width=np.ptp(L,axis=1);old_width=np.ptp(OL,axis=1)
 h0=float(top[0]);need(h0>1e-6 and np.min(width)>1e-6,"actual mature positive original root body")
 # A full-section width envelope is tied to the measured older full body
 # and real current root, not one synthetic scale for all roots.
 full=np.maximum(width,old_width)
 W=full.copy();e=len(profile)
 W[0]=min(max(full[:min(3,e)]),1.035*full[0])
 for j in range(1,e+2):W[j]=min(full[j],W[j-1]*(.992 if j<2 else .985))
 # Rejoin the real prior deeply buried lower body over the final stations.
 T=top.copy()
 for j,t in enumerate(profile):
  proposed=t*h0
  if proposed>0 and top[j]<-.12:continue
  if j==0:T[j]=min(top[j],proposed)
  elif proposed>=0:T[j]=min(top[j],max(proposed,0.))
  else:T[j]=min(top[j],proposed)
 # If old later top was spuriously lifted, that shallow original ring now
 # dives under grade; keep the existing deep continuation itself.
 for j in range(e,min(n,e+2)):
  T[j]=min(top[j],top[j]+(T[e-1]-top[e-1])*(.20 if j==e else .045))
 out=q.copy().astype(np.float64);theta=np.arange(m,dtype=np.float64)*2*np.pi/m
 for j in range(e+2):
  # True old angular phase is measured from the existing older root ring,
  # including the sign of its vertical cross section: never reindex faces.
  aa=float(2*np.mean(OL[j]*np.cos(theta)));bb=float(2*np.mean(OL[j]*np.sin(theta)))
  phi=float(np.arctan2(bb,aa));arg=theta-phi
  sign=1. if np.dot(OH[j]-OH[j].mean(),np.sin(arg))>=0 else -1.
  v=sign*np.sin(arg)
  # Low-frequency actual source root eccentricity, not sawtooth or noise.
  # It varies slightly along the same tree's persistent root axis.
  mod=1.+.025*np.cos(3*arg+phase_seed+.43*j)+.012*np.sin(5*arg+phase_seed-.31*j)
  lat=np.cos(arg)*mod;lat-=lat.mean();lat*=W[j]/max(np.ptp(lat),1e-12)
  radius=W[j]/2.
  # The upper half is genuinely rounded. It transitions from a thicker
  # proximal buttress to the real horizontal buried root body. Below the
  # local section equator, retain enough actual old underground support.
  Hup=radius*((1.06 if species=="ginkgo" else 1.11)-.19*min(j,4)/4.)
  upper=Hup*np.maximum(v,0.)*mod
  center=float(T[j]-upper.max())
  lowbase=np.minimum(v,0.)*mod
  Hdown=max(.78*radius,(center-bottom[j])/max(-float(lowbase.min()),1e-12))
  heights=center+upper+Hdown*lowbase
  # Follow the actual existing root path and a restrained physical
  # transverse ring plane. Keep each new ring in its own station band
  # rather than extending one above-grade point into a long fin.
  if j==0:
   slope=(C[1,2]-C[0,2])/max(station[1]-station[0],1e-9);gap=station[1]-station[0]
  else:
   jl=j-1;jr=min(n-1,j+1);slope=(C[jr,2]-C[jl,2])/max(station[jr]-station[jl],1e-9);gap=min(station[j]-station[jl],station[jr]-station[j]) if jr!=j else station[j]-station[jl]
  axial=np.clip(-np.clip(slope,-.44,.44)*(heights-center),-.25*gap,.25*gap)
  xy=C[j,:2]+lat[:,None]*S[j]+axial[:,None]*D[j]
  y=np.column_stack((xy,heights+grade(xy[:,0],xy[:,1])))
  mix=first_blend if j==0 else .88 if j==1 else 1.
  if j>=e:mix=(.35 if j==e else .10)
  # Existing real buried root geometry is a retained support, not a
  # proposed new overlapping ellipse. The upper rounded cap merges into
  # that full fixed body across its actual local grade, then vanishes.
  cap_weight=smooth(-max(.013,.26*radius),.006,H[j])
  out[j]=q[j]+weight*mix*cap_weight[:,None]*(y-q[j])
 out[e+2:]=q[e+2:]
 return out
def reshape(current,older,roots,meta,age,species,first_blend=.43,start=.62,end=.92):
 need(current.shape==older.shape and current.dtype==older.dtype==np.float32 and species in PROFILES,"actual native exact age key pair")
 w=float(smooth(start,end,age));out=current.copy();wit=[]
 if w<=0:return out,wit
 for root in roots:
  i=root["axis"];r=np.asarray(root["rings"],np.int32);c=np.asarray(root["collars"],np.int32)
  q=current[r].astype(np.float64);old=older[r].astype(np.float64);_,_,_,_,lat,h=physical_frame(q)
  if h[0].max()<=1e-6 or np.min(np.ptp(lat,axis=1))<=1e-6:continue
  z=rounded_ring(q,old,PROFILES[species][i],species,i,meta["axes"][i]["phase"],w,first_blend)
  out[r]=z.astype(np.float32)
  d=z[0]-q[0];phase=np.asarray(root["collar_to_first_ring"],np.int32)
  need(len(phase)==14 and len(np.unique(phase))==14,"same original true welded collar orientation")
  out[c[0]]=(current[c[0]].astype(np.float64)+.20*d[phase]).astype(np.float32)
  out[c[1]]=(current[c[1]].astype(np.float64)+.58*d[phase]).astype(np.float32)
  need(np.array_equal(out[r[-2:]],current[r[-2:]]),"preserved exact deepest distal root and original cap")
  _,_,_,_,_,hn=physical_frame(out[r]);need(not np.any((hn.max(1)[1:]>.004)&(hn.min(1)[1:]>0.)),"no floating root section")
  wit.append({"axis":i,"true_root_source_radius":meta["axes"][i]["radius"],"true_root_source_length":meta["axes"][i]["l"]})
 allowed=np.unique(np.asarray([j for r in roots for nm in ("rings","collars") for row in r[nm] for j in row],np.int32));diff=np.flatnonzero(np.any(out!=current,axis=1))
 need(np.all(np.isin(diff,allowed)),"no unrelated trunk, branch or original organ geometry modification")
 return out,wit
