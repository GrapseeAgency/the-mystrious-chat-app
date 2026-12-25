#!/usr/bin/env python3
"""Choose genuine nearer leaf-bearing fork within the already sealed physical subtree."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=lambda p:json.loads(p.read_text())
def need(b,m):
 if not b:raise ValueError(m)
p=Q/'EXACT-BOUGH-SOURCE-SELECTION.json';need(H(p)=='54b961475271567acd1266d6385673ded58ebcc811e757c024033f724633ef2d','exact one original bough subtree')
old=J(p);m=D/'SOURCE-CHECKPOINT-C2-5-1.json';need(H(m)==old['sourceManifestSHA256'] and all(H(D/n)==v['sha256'] for n,v in J(m)['files'].items()),'exact original source')
sys.path.insert(0,str(D/'src'));import cambial_wood as C
from fast_exact_author import AttachmentBatch
sp,a=C.grow_tree('copper-beech');g=C.org('copper-beech',sp,a);st=C.roots_at(a,282);allowed=set(old['sourcePhysicalSubtreeAxes'])
by={}
for name,rr in g.items():
 if not name.startswith('adult spray '):continue
 idx=[i for i,q in enumerate(rr) if q['owner'] in allowed];r=[rr[i] for i in idx];pts=AttachmentBatch(a,r).coords(st).astype(np.float32)
 for i,q,t in zip(idx,r,pts):by.setdefault(q['owner'],[]).append((name,i,q,np.asarray(t,float)))
need(sum(map(len,by.values()))==old['sourceSelectedSprayPoints'],'same exact selected real subtree leaf rows')
cand=[]
for k,rr in by.items():
 x=a[k]
 if x['level'] not in (3,4) or x['host'] not in allowed:continue
 root=np.asarray(C.absolute_point(a,k,0.,282),float);graft=C.eligible(a,k,x)
 # Actual nearest source mature spray point on that same woody axis.
 for name,i,q,t in rr:
  dis=float(np.linalg.norm(t-root))
  if dis>.85 or dis<.05:continue
  # Prefer actual eligible shared graft at a well-sized thin side bough;
  # otherwise true existing overlap twig remains explicitly identified.
  score=(0 if graft else 1,abs(dis-.30),-x['R'])
  cand.append((score,k,name,i,q,t,root,dis,graft))
need(cand,'actual close native branch leaf node candidates')
score,k,name,i,row,pt,base,dis,graft=min(cand,key=lambda x:x[0]);x=a[k];rad=float(C.rad(a,k,0.,282))
# The actual blade spray extends along its actual source-attached axis.
# Fit old shared twig/fork and a conservative ordinary existing spray
# envelope in a closer portrait, not a whole output-equivalent camera.
heading=np.asarray(row['axis'],float);leafcenter=pt+heading*.24*row['scale'];aim=(base+leafcenter)*.5;tan=C.tangents(x['path'],.18);side=np.cross(tan,(0.,0.,1.));side=side/np.linalg.norm(side)
if side[1]>0:side=-side
v=side+np.asarray((0.,0.,.13));v=v/np.linalg.norm(v);forward=-v;right=np.cross(forward,(0.,0.,1.));right=right/np.linalg.norm(right);up=np.cross(right,forward)
r0=max(.08,rad*1.8);r1=.32*row['scale'];baseenv=[base+r0*np.asarray(t) for t in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]
leafenv=[leafcenter+r1*np.asarray(t) for t in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]
box=np.array([*baseenv,*leafenv,pt]);lens=46.;sensor=24.;vf=sensor/(2*lens);hf=vf*(360./640);distance=1.55
while distance<7.:
 eye=aim+v*distance;z=(box-eye)@forward;ndc=np.column_stack((.5+.5*((box-eye)@right)/(z*hf),.5+.5*((box-eye)@up)/(z*vf)))
 if z.min()>0 and ndc.min()>.095 and ndc.max()<.905:break
 distance*=1.065
else:raise ValueError('no close physical source camera fit')
j={'kind':'Actual source local twig and attached real mature spray witness within exact existing subtree','unchangedBoughSelectionSHA256':H(p),'sourceManifestSHA256':H(m),'actualBough':old['actualSourceSelectedBough'],'actualWitnessTwig':k,'actualWitnessTwigParent':x['host'],'actualWitnessTwigRootWorldM':base.tolist(),'actualSourceTwigGraftEligibleNotNativeProof':bool(graft),'actualSourceTwigRootRadiusM':rad,'actualPriorMatureLeafSprayGroup':name,'actualPriorMatureLeafSprayRow':i,'actualSourceSpraySeatWorldM':pt.tolist(),'actualTwigToRealSprayBaseDistanceM':dis,'sourceSelectedMatureSprayPointsUnchanged':old['sourceSelectedSprayPoints'],'temporaryDistinctNearPhysicalCamera':{'aimM':aim.tolist(),'eyeM':eye.tolist(),'lensMM':lens,'sensorHeightMM':sensor,'cameraDistanceM':distance,'sourceProofEnvelopeNDC':ndc.tolist(),'notOriginalWholeCameraOrEquivalentPixels':True},'limits':['Temporary isolated branch study with deliberately omitted leaves outside selected source subtree; same original real bough and native foliage. Actual optical line of sight and OIDN success not proven.','Camera targets actual fixed twig collar and real native mature spray point; exact old source whole/proof untouched.']}
out=Q/'EXACT-BOUGH-LOCAL-DETAIL.json'
with out.open('x') as h:json.dump(j,h,indent=2,sort_keys=True);h.write('\n')
print(json.dumps(j,sort_keys=True));print(H(out))
