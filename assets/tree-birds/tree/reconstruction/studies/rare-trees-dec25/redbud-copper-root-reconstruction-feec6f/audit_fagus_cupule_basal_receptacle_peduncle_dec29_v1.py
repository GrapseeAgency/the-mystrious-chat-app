#!/usr/bin/env python3
"""Replay exact original beech_nut and Soup.tube/pt/face AST with source
Vector shim. Add common receptacle only after all original rows. Analytic
full linear shape interval projected winding, true shared valve base
edges and exactly original seed/valve source retained."""
import argparse,ast,json,hashlib
from pathlib import Path
from math import sin,cos,pi
import numpy as np
from audit_cercis_original_pea_corolla_morph_projected_geometry_dec28_v2_1 import min_area
from fagus_cupule_basal_receptacle_peduncle_dec29_v1 import make,RIM_IDS,OLD_COUNT
HERE=Path(__file__).resolve().parent;B=HERE.parent/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
class Vec(np.ndarray):
 def __new__(cls,x):return np.asarray(x,float).view(cls)
 @property
 def length(self):return float(np.linalg.norm(self))
 @property
 def z(self):return float(self[2])
 def normalize(self):self[:]=self/np.linalg.norm(self)
 def normalized(self):return Vec(self/np.linalg.norm(self))
 def cross(self,v):return Vec(np.cross(self,v))
def lin(x):return x
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args()
 S=B/'species_anatomy.py';P=B/'botanical_primitives.py';need(not a.out.exists() and H(S)=='94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f','exact old donor')
 source=ast.parse(P.read_text());cls=next(q for q in source.body if isinstance(q,ast.ClassDef) and q.name=='Soup');cls.body=[q for q in cls.body if isinstance(q,ast.FunctionDef) and q.name in ('__init__','pt','face','tube')]
 # Native object author not invoked, no bpy. Keep exact source primitive
 # methods, add recorder for actual old output only.
 cls.body.extend(ast.parse('def object(self,*a,**k):return self,None').body)
 fn=next(q for q in ast.parse(S.read_text()).body if isinstance(q,ast.FunctionDef) and q.name=='beech_nut')
 env={'Vector':Vec,'sin':sin,'cos':cos,'pi':pi,'lin':lin,'assign_key':lambda *a:None};exec(compile(ast.Module(body=[cls,fn],type_ignores=[]),str(S),'exec'),env)
 q=env['beech_nut'](None,None);A=np.asarray(q.v,float);B0=np.asarray(q.alt,float);need(len(A)==OLD_COUNT,'original full fruit vertex roster')
 X,Y,F=make(A,B0);V=np.concatenate((A,X));W=np.concatenate((B0,Y));need(np.array_equal(V[:len(A)],A) and np.array_equal(W[:len(B0)],B0),'all old fruit material coordinates exact')
 # Verify each of 28 true existing valve-lower edges has exactly real
 # new shared-face contact. Four old gaps now form one unified lower rim.
 def edges(ff):
  out={}
  for r in ff:
   for u,v in zip(r,tuple(r[1:])+tuple(r[:1])):
    key=tuple(sorted((int(u),int(v))));out[key]=out.get(key,0)+1
  return out
 oldedges=edges(q.faces);newedges=edges(F)
 shared=[tuple(sorted((RIM_IDS[i],RIM_IDS[i+1]))) for i in range(31) if i%8!=7]
 need(len(shared)==28 and all(oldedges.get(e)==1 and newedges.get(e)==1 for e in shared),'all four original valve basal seams genuine exact shared edges')
 counts=[]
 for fan in (0,1):
  T=[]
  for r in F:
   r=list(r);r=r if fan==0 else r[1:]+r[:1]
   T.extend((r[0],r[i],r[i+1]) for i in range(1,len(r)-1))
  T=np.asarray(T,int);area=min_area(V[T],W[T]);bad=np.flatnonzero(area<=1e-18)
  counts.append({'fan':fan,'actualNewTriangles':len(T),'actualMinimumProjectedAreaM2':float(area.min()),'heldTriangleIDs':bad.tolist()})
 report={'kind':'Original mature Fagus cupule source plus material-shared basal receptacle/peduncle; existing donor opening untouched','originalDonorSHA256':H(S),'originalPrimitiveSHA256':H(P),'originalVertexCount':len(A),'originalFaceCount':len(q.faces),'originalLowestTissueZMeter':float(min(A[:,2].min(),B0[:,2].min())),'actualCupuleRimZMeterClosed':float(A[np.asarray(RIM_IDS),2].min()),'newVertexCount':len(X),'newFaceCount':len(F),'actualTrueOriginalValveBaselineSharedEdges':shared,'actualFullLinearShapeProjectedChecks':counts,'rootRadiusM':.00077,'originalNutBrisleValveMaterialExact':True,'oldOriginalOpeningKeys':[[1,0],[536,0],[561,.2],[581,.96],[626,1]],'held':any(r['heldTriangleIDs'] for r in counts),'nativeAndNutPeerWallPending':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('FAGUS_CUPULE_PEDUNCLE',H(a.out),report['held'],len(X),len(F))
if __name__=='__main__':main()
