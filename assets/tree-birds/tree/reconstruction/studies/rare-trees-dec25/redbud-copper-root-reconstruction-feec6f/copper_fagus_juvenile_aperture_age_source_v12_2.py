#!/usr/bin/env python3
"""Source V12 juvenile true aperture/whole branch seat age deck. Actual V11 local
birth candidate parameters; smoothly fade into original measured mature shoulder
as original transition becomes proportional. No contact/native/actor acceptance yet.
"""
import argparse,hashlib,json,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from copper_fagus_true_juvenile_aperture_search_v11 import JuvenileSocket
from copper_beech_lower_bole_collar_source_v4_candidate import FagusLowerBoleCollar,interp
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(q):return hashlib.sha256(np.asarray(q,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def ease(q):
 q=np.clip(q,0.,1.);return q*q*(3.-2.*q)
class FagusJuvenileAge:
 def __init__(self,L,tree,dates,receipt,prior_age):
  self.L=L;self.tree=tree;self.dates=dates;self.by={r['branch']:r for r in receipt['actualBirthPoseSearchRows'] if r['actualSelectedParameters'] is not None};need(len(self.by)>0,'actual locally accepted branch proof required')
  self.start={}
  for k,r in self.by.items():
   fr=r['frame'];prior=max(f for f in dates if f<fr);need(fr==L.sockets[k]['switch'],'actual original branch physical switch')
   self.start[k]=prior
  prior_rows={r['frame']:r for r in prior_age['actualNewAgeSourceKeys']};need(sorted(prior_rows)==list(dates),'actual original same age source dates')
  self.weights={};self.clamped=[]
  for k in self.by:
   cumulative=1.
   for f in dates:
    if f<self.start[k]:self.weights[k,f]=0.;continue
    rows=[r for r in prior_rows[f]['actualBranchMeasurements'] if r['branch']==k];need(len(rows)<=1,'actual exact prior branch age measurement')
    raw=float(rows[0]['actualCorrectionWeight']) if rows else 0.
    correction=min(cumulative,raw);self.weights[k,f]=correction
    if correction!=raw:self.clamped.append({'branch':k,'frame':f,'actualPriorNonmonotoneWeight':raw,'actualCorrectedMonotoneWeight':correction})
    cumulative=correction
   need(self.weights[k,dates[-1]]==0.,'no original mature branch source reactivation')
  need(self.clamped,'actual measured age reactivation requires correction')
 def apply(self,x,fr):
  y=x.copy();rr=[];allchanged=set()
  for k,r in self.by.items():
   start=self.start[k];birth=r['frame']
   if fr<start:continue
   B=JuvenileSocket(y,self.L,self.tree,k);oldRatio=max(float(np.linalg.norm(y[q].astype(float)-y[q].astype(float).mean(0),axis=1).mean()/B.BR) for q in B.B.rows)
   # True branch proportional collar approaches mature as its actual shaft
   # grows; before branch switch the host remains closed but reparameterized
   # on its measured surface, allowing small aperture to open at birth.
   w=self.weights[k,fr]
   if w<=0:continue
   q,m=B.make(y,r['actualSelectedParameters']);scope=B.scope;before=y[scope].copy();y[scope]=(before.astype(float)+(q[scope].astype(float)-before.astype(float))*w).astype('<f4') if w<1. else q[scope]
   changed=np.flatnonzero(np.any(before!=y[scope],axis=1));allchanged.update(map(int,scope[changed]));R=JuvenileSocket(y,self.L,self.tree,k);newRatio=max(float(np.linalg.norm(y[z].astype(float)-y[z].astype(float).mean(0),axis=1).mean()/R.BR) for z in R.B.rows)
   rr.append({'branch':k,'actualCorrectionWeight':w,'actualOldShoulderToShaftRatio':oldRatio,'actualNewShoulderToShaftRatio':newRatio,'actualBirth':birth,'actualClosedHostPrebirth':fr<birth,'actualNominalHostApertureScale':m['actualHostMaterialScale'],'actualCoherentSubtreeShiftWorldM':(np.asarray(m['actualSubtreeShiftWorldM'])*w).tolist(),'actualChangedVertices':len(changed)})
  return y,rr,allchanged
def main():
 tick=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','raw','proof','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--proof-sha',required=True);a=p.parse_args();need(not a.out.exists() and H(a.proof)==a.proof_sha,'exact actual juvenile local birth source proof')
 q=J(a.proof);need(not q['held'] and all(r['actualSelectedParameters'] is not None for r in q['actualBirthPoseSearchRows']),'all selected birth source candidates locally accepted')
 failed=HERE/'copper-fagus-juvenile-aperture-age-source-v12.log';need(H(failed)=='256085389d6c1ff329da06506f3cec1e1a7515645e16475f650ffe386232d0db' and 'actual selected birth source shape re-derived arm/01' in failed.read_text(),'actual original stored/evaluated birth source mismatch preserved')
 need(q.get('actualV11ProofSHA256')=='f4491aaed2d49122273f236fb4a33dd8816860dda140a72d67a77cbadb263534' and q.get('actualV11ExtensionProofSHA256')=='8e70e5e162ca274c24297f592a0c4b027f2b0ed2b5107920d254843bf72184fa','exact two additive birth source modes retained')
 from build_root_clear_near_groundcover_source_v3 import model
 base,faces,terrain,grade,parent,*_=model(types.SimpleNamespace(root=a.root,species='copper-beech',raw=a.raw,wood_csv=None));need(H(parent)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','actual original four-sector source')
 import cambial_wood as cw
 from host_wind_routes import HostWindRoutes
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);org=cw.org('copper-beech',sp,tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T;p4=HERE/'COPPER-FAGUS-LOWER-BOLE-COLLAR-SOURCE-V4-CANDIDATE.json';need(H(p4)==q['actualV4SourceProofSHA256']=='45136eb5b9eaf26983469c263163035e3ff96ee04fa3ace59f923f7195726b56','actual exact prior V4 source');p0=J(p4);expected={r['frame']:r['new'] for r in p0['newShapeKeyHashes']}
 bad=np.unique(T[np.asarray(p0['actualV1V2ConflictTriangleIDs'],int)].ravel());protect=np.unique(T[np.isin(T,bad).any(1)].ravel());v4=FagusLowerBoleCollar(tree,L,org,base,cw,protect)
 old={}
 for fr,x in base.items():
  y,_=v4.apply(x,fr);need(F(y)==expected[fr],'actual exact V4 stored source shape');old[fr]=y
 del base
 priorage=HERE/'COPPER-FAGUS-JUVENILE-APERTURE-AGE-SOURCE-V12-1.json';need(H(priorage)=='1ed141d923598dc6379cde8540203824967d2280def5bf1bcec8d2f450035f65','actual measured previous age source nonmonotone correction reactivation');previous=J(priorage);need(previous['actualV11BirthSourceSHA256']==a.proof_sha and any(r['branch']=='arm/04' and r['actualCorrectionWeight']>0 for r in previous['actualNewAgeSourceKeys'][-1]['actualBranchMeasurements']),'actual mature arm04 reactivation evidence');shape=FagusJuvenileAge(L,tree,list(old),q,previous)
 # Independently reproduce each measured actual V11 branch birth before
 # composing additive source changes of other neighboring dates.
 birth_modes=[]
 for k,r in shape.by.items():
  fr=r['frame'];mode='actual_stored_shape_key' if k in ('arm/01','arm/02','arm/03') else 'actual_evaluated_source_key'
  x=old[fr] if mode=='actual_stored_shape_key' else interp(old,fr);y,_=JuvenileSocket(x,L,tree,k).make(x,r['actualSelectedParameters']);need(F(y)==r['actualSelectedGeometrySHA256'],'actual selected birth source shape re-derived '+k)
  birth_modes.append({'branch':k,'frame':fr,'actualOriginalBirthInputMode':mode,'actualOriginalBirthGeometrySHA256':F(x),'actualExactSelectedBirthGeometrySHA256':F(y),'actualStoredShapeKeySHA256':F(old[fr])})
 # Four radial root sectors/complete root geometry and basal stem fixed.
 root=[]
 for k,r in tree.items():
  if r['root']:
   b,n,t=L[k];root.extend(range(b,b+n*len(t)))
   if k in L.sockets:root.extend(L.sockets[k]['boundary']);root.extend(i for rr in L.sockets[k]['transitionRings'] for i in rr)
 b,n,t=L['stem'];root.extend(range(b,b+n*18));root=np.asarray(sorted(set(root)),int)
 rows=[];new={};changed=set();src=a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';pol=J(src/'TRUE-HOST-WIND-MOTION-POLICY.json');routes=HostWindRoutes(tree,L,meta,pol['actualWindRiskAxes']);need(F(routes.wood_route)==pol['exactWoodRouteFieldSHA256'],'actual original route IDs')
 for fr,x in old.items():
  y,r,ids=shape.apply(x,fr);need(np.array_equal(x[root],y[root]),'actual complete original four-sector root and basal stem unchanged');changed.update(ids);new[fr]=y
  st=cw.roots_at(tree,fr);c0=routes.control(x,st);c1=routes.control(y,st);need(F(c0)==pol['exactControlPoseHashes'][str(fr)],'actual original wind reference controls source parity')
  rows.append({'frame':fr,'old':F(x),'new':F(y),'actualChangedVertices':len(ids),'actualBranchMeasurements':r,'actualOriginalWindControlSHA256':F(c0),'actualNewWindControlSHA256':F(c1)})
  print('ACTUAL_FAGUS_V12_SOURCE_KEY',fr,len(ids),[(j['branch'],round(j['actualNewShoulderToShaftRatio'],2)) for j in r],flush=True)
 need(F(new[282])==F(old[282]) and F(new[226])==F(old[226]) and F(new[254])==F(old[254]),'actual original late physical geometry exact, no old age correction reactivation')
 out={'kind':'Actual Fagus juvenile V12.2 additive source age deck with cumulative monotonic natural fade and original exact late source geometry from measured locally accepted V11 true small active birth aperture, original complete roots and owner roles preserved; whole-world/contact/actor/optics proof still needed','actualV11BirthSourceSHA256':H(a.proof),'actualV4ParentSourceSHA256':H(p4),'actualAllOriginalRootAndBasalStemCoordinatesExact':True,'actualSelectedBranches':sorted(shape.by),'actualBirthInputModes':birth_modes,'actualPriorV12_1AgeSourceSHA256':H(priorage),'actualNonmonotonicWeightClamps':shape.clamped,'actualAllOriginalLateSource226254282Exact':True,'actualPriorStoredEvaluatedMismatchLogSHA256':H(failed),'actualAllOriginalRouteIDsExact':True,'actualNewAgeSourceKeys':rows,'actualUniqueChangedVertices':len(changed),'actualFullWorldContactAndActorTransferPending':True,'nativeStarted':False,'wallSeconds':round(time.monotonic()-tick,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),len(changed),flush=True)
if __name__=='__main__':main()
