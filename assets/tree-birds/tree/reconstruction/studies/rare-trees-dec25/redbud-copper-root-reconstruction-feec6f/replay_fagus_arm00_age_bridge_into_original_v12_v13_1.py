#!/usr/bin/env python3
"""Conditional exact all-key Fagus juvenile source composition after arm00
narrow corrective proof. Other four actual birth scopes, complete roots,
all original clocks and exact original mature body retained. No source
native, contact, actor or global acceptance from this age-key replay.
"""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from fagus_arm00_age_dependent_cambial_bridge_v13 import Arm00AgeBridge
from copper_fagus_juvenile_aperture_age_source_v12_2 import FagusJuvenileAge
from copper_fagus_true_juvenile_aperture_search_v11 import JuvenileSocket
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
class FagusAgeV13:
 def __init__(self,L,tree,old,prior_shape,local):
  self.P=prior_shape;self.param=local['actualSelected']['parameters'];self.B=Arm00AgeBridge(L,tree,old[96],self.P.apply(old[96],96)[0],{f:prior_shape.weights['arm/00',f] for f in old});self.scope=self.B.scope
  other=set()
  for k in ('arm/01','arm/02','arm/03','arm/04'):other.update(map(int,JuvenileSocket(old[129],L,tree,k).scope))
  need(not set(self.scope.tolist())&other,'all four other exact existing juvenile branch source scopes disjoint')
 def apply(self,x,fr):
  prior,rows,ids=self.P.apply(x,fr);y,m=self.B.apply(x,prior,fr,self.param)
  if m:
   outside=np.ones(len(x),bool);outside[self.scope]=False;need(np.array_equal(y[outside],prior[outside]),'all original other four branch geometry and root source exact')
   rows=[q for q in rows if q['branch']!='arm/00'];rows.insert(0,{'branch':'arm/00',**m});ids=set(np.flatnonzero(np.any(x!=y,axis=1)).tolist())
  return y,rows,ids
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','local','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--local-sha',required=True);a=p.parse_args();need(not a.out.exists() and np.__version__=='1.24.3' and H(a.local)==a.local_sha,'actual exact local proof and official runtime')
 local=J(a.local);need(not local['held'] and local['actualValidNoNewTargetedCandidateCount']>0 and local['actualOriginalArm00BirthSourceExact'] and local['actualOriginalRootAndOtherBranchOwnerGeometryExact'],'actual passing arm00 narrow screen required')
 ap=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-2.json';bp=HERE/'COPPER-FAGUS-TRUE-JUVENILE-APERTURE-FIVE-ACCEPTED-BIRTH-SUBSET-V11-2.json';pa=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-1.json';need(H(ap)==local['actualOriginalV12_2SourceSHA256']=='3a85234714ff960a41b57447357e7c01b244093947a42d27edee4cd66689f0c9' and H(bp)==local['actualSelectedBirthProofSHA256']=='13de166844005d72b6af2de5b23e42833dcfe2ae541ea686227b9abb5552d325' and H(pa)=='1ed141d923598dc6379cde8540203824967d2280def5bf1bcec8d2f450035f65','actual exact original five birth and prior source')
 age=J(ap);birth=J(bp);exp={r['frame']:r for r in age['actualNewAgeSourceKeys']};tested={r['frame']:r for r in local['actualSelected']['actualSourceKeyHashes']}
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original four sector Fagus root source')
 import cambial_wood as cw
 from host_wind_routes import HostWindRoutes
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);v4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(v4)==age['actualV4ParentSourceSHA256'],'actual original V4 source')
 v4keys={r['frame']:r['new'] for r in J(v4)['newShapeKeyHashes']}
 # Only early keys can change; V4's explicit zero-age correction below
 # f226 permits exact independent source reproduction here without old
 # mature actor scan. All later original key hashes carry from proven
 # previous source, unchanged by this strict restricted stage.
 prior=FagusJuvenileAge(L,tree,list(base),birth,J(pa));new=FagusAgeV13(L,tree,base,prior,local);pol=J(a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src/TRUE-HOST-WIND-MOTION-POLICY.json');routes=HostWindRoutes(tree,L,meta,pol['actualWindRiskAxes']);need(F(routes.wood_route)==pol['exactWoodRouteFieldSHA256'],'exact original source wind routes')
 result=[];changed=[]
 for f,r in exp.items():
  if f<=96 or prior.weights['arm/00',f]<=0.:
   result.append(dict(r,actualPreviousV12_2NewKeyRetained=True,actualNewStageSourceKeySHA256=r['new']));continue
  x=base[f];need(f<226 and F(x)==v4keys[f]==r['old'],'actual original source early V4 body exact')
  py,_,_=prior.apply(x,f);need(F(py)==r['new'],'actual previous V12.2 body exact')
  y,details,ids=new.apply(x,f);m=[s for s in details if s['branch']=='arm/00'][0];co=routes.control(x,cw.roots_at(tree,f));cp=routes.control(py,cw.roots_at(tree,f));cn=routes.control(y,cw.roots_at(tree,f));need(F(co)==r['actualOriginalWindControlSHA256'] and F(cp)==r['actualNewWindControlSHA256'],'original source controls exact')
  if f in tested:need(F(y)==tested[f]['candidate'],'actual narrow selected early source key reproduced exactly')
  result.append({'frame':f,'old':F(x),'actualPreviousV12_2NewKeySHA256':F(py),'actualNewStageSourceKeySHA256':F(y),'new':F(y),'actualChangedVertices':len(ids),'actualBranchMeasurements':details,'actualOriginalWindControlSHA256':F(co),'actualPreviousV12_2WindControlSHA256':F(cp),'actualNewWindControlSHA256':F(cn),'actualArm00KeyMeasurement':m});changed.append(f)
 need(changed==[106,111,117,129,132,138,148,161,169] and result[-1]['old']==result[-1]['actualNewStageSourceKeySHA256'] and result[9]['frame']==96 and result[9]['actualPreviousV12_2NewKeyRetained'],'actual exact original birth and mature restoration, nine limited changed keys')
 out={'kind':'Distinct conditional source all23 key roster for Fagus age-dependent actual arm00 collar correction. All other original four branch scopes/roots and exact mature shape preserved. Full life/global/contact/actor/native optics not accepted','actualNarrowLocalSourceProofSHA256':H(a.local),'actualPriorV12_2SourceSHA256':H(ap),'actualOriginalFiveBirthSourceSHA256':H(bp),'actualScopeRestrictedArm00Only':True,'actualAllOriginalOtherFourBranchOwnerGeometryAndRootExact':True,'actualOriginalArm00BirthSourceExact':True,'actualOriginalMatureV4SourceExact':True,'actualChangedArm00AgeKeyDates':changed,'actualAll23SourceKeyRecords':result,'actualFullChronologyGlobalActorProofRequired':True,'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(H(a.out),changed,flush=True)
if __name__=='__main__':main()
