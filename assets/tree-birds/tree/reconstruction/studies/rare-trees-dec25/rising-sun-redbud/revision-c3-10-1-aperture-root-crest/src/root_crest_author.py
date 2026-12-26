"""Age/actual aperture coupled root03 crest author scope. Exactly the same
C3.10 direct leaf source, absolute release deck, terrain, all root/scaffold
other geometry and image cameras. Pure numeric module, no bpy."""
import numpy as np
from root_plate_crest_candidate_v2 import RootCrestCandidate
class RootCrestAuthor:
 def __init__(self,a,L,faces,mature,grade,policy):
  self.G=RootCrestCandidate(a,L,faces);self.L=L;self.grade=grade;self.k='root/03';self.policy=policy
  self.ids=self.G.roster[self.k]['moved'];self.outside=np.ones(len(mature),bool);self.outside[self.ids]=False;self.matureRadius=self.radius(mature)
  assert len(self.ids)==260 and self.outside.sum()==99246 and self.G.roster[self.k]['localProximalShaftCount']==9
 def radius(self,x):
  b,n,t=self.L[self.k];v=x[b:b+n].astype(float);return float(np.max(np.linalg.norm(v-v.mean(0),axis=1)))
 def apply(self,x,f):
  ratio=self.radius(x)/self.matureRadius;w=float(np.clip((ratio-.22)/(.85-.22),0,1));w=w*w*(3-2*w)
  y,details=self.G.solve(self.k,x,f,self.grade,.5*w,.15*w) if w else (x.copy(),{'actualNoCrestAlterationBeforeLocalRootGrowth':True})
  assert y is not None and np.array_equal(y[self.outside],x[self.outside])
  return y,w,details
