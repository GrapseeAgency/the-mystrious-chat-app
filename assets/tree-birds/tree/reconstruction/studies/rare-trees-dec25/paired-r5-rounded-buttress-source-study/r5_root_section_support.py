"""Actual original seven-root profile targets and physical section frame. No geometry authoring or native launch on import."""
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
