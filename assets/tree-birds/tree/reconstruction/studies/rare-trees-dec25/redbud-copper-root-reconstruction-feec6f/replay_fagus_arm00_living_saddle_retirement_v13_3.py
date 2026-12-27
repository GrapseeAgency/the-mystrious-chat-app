#!/usr/bin/env python3
"""Conditional Fagus arm00 corrected-saddle age source. Exact selected
f117 ring-only result, then carry that accepted physical material residual
forward as shaft develops, smoothly retiring into original source by the
existing monotone V12.2 age weights. No changes to owner shaft/host/other
branch/body/clocks; full chronological/global/actor proof still mandatory.
"""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from fagus_arm00_living_saddle_transition_v13_2 import Arm00LivingSaddle
from copper_fagus_juvenile_aperture_age_source_v12_2 import FagusJuvenileAge
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def ease(x):
 x=float(np.clip(x,0.,1.));return x*x*(3.-2.*x)
class Arm00SaddleRetirement:
 def __init__(self,L,prior,weights,local):
  self.L=L;self.weights=weights;self.selected=local['actualSelected'];self.B=Arm00LivingSaddle(L,prior[111]);fixed,_=self.B.apply(prior[117],self.selected['parameters']);need(F(fixed)==self.selected['actualCandidateFrame117SHA256'] and F(fixed[self.B.scope])==self.selected['actualCandidateFrame117TransitionCoordinatesSHA256'],'exact selected local f117 source shape re-derived')
  self.scope=self.B.scope;self.fixed=fixed;self.newref=Arm00LivingSaddle(L,fixed,117.);self.w0=weights[117];need(self.w0>0.,'actual original living collar retirement weight')
 def apply(self,x,f):
  if f<117 or self.weights[f]<=0.:return x.copy(),None
  if f==117:
   y=x.copy();y[self.scope]=self.fixed[self.scope];w=1.;m={'actualSelectedExactFrame117':True}
  else:
   w=ease(self.weights[f]/self.w0);q,m=self.newref.apply(x,(1.,0.,0.,0.));y=x.copy();y[self.scope]=(x[self.scope].astype(float)+(q[self.scope].astype(float)-x[self.scope].astype(float))*w).astype('<f4')
  outside=np.ones(len(x),bool);outside[self.scope]=False;need(np.array_equal(y[outside],x[outside]),'all current original host/shaft/root/other branch/actor owner geometry exact')
  return y,{'frame':f,'actualSaddleMaterialRetirementWeight':w,'actualMaximumTransitionMovementM':float(np.linalg.norm(y[self.scope].astype(float)-x[self.scope].astype(float),axis=1).max()),**m}
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','local','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--local-sha',required=True);a=p.parse_args();need(not a.out.exists() and np.__version__=='1.24.3' and H(a.local)==a.local_sha,'actual fresh source runtime and prior local proof')
 local=J(a.local);need(not local['held'] and local['actualValidNoNewLocalCandidateCount']>0 and local['actualAllPriorNegativeNewPairSetsReproduced'] and local['actualAllOtherOriginalOwnerGeometryAndRootExact'],'actual passing ring-only source first')
 ap=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-2.json';bp=HERE/'COPPER-FAGUS-TRUE-JUVENILE-APERTURE-FIVE-ACCEPTED-BIRTH-SUBSET-V11-2.json';pp=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-1.json'
 need(H(ap)==local['actualV12_2AgeSourceSHA256']=='3a85234714ff960a41b57447357e7c01b244093947a42d27edee4cd66689f0c9' and H(bp)=='13de166844005d72b6af2de5b23e42833dcfe2ae541ea686227b9abb5552d325' and H(pp)=='1ed141d923598dc6379cde8540203824967d2280def5bf1bcec8d2f450035f65','actual exact prior five birth and age source proof')
 age=J(ap);birth=J(bp);ex={r['frame']:r for r in age['actualNewAgeSourceKeys']}
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original complete root source')
 import cambial_wood as cw
 from host_wind_routes import HostWindRoutes
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);v4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(v4)==age['actualV4ParentSourceSHA256'],'exact old V4');vk={r['frame']:r['new'] for r in J(v4)['newShapeKeyHashes']}
 shape=FagusJuvenileAge(L,tree,list(base),birth,J(pp));weights={f:shape.weights['arm/00',f] for f in base};prior={}
 # All adjusted actual arm00 source times precede V4's original f226 age
 # onset. Verify exact old early keys; original mature body simply retained.
 for f in [111,117,129,132,138,148,161,169]:
  x=base[f];need(F(x)==vk[f]==ex[f]['old'],'exact original early V4 source');y,_,_=shape.apply(x,f);need(F(y)==ex[f]['new'],'exact prior age key');prior[f]=y
 R=Arm00SaddleRetirement(L,prior,weights,local)
 pol=J(a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/TRUE-HOST-WIND-MOTION-POLICY.json');routes=HostWindRoutes(tree,L,meta,pol['actualWindRiskAxes']);need(F(routes.wood_route)==pol['exactWoodRouteFieldSHA256'],'exact old wind routes')
 outrows=[];changed=[];last=1.
 for f,r in ex.items():
  if f<117 or weights[f]<=0.:
   outrows.append(dict(r,actualOriginalV12_2AgeKeyRetained=True,actualNewStageKeySHA256=r['new']));continue
  x=prior[f];y,m=R.apply(x,f);need(m['actualSaddleMaterialRetirementWeight']<=last,'actual monotone age retirement');last=m['actualSaddleMaterialRetirementWeight'];c0=routes.control(x,cw.roots_at(tree,f));c1=routes.control(y,cw.roots_at(tree,f));need(F(c0)==r['actualNewWindControlSHA256'] and np.array_equal(c0,c1),'all original source wind controls exact; only ring tissue changed')
  outrows.append(dict(r,actualOriginalV12_2AgeKeyRetained=False,actualPreviousV12_2KeySHA256=F(x),actualNewStageKeySHA256=F(y),new=F(y),actualArm00SaddleRetirement=m));changed.append(f)
 need(changed==[117,129,132,138,148,161,169] and outrows[-1]['actualNewStageKeySHA256']==outrows[-1]['old'],'exact original late and mature body, seven ring-only age changes')
 out={'kind':'Conditional all23 source age-key Fagus arm00 true physical saddle ring retirement into exact old mature source; all other owner geometry and original wind source unchanged, actor/full chronology/global/native optics pending','actualLocalRingOnlySourceProofSHA256':H(a.local),'actualPriorV12_2SourceSHA256':H(ap),'actualAllOriginalFiveBranchBirthOwnerGeometryExact':True,'actualOriginalArm00BirthAndEarlierSourceExact':True,'actualOriginalMatureBodyExact':True,'actualOriginalAllOtherOwnerAndRootGeometryExact':True,'actualOriginalAllWindControlSourcesExact':True,'actualArm00TwoTransitionRingVerticesOnly':R.scope.tolist(),'actualChangedArm00RingKeyDates':changed,'actualAll23SourceAgeKeyRows':outrows,'actualWholeLifeContactAndActorProofPending':True,'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),changed,flush=True)
if __name__=='__main__':main()
